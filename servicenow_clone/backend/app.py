from flask import Flask, request, jsonify
from database import get_db_connection, init_db
from models import calculate_priority, incident_to_json, problem_to_json, row_to_dict
from datetime import datetime
import os

app = Flask(__name__)

# Core helper to run database initialisation if DB is missing
if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "servicenow.db")):
    print("Database not found, initializing...")
    init_db()

def log_activity(conn, record_type, number, author, log_type, field=None, old_val=None, new_val=None, message=None):
    """Inserts a structured log or comment entry into the activity_logs table."""
    cursor = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO activity_logs (record_type, record_number, author, type, field, old_value, new_value, message, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (record_type, number, author, log_type, field, old_val, new_val, message, now_str))

# --- USERS & GROUPS API ---

@app.route("/api/users", methods=["GET"])
def get_users():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT u.*, g.name as group_name FROM users u LEFT JOIN groups g ON u.group_id = g.id")
    users = [row_to_dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(users)

@app.route("/api/groups", methods=["GET"])
def get_groups():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM groups")
    groups = [row_to_dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(groups)

# --- INCIDENTS API ---

@app.route("/api/incidents", methods=["GET"])
def get_incidents():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Optional filtering by state, assigned_to, group, or search term
    state = request.args.get("state")
    assigned_to = request.args.get("assigned_to")
    group = request.args.get("assignment_group")
    search = request.args.get("search")
    
    query = """
        SELECT i.*, 
               u1.name as caller_name, 
               u2.name as assigned_to_name, 
               g.name as assignment_group_name
        FROM incidents i
        LEFT JOIN users u1 ON i.caller = u1.id
        LEFT JOIN users u2 ON i.assigned_to = u2.id
        LEFT JOIN groups g ON i.assignment_group = g.id
        WHERE 1=1
    """
    params = []
    
    if state:
        query += " AND i.state = ?"
        params.append(state)
    if assigned_to:
        query += " AND i.assigned_to = ?"
        params.append(assigned_to)
    if group:
        query += " AND i.assignment_group = ?"
        params.append(group)
    if search:
        query += " AND (i.number LIKE ? OR i.short_description LIKE ? OR i.description LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term, term])
        
    query += " ORDER BY i.number DESC"
    
    cursor.execute(query, params)
    incidents = [incident_to_json(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(incidents)

@app.route("/api/incidents/<number>", methods=["GET"])
def get_incident(number):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT i.*, 
               u1.name as caller_name, 
               u2.name as assigned_to_name, 
               g.name as assignment_group_name
        FROM incidents i
        LEFT JOIN users u1 ON i.caller = u1.id
        LEFT JOIN users u2 ON i.assigned_to = u2.id
        LEFT JOIN groups g ON i.assignment_group = g.id
        WHERE i.number = ?
    """, (number,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return jsonify(incident_to_json(row))
    return jsonify({"error": "Incident not found"}), 404

@app.route("/api/incidents", methods=["POST"])
def create_incident():
    data = request.json or {}
    author = data.get("updated_by", "admin")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Auto-generate INC number
    cursor.execute("SELECT number FROM incidents ORDER BY number DESC LIMIT 1")
    row = cursor.fetchone()
    if row:
        last_num = int(row["number"].replace("INC", ""))
        new_number = f"INC{last_num + 1:07d}"
    else:
        new_number = "INC0009001"
        
    # 2. Extract inputs and handle defaults
    caller = data.get("caller", "user.caller")
    category = data.get("category", "Inquiry / Help")
    subcategory = data.get("subcategory", "Email")
    short_description = data.get("short_description", "No short description provided")
    description = data.get("description", "")
    state = data.get("state", "New")
    impact = int(data.get("impact", 3))
    urgency = int(data.get("urgency", 3))
    priority = calculate_priority(impact, urgency)
    assignment_group = data.get("assignment_group")
    assigned_to = data.get("assigned_to")
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 3. Create incident record
    cursor.execute("""
        INSERT INTO incidents (
            number, caller, category, subcategory, short_description, description, 
            state, impact, urgency, priority, assignment_group, assigned_to, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (new_number, caller, category, subcategory, short_description, description,
          state, impact, urgency, priority, assignment_group, assigned_to, now_str, now_str))
    
    # 4. Log initial audit history
    log_activity(conn, "incident", new_number, author, "audit", "created", None, None, f"Incident created by {author}")
    
    # If initial work notes or comments are supplied
    work_notes = data.get("work_notes")
    comments = data.get("comments")
    if work_notes:
        log_activity(conn, "incident", new_number, author, "work_notes", message=work_notes)
    if comments:
        log_activity(conn, "incident", new_number, author, "comments", message=comments)
        
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "number": new_number}), 201

@app.route("/api/incidents/<number>", methods=["PUT"])
def update_incident(number):
    data = request.json or {}
    author = data.get("updated_by", "admin")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Fetch old values to check for changes (Auditing)
    cursor.execute("SELECT * FROM incidents WHERE number = ?", (number,))
    old_row = cursor.fetchone()
    if not old_row:
        conn.close()
        return jsonify({"error": "Incident not found"}), 404
        
    old_data = dict(old_row)
    
    # Parse input updates
    caller = data.get("caller", old_data["caller"])
    category = data.get("category", old_data["category"])
    subcategory = data.get("subcategory", old_data["subcategory"])
    short_description = data.get("short_description", old_data["short_description"])
    description = data.get("description", old_data["description"])
    state = data.get("state", old_data["state"])
    impact = int(data.get("impact", old_data["impact"]))
    urgency = int(data.get("urgency", old_data["urgency"]))
    priority = calculate_priority(impact, urgency)
    assignment_group = data.get("assignment_group", old_data["assignment_group"])
    assigned_to = data.get("assigned_to", old_data["assigned_to"])
    
    close_code = data.get("close_code", old_data["close_code"])
    close_notes = data.get("close_notes", old_data["close_notes"])
    resolved_by = old_data["resolved_by"]
    resolved_at = old_data["resolved_at"]
    closed_by = old_data["closed_by"]
    closed_at = old_data["closed_at"]
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Manage State Transitions: Resolved / Closed
    if state == "Resolved" and old_data["state"] != "Resolved":
        resolved_by = author
        resolved_at = now_str
    elif state == "Closed" and old_data["state"] != "Closed":
        closed_by = author
        closed_at = now_str
        if old_data["state"] != "Resolved":
            resolved_by = author
            resolved_at = now_str
            
    # Check changes and log audit trails
    tracked_fields = [
        ("caller", "Caller"),
        ("state", "State"),
        ("impact", "Impact"),
        ("urgency", "Urgency"),
        ("priority", "Priority"),
        ("assignment_group", "Assignment group"),
        ("assigned_to", "Assigned to")
    ]
    
    for field_key, field_name in tracked_fields:
        old_val = old_data[field_key]
        new_val = locals()[field_key] # get the current local variable matching field_key
        
        # Adjust string conversion for integer values
        if isinstance(old_val, int):
            new_val = int(new_val)
            
        if old_val != new_val:
            msg = f"{field_name} updated from '{old_val}' to '{new_val}'"
            log_activity(conn, "incident", number, author, "audit", field_key, str(old_val), str(new_val), msg)
            
    # Save updates
    cursor.execute("""
        UPDATE incidents
        SET caller = ?, category = ?, subcategory = ?, short_description = ?, description = ?,
            state = ?, impact = ?, urgency = ?, priority = ?, assignment_group = ?, assigned_to = ?,
            close_code = ?, close_notes = ?, resolved_by = ?, resolved_at = ?, closed_by = ?, closed_at = ?,
            updated_at = ?
        WHERE number = ?
    """, (caller, category, subcategory, short_description, description,
          state, impact, urgency, priority, assignment_group, assigned_to,
          close_code, close_notes, resolved_by, resolved_at, closed_by, closed_at,
          now_str, number))
    
    # Process work notes & customer comments
    work_notes = data.get("work_notes")
    comments = data.get("comments")
    if work_notes:
        log_activity(conn, "incident", number, author, "work_notes", message=work_notes)
    if comments:
        log_activity(conn, "incident", number, author, "comments", message=comments)
        
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route("/api/incidents/<number>", methods=["DELETE"])
def delete_incident(number):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM incidents WHERE number = ?", (number,))
    cursor.execute("DELETE FROM activity_logs WHERE record_number = ?", (number,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

# --- PROBLEMS API ---

@app.route("/api/problems", methods=["GET"])
def get_problems():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*, 
               u.name as assigned_to_name, 
               g.name as assignment_group_name
        FROM problems p
        LEFT JOIN users u ON p.assigned_to = u.id
        LEFT JOIN groups g ON p.assignment_group = g.id
        ORDER BY p.number DESC
    """)
    problems = [problem_to_json(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(problems)

@app.route("/api/problems", methods=["POST"])
def create_problem():
    data = request.json or {}
    author = data.get("updated_by", "admin")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT number FROM problems ORDER BY number DESC LIMIT 1")
    row = cursor.fetchone()
    if row:
        last_num = int(row["number"].replace("PRB", ""))
        new_number = f"PRB{last_num + 1:07d}"
    else:
        new_number = "PRB0000101"
        
    short_description = data.get("short_description", "No short description")
    description = data.get("description", "")
    state = data.get("state", "New")
    impact = int(data.get("impact", 3))
    urgency = int(data.get("urgency", 3))
    priority = calculate_priority(impact, urgency)
    assignment_group = data.get("assignment_group")
    assigned_to = data.get("assigned_to")
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("""
        INSERT INTO problems (
            number, state, short_description, description, impact, urgency, priority, 
            assignment_group, assigned_to, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (new_number, state, short_description, description, impact, urgency, priority,
          assignment_group, assigned_to, now_str, now_str))
    
    log_activity(conn, "problem", new_number, author, "audit", "created", None, None, f"Problem created by {author}")
    
    conn.commit()
    conn.close()
    return jsonify({"success": True, "number": new_number}), 201

@app.route("/api/problems/<number>", methods=["PUT"])
def update_problem(number):
    data = request.json or {}
    author = data.get("updated_by", "admin")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM problems WHERE number = ?", (number,))
    old_row = cursor.fetchone()
    if not old_row:
        conn.close()
        return jsonify({"error": "Problem not found"}), 404
    old_data = dict(old_row)
    
    state = data.get("state", old_data["state"])
    short_description = data.get("short_description", old_data["short_description"])
    description = data.get("description", old_data["description"])
    impact = int(data.get("impact", old_data["impact"]))
    urgency = int(data.get("urgency", old_data["urgency"]))
    priority = calculate_priority(impact, urgency)
    assignment_group = data.get("assignment_group", old_data["assignment_group"])
    assigned_to = data.get("assigned_to", old_data["assigned_to"])
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("""
        UPDATE problems
        SET state = ?, short_description = ?, description = ?, impact = ?, urgency = ?, priority = ?,
            assignment_group = ?, assigned_to = ?, updated_at = ?
        WHERE number = ?
    """, (state, short_description, description, impact, urgency, priority,
          assignment_group, assigned_to, now_str, number))
    
    # Simple audit logging for problem
    if old_data["state"] != state:
        log_activity(conn, "problem", number, author, "audit", "state", old_data["state"], state, f"State updated from {old_data['state']} to {state}")
        
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route("/api/problems/<number>", methods=["DELETE"])
def delete_problem(number):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM problems WHERE number = ?", (number,))
    cursor.execute("DELETE FROM activity_logs WHERE record_number = ?", (number,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

# --- CHANGE REQUESTS API ---

@app.route("/api/changes", methods=["GET"])
def get_changes():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.*, 
               u.name as assigned_to_name, 
               g.name as assignment_group_name
        FROM changes c
        LEFT JOIN users u ON c.assigned_to = u.id
        LEFT JOIN groups g ON c.assignment_group = g.id
        ORDER BY c.number DESC
    """)
    changes = [row_to_dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(changes)

@app.route("/api/changes", methods=["POST"])
def create_change():
    data = request.json or {}
    author = data.get("updated_by", "admin")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT number FROM changes ORDER BY number DESC LIMIT 1")
    row = cursor.fetchone()
    if row:
        last_num = int(row["number"].replace("CHG", ""))
        new_number = f"CHG{last_num + 1:07d}"
    else:
        new_number = "CHG0000101"
        
    short_description = data.get("short_description", "No short description")
    description = data.get("description", "")
    state = data.get("state", "New")
    type_ = data.get("type", "Normal")
    assignment_group = data.get("assignment_group")
    assigned_to = data.get("assigned_to")
    planned_start = data.get("planned_start")
    planned_end = data.get("planned_end")
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("""
        INSERT INTO changes (
            number, state, type, short_description, description, 
            assignment_group, assigned_to, planned_start, planned_end, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (new_number, state, type_, short_description, description,
          assignment_group, assigned_to, planned_start, planned_end, now_str, now_str))
    
    log_activity(conn, "change", new_number, author, "audit", "created", None, None, f"Change Request created by {author}")
    
    conn.commit()
    conn.close()
    return jsonify({"success": True, "number": new_number}), 201

@app.route("/api/changes/<number>", methods=["PUT"])
def update_change(number):
    data = request.json or {}
    author = data.get("updated_by", "admin")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM changes WHERE number = ?", (number,))
    old_row = cursor.fetchone()
    if not old_row:
        conn.close()
        return jsonify({"error": "Change not found"}), 404
    old_data = dict(old_row)
    
    state = data.get("state", old_data["state"])
    type_ = data.get("type", old_data["type"])
    short_description = data.get("short_description", old_data["short_description"])
    description = data.get("description", old_data["description"])
    assignment_group = data.get("assignment_group", old_data["assignment_group"])
    assigned_to = data.get("assigned_to", old_data["assigned_to"])
    planned_start = data.get("planned_start", old_data["planned_start"])
    planned_end = data.get("planned_end", old_data["planned_end"])
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("""
        UPDATE changes
        SET state = ?, type = ?, short_description = ?, description = ?,
            assignment_group = ?, assigned_to = ?, planned_start = ?, planned_end = ?, updated_at = ?
        WHERE number = ?
    """, (state, type_, short_description, description,
          assignment_group, assigned_to, planned_start, planned_end, now_str, number))
    
    if old_data["state"] != state:
        log_activity(conn, "change", number, author, "audit", "state", old_data["state"], state, f"State updated from {old_data['state']} to {state}")
        
    conn.commit()
    conn.close()
    return jsonify({"success": True})

@app.route("/api/changes/<number>", methods=["DELETE"])
def delete_change(number):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM changes WHERE number = ?", (number,))
    cursor.execute("DELETE FROM activity_logs WHERE record_number = ?", (number,))
    conn.commit()
    conn.close()
    return jsonify({"success": True})

# --- ACTIVITY LOGS API ---

@app.route("/api/activity_logs/<number>", methods=["GET"])
def get_activity_logs(number):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.*, u.name as author_name
        FROM activity_logs a
        LEFT JOIN users u ON a.author = u.id
        WHERE a.record_number = ?
        ORDER BY a.created_at DESC, a.id DESC
    """, (number,))
    logs = [row_to_dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(logs)

if __name__ == "__main__":
    app.run(port=5000, debug=True)
