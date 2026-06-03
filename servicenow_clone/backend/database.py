import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "servicenow.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Drop existing tables to ensure clean seeding if needed,
    # but let's just create if not exists
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS groups (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        role TEXT NOT NULL,
        group_id TEXT,
        FOREIGN KEY (group_id) REFERENCES groups(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS incidents (
        number TEXT PRIMARY KEY,
        caller TEXT NOT NULL,
        category TEXT NOT NULL,
        subcategory TEXT NOT NULL,
        short_description TEXT NOT NULL,
        description TEXT,
        state TEXT NOT NULL,
        impact INTEGER NOT NULL,
        urgency INTEGER NOT NULL,
        priority INTEGER NOT NULL,
        assignment_group TEXT,
        assigned_to TEXT,
        close_code TEXT,
        close_notes TEXT,
        resolved_by TEXT,
        resolved_at TEXT,
        closed_by TEXT,
        closed_at TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (caller) REFERENCES users(id),
        FOREIGN KEY (assignment_group) REFERENCES groups(id),
        FOREIGN KEY (assigned_to) REFERENCES users(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS problems (
        number TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        short_description TEXT NOT NULL,
        description TEXT,
        impact INTEGER NOT NULL,
        urgency INTEGER NOT NULL,
        priority INTEGER NOT NULL,
        assignment_group TEXT,
        assigned_to TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (assignment_group) REFERENCES groups(id),
        FOREIGN KEY (assigned_to) REFERENCES users(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS changes (
        number TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        type TEXT NOT NULL,
        short_description TEXT NOT NULL,
        description TEXT,
        assignment_group TEXT,
        assigned_to TEXT,
        planned_start TEXT,
        planned_end TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (assignment_group) REFERENCES groups(id),
        FOREIGN KEY (assigned_to) REFERENCES users(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS activity_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        record_type TEXT NOT NULL,
        record_number TEXT NOT NULL,
        author TEXT NOT NULL,
        type TEXT NOT NULL, -- 'work_notes', 'comments', 'audit'
        field TEXT,
        old_value TEXT,
        new_value TEXT,
        message TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (author) REFERENCES users(id)
    )
    """)

    conn.commit()
    seed_data(conn)
    conn.close()

def seed_data(conn):
    cursor = conn.cursor()
    
    # Check if we already have data
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] > 0:
        return # Database already seeded

    # Seed Groups
    groups = [
        ("service_desk", "Service Desk"),
        ("database", "Database Support"),
        ("network", "Network Operations"),
        ("software", "Software Engineering"),
        ("hardware", "Hardware Support")
    ]
    cursor.executemany("INSERT INTO groups (id, name) VALUES (?, ?)", groups)

    # Seed Users
    users = [
        ("admin", "System Administrator", "admin@example.com", "admin", "service_desk"),
        ("john.doe", "John Doe", "john.doe@example.com", "itil", "database"),
        ("jane.smith", "Jane Smith", "jane.smith@example.com", "itil", "network"),
        ("bob.jones", "Bob Jones", "bob.jones@example.com", "itil", "software"),
        ("alice.wonder", "Alice Wonder", "alice.wonder@example.com", "user", None),
        ("user.caller", "End User Caller", "caller@example.com", "user", None)
    ]
    cursor.executemany("INSERT INTO users (id, name, email, role, group_id) VALUES (?, ?, ?, ?, ?)", users)

    now = datetime.now()
    t_3_days_ago = (now - timedelta(days=3)).strftime("%Y-%m-%d %H:%M:%S")
    t_2_days_ago = (now - timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")
    t_1_day_ago = (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
    t_now = now.strftime("%Y-%m-%d %H:%M:%S")

    # Seed Incidents
    incidents = [
        ("INC0009001", "alice.wonder", "Database", "Oracle", 
         "Unable to connect to Oracle database server on DB-01", 
         "Getting ORA-12154 TNS:could not resolve the connect identifier specified. It was working yesterday. Please check.", 
         "In Progress", 2, 1, 2, "database", "john.doe", None, None, None, None, None, None, t_3_days_ago, t_1_day_ago),
        
        ("INC0009002", "user.caller", "Network", "VPN", 
         "VPN connection drops frequently", 
         "I am trying to work from home but the Cisco AnyConnect VPN drops connection every 10-15 minutes. High impact on productivity.", 
         "New", 2, 2, 3, "network", "jane.smith", None, None, None, None, None, None, t_2_days_ago, t_2_days_ago),
        
        ("INC0009003", "alice.wonder", "Software", "Email", 
         "Microsoft Outlook crashes immediately on opening", 
         "When I double click Outlook, it shows the splash screen for 2 seconds then crashes without an error message. I've already tried rebooting.", 
         "New", 3, 2, 4, "service_desk", "admin", None, None, None, None, None, None, t_1_day_ago, t_1_day_ago)
    ]
    cursor.executemany("""
        INSERT INTO incidents (
            number, caller, category, subcategory, short_description, description, 
            state, impact, urgency, priority, assignment_group, assigned_to, 
            close_code, close_notes, resolved_by, resolved_at, closed_by, closed_at,
            created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, incidents)

    # Seed Problems
    problems = [
        ("PRB0000101", "Under Investigation", "Intermittent Oracle DB listener service crash issue",
         "The main Oracle database listener service drops connection under peak transaction cycles.",
         2, 1, 2, "database", "john.doe", t_3_days_ago, t_1_day_ago)
    ]
    cursor.executemany("""
        INSERT INTO problems (
            number, state, short_description, description, impact, urgency, priority,
            assignment_group, assigned_to, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, problems)

    # Seed Changes
    changes = [
        ("CHG0000101", "Scheduled", "Normal", "Add 64GB RAM to database server DB-01",
         "Physical installation of additional DDR5 RAM modules to resolve performance bottlenecks on DB-01.",
         "database", "john.doe", 
         (now + timedelta(days=5)).strftime("%Y-%m-%d 22:00:00"), 
         (now + timedelta(days=6)).strftime("%Y-%m-%d 02:00:00"), 
         t_3_days_ago, t_1_day_ago)
    ]
    cursor.executemany("""
        INSERT INTO changes (
            number, state, type, short_description, description,
            assignment_group, assigned_to, planned_start, planned_end, created_at, updated_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, changes)

    # Seed Activity Logs
    activity_logs = [
        # Logs for INC0009001
        ("incident", "INC0009001", "admin", "audit", "created", None, None, "Incident created by System Administrator", t_3_days_ago),
        ("incident", "INC0009001", "admin", "audit", "state", "New", "In Progress", "State updated from New to In Progress", t_2_days_ago),
        ("incident", "INC0009001", "john.doe", "work_notes", None, None, None, "I checked the DB listener and confirmed it is running. Checking network routes next.", t_2_days_ago),
        ("incident", "INC0009001", "john.doe", "comments", None, None, None, "Hi Alice, could you try restarting your Cisco VPN client and trying the DB connection again?", t_1_day_ago),
        
        # Logs for INC0009002
        ("incident", "INC0009002", "user.caller", "audit", "created", None, None, "Incident created by End User Caller", t_2_days_ago),
        
        # Logs for INC0009003
        ("incident", "INC0009003", "alice.wonder", "audit", "created", None, None, "Incident created by Alice Wonder", t_1_day_ago),
    ]
    
    cursor.executemany("""
        INSERT INTO activity_logs (
            record_type, record_number, author, type, field, old_value, new_value, message, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, activity_logs)

    conn.commit()

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully at:", DB_PATH)
