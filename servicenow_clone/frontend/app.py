import streamlit as st
import requests
import json
from datetime import datetime

# Set page config for premium corporate style
st.set_page_config(
    page_title="ServiceNow - Next Experience Clone",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

from styles import get_custom_css
import components as ui

# Inject premium custom CSS styles
st.markdown(get_custom_css(), unsafe_allow_html=True)

# API endpoint config
API_BASE = "http://127.0.0.1:5000/api"

# Define local priority matrix calculations (matches backend)
PRIORITY_LABELS = {
    1: "1 - Critical",
    2: "2 - High",
    3: "3 - Moderate",
    4: "4 - Low",
    5: "5 - Planning"
}
def calculate_local_priority(impact_str, urgency_str):
    impact = int(impact_str.split()[0])
    urgency = int(urgency_str.split()[0])
    
    matrix = {
        (1, 1): 1, (1, 2): 2, (1, 3): 3,
        (2, 1): 2, (2, 2): 3, (2, 3): 4,
        (3, 1): 3, (3, 2): 4, (3, 3): 5
    }
    prio_val = matrix.get((impact, urgency), 3)
    return PRIORITY_LABELS[prio_val]

# --- API HELPER FUNCTIONS ---
def api_request(method, endpoint, data=None, params=None):
    url = f"{API_BASE}/{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, params=params)
        elif method == "POST":
            response = requests.post(url, json=data)
        elif method == "PUT":
            response = requests.put(url, json=data)
        elif method == "DELETE":
            response = requests.delete(url)
            
        if response.status_code in [200, 201]:
            return response.json()
        return {"error": f"API returned status {response.status_code}"}
    except requests.exceptions.ConnectionError:
        return {"error": "CONNECTION_FAILED"}

# --- INITIALIZE SESSION STATE ---
if "active_view" not in st.session_state:
    st.session_state.active_view = "dashboard"
if "selected_record" not in st.session_state:
    st.session_state.selected_record = None
if "current_user" not in st.session_state:
    # Default active user
    st.session_state.current_user = {
        "id": "admin",
        "name": "System Administrator",
        "role": "admin",
        "group_id": "service_desk"
    }

# --- FETCH SUPPORTING DATA ---
users_data = api_request("GET", "users")
groups_data = api_request("GET", "groups")

# Handle API Connection failures gracefully
if isinstance(users_data, dict) and users_data.get("error") == "CONNECTION_FAILED":
    st.error("🔌 **Flask Backend Offline**")
    st.warning("Please ensure the Flask backend API server is running on `http://127.0.0.1:5000`.")
    st.info("Run `python run.py` in your terminal to launch both Flask and Streamlit simultaneously.")
    st.stop()

# Build mappings
users_list = users_data if isinstance(users_data, list) else []
groups_list = groups_data if isinstance(groups_data, list) else []

user_names_map = {u["id"]: u["name"] for u in users_list}
group_names_map = {g["id"]: g["name"] for g in groups_list}

# --- SIDEBAR: USER switcher & filter navigator ---
with st.sidebar:
    # Role / User switcher for rich demo simulation
    st.subheader("Simulate Active User")
    sim_user_options = {u["name"]: u for u in users_list}
    current_sim_name = st.session_state.current_user["name"]
    
    sim_select = st.selectbox(
        "Select Role / User Context:",
        options=list(sim_user_options.keys()),
        index=list(sim_user_options.keys()).index(current_sim_name) if current_sim_name in sim_user_options else 0,
        key="user_switcher"
    )
    
    if sim_select:
        selected_sim_user = sim_user_options[sim_select]
        if selected_sim_user["id"] != st.session_state.current_user["id"]:
            st.session_state.current_user = selected_sim_user
            st.rerun()
            
    st.write("---")
    
    # Filter Navigator Search
    filter_input = st.text_input("Filter navigator...", placeholder="Search modules (e.g. incident)", label_visibility="collapsed")

# Render Left Navigation Pane
new_view = ui.render_sidebar_navigation(filter_input)
if new_view:
    st.session_state.active_view = new_view
    st.session_state.selected_record = None

# --- TOP HEADER ---
ui.render_header(st.session_state.current_user["name"], st.session_state.current_user["role"])

# --- CONTROLLER VIEW ROUTER ---
view = st.session_state.active_view

if view == "dashboard":
    # Load dashboard elements
    incidents = api_request("GET", "incidents")
    problems = api_request("GET", "problems")
    changes = api_request("GET", "changes")
    ui.render_dashboard(incidents, problems, changes, st.session_state.current_user["id"])

elif view.startswith("incident_"):
    incidents = api_request("GET", "incidents")
    
    if view == "incident_all":
        ui.render_record_list(incidents, "Incidents Table - All Records", "incident")
        
    elif view == "incident_open":
        open_incs = [i for i in incidents if i["state"] in ["New", "In Progress", "On Hold"]]
        ui.render_record_list(open_incs, "Incidents Table - Open Records", "incident")
        
    elif view == "incident_assigned":
        my_incs = [i for i in incidents if i["assigned_to"] == st.session_state.current_user["id"]]
        ui.render_record_list(my_incs, "Incidents Table - Assigned to Me", "incident")
        
    elif view == "incident_resolved":
        res_incs = [i for i in incidents if i["state"] == "Resolved"]
        ui.render_record_list(res_incs, "Incidents Table - Resolved Records", "incident")
        
    elif view == "incident_new":
        ui.render_form_header("Create Incident")
        
        # Dual Column Layout
        col1, col2 = st.columns(2)
        
        with col1:
            caller_opts = {u["name"]: u["id"] for u in users_list}
            caller_sel = st.selectbox("Caller", options=list(caller_opts.keys()))
            
            category = st.selectbox("Category", ["Inquiry / Help", "Software", "Hardware", "Network", "Database"])
            subcat_map = {
                "Inquiry / Help": ["Email", "Local Printer", "Password Reset"],
                "Software": ["Operating System", "Office Suite", "Browsers"],
                "Hardware": ["Laptop / PC", "Monitor", "Keyboard / Mouse"],
                "Network": ["VPN", "Wi-Fi Access", "Ethernet Port"],
                "Database": ["Oracle", "SQL Server", "MongoDB"]
            }
            subcategory = st.selectbox("Subcategory", subcat_map.get(category, ["General"]))
            
        with col2:
            state = st.selectbox("State", ["New", "In Progress", "On Hold"], disabled=True)
            impact = st.selectbox("Impact", ["1 - High", "2 - Medium", "3 - Low"], index=1)
            urgency = st.selectbox("Urgency", ["1 - High", "2 - Medium", "3 - Low"], index=1)
            
            # Client-side dynamic priority calculation!
            prio_label = calculate_local_priority(impact, urgency)
            st.text_input("Priority", value=prio_label, disabled=True)
            
            # Assignment filters
            group_opts = {"-- Unassigned --": ""}
            group_opts.update({g["name"]: g["id"] for g in groups_list})
            group_sel = st.selectbox("Assignment Group", options=list(group_opts.keys()))
            
            # Filter assigned_to by group
            selected_grp_id = group_opts[group_sel]
            filtered_users = ["-- Unassigned --"]
            if selected_grp_id:
                filtered_users.extend([u["name"] for u in users_list if u["group_id"] == selected_grp_id])
            else:
                filtered_users.extend([u["name"] for u in users_list if u["group_id"]])
                
            assigned_sel = st.selectbox("Assigned To", options=filtered_users)
            
        short_description = st.text_input("Short Description", placeholder="Brief description of the problem")
        description = st.text_area("Description", placeholder="Provide detailed steps or environment notes...")
        
        st.write("---")
        init_work_notes = st.text_area("Work notes (Private / Internal)", placeholder="Enter work notes here before submitting")
        
        btn_submit, btn_cancel = st.columns([1, 10])
        if btn_submit.button("Submit", type="primary"):
            if not short_description:
                st.error("Short description is required to submit.")
            else:
                payload = {
                    "caller": caller_opts[caller_sel],
                    "category": category,
                    "subcategory": subcategory,
                    "state": "New",
                    "impact": int(impact.split()[0]),
                    "urgency": int(urgency.split()[0]),
                    "assignment_group": selected_grp_id if selected_grp_id else None,
                    "assigned_to": next((u["id"] for u in users_list if u["name"] == assigned_sel), None) if assigned_sel != "-- Unassigned --" else None,
                    "short_description": short_description,
                    "description": description,
                    "work_notes": init_work_notes if init_work_notes else None,
                    "updated_by": st.session_state.current_user["id"]
                }
                res = api_request("POST", "incidents", data=payload)
                if "error" not in res:
                    st.success(f"Incident {res['number']} submitted successfully!")
                    st.session_state.active_view = "incident_all"
                    st.rerun()
                else:
                    st.error("Failed to create incident.")
                    
        if btn_cancel.button("Cancel"):
            st.session_state.active_view = "incident_all"
            st.rerun()

elif view == "incident_form":
    inc_num = st.session_state.selected_record
    inc = api_request("GET", f"incidents/{inc_num}")
    
    if "error" in inc:
        st.error(f"Error loading record: {inc['error']}")
    else:
        # Form header
        ui.render_form_header("Incident Form", inc["number"])
        
        # Action Buttons row
        act_col1, act_col2, act_col3, act_col4 = st.columns([1, 1.2, 1, 6])
        btn_update = act_col1.button("Update Record")
        
        btn_resolve = None
        if inc["state"] not in ["Resolved", "Closed"]:
            btn_resolve = act_col2.button("Resolve Incident", type="primary")
        else:
            act_col2.write("")
            
        btn_delete = act_col3.button("Delete")
        
        # Dual column forms
        col1, col2 = st.columns(2)
        
        with col1:
            caller_opts = {u["name"]: u["id"] for u in users_list}
            current_caller_name = user_names_map.get(inc["caller"], inc["caller"])
            caller_sel = st.selectbox(
                "Caller", 
                options=list(caller_opts.keys()),
                index=list(caller_opts.keys()).index(current_caller_name) if current_caller_name in caller_opts else 0
            )
            
            category = st.selectbox(
                "Category", 
                ["Inquiry / Help", "Software", "Hardware", "Network", "Database"],
                index=["Inquiry / Help", "Software", "Hardware", "Network", "Database"].index(inc["category"]) if inc["category"] in ["Inquiry / Help", "Software", "Hardware", "Network", "Database"] else 0
            )
            
            subcat_map = {
                "Inquiry / Help": ["Email", "Local Printer", "Password Reset"],
                "Software": ["Operating System", "Office Suite", "Browsers"],
                "Hardware": ["Laptop / PC", "Monitor", "Keyboard / Mouse"],
                "Network": ["VPN", "Wi-Fi Access", "Ethernet Port"],
                "Database": ["Oracle", "SQL Server", "MongoDB"]
            }
            sub_opts = subcat_map.get(category, ["General"])
            sub_idx = sub_opts.index(inc["subcategory"]) if inc["subcategory"] in sub_opts else 0
            subcategory = st.selectbox("Subcategory", sub_opts, index=sub_idx)
            
        with col2:
            state_opts = ["New", "In Progress", "On Hold", "Resolved", "Closed"]
            state = st.selectbox("State", state_opts, index=state_opts.index(inc["state"]))
            
            impact_opts = ["1 - High", "2 - Medium", "3 - Low"]
            imp_idx = next((i for i, x in enumerate(impact_opts) if x.startswith(str(inc["impact"]))), 1)
            impact = st.selectbox("Impact", impact_opts, index=imp_idx)
            
            urgency_opts = ["1 - High", "2 - Medium", "3 - Low"]
            urg_idx = next((i for i, x in enumerate(urgency_opts) if x.startswith(str(inc["urgency"]))), 1)
            urgency = st.selectbox("Urgency", urgency_opts, index=urg_idx)
            
            # Local calculation
            prio_label = calculate_local_priority(impact, urgency)
            st.text_input("Priority", value=prio_label, disabled=True)
            
            # Assignment Groups
            group_opts = {"-- Unassigned --": ""}
            group_opts.update({g["name"]: g["id"] for g in groups_list})
            current_grp_name = group_names_map.get(inc["assignment_group"], "-- Unassigned --")
            group_sel = st.selectbox(
                "Assignment Group", 
                options=list(group_opts.keys()),
                index=list(group_opts.keys()).index(current_grp_name) if current_grp_name in group_opts else 0
            )
            
            # Dynamic filter assigned to group
            selected_grp_id = group_opts[group_sel]
            filtered_users = ["-- Unassigned --"]
            if selected_grp_id:
                filtered_users.extend([u["name"] for u in users_list if u["group_id"] == selected_grp_id])
            else:
                filtered_users.extend([u["name"] for u in users_list if u["group_id"]])
                
            current_assigned_name = user_names_map.get(inc["assigned_to"], "-- Unassigned --")
            assigned_sel = st.selectbox(
                "Assigned To", 
                options=filtered_users,
                index=filtered_users.index(current_assigned_name) if current_assigned_name in filtered_users else 0
            )
            
        short_description = st.text_input("Short Description", value=inc["short_description"])
        description = st.text_area("Description", value=inc["description"] or "")
        
        st.write("---")
        
        # ServiceNow Tabs
        tab_notes, tab_resolution, tab_related = st.tabs(["📝 Notes / Activity", "✅ Resolution Details", "🔗 Related Records"])
        
        with tab_notes:
            st.subheader("Stream Feeds & Comments")
            col_cn1, col_cn2 = st.columns(2)
            with col_cn1:
                input_comments = st.text_area("Customer Comments (Visible to Caller)", placeholder="Type comments here...")
            with col_cn2:
                input_work_notes = st.text_area("Work Notes (Private / ITIL-only)", placeholder="Type private work notes...")
                
            # Render Activity Feed
            st.write("**Activity Stream timeline (newest first)**")
            logs = api_request("GET", f"activity_logs/{inc_num}")
            ui.render_activity_stream(logs)
            
        with tab_resolution:
            st.subheader("Resolution Information")
            is_resolved = (state in ["Resolved", "Closed"])
            
            res_codes = ["Solved (Permanently)", "Solved (Workaround)", "Not Solved (Not Reproducible)", "Cancelled"]
            res_code_idx = res_codes.index(inc["close_code"]) if inc["close_code"] in res_codes else 0
            
            close_code = st.selectbox("Resolution Code", res_codes, index=res_code_idx, disabled=not is_resolved)
            close_notes = st.text_area("Resolution Notes", value=inc["close_notes"] or "", disabled=not is_resolved)
            
            if is_resolved:
                st.caption(f"Resolved by: **{user_names_map.get(inc['resolved_by'], inc['resolved_by'])}** at **{inc['resolved_at']}**")
                if inc["closed_by"]:
                    st.caption(f"Closed by: **{user_names_map.get(inc['closed_by'], inc['closed_by'])}** at **{inc['closed_at']}**")
            else:
                st.info("State must be set to 'Resolved' or 'Closed' to input resolution details.")
                
        with tab_related:
            st.subheader("Related Configuration / Process Elements")
            problems_list = api_request("GET", "problems") or []
            changes_list = api_request("GET", "changes") or []
            
            prob_opts = {"-- None --": ""}
            prob_opts.update({f"{p['number']} - {p['short_description']}": p["number"] for p in problems_list})
            # Problem resolution link
            # Search if we can bind
            st.selectbox("Related Problem", options=list(prob_opts.keys()))
            
            chg_opts = {"-- None --": ""}
            chg_opts.update({f"{c['number']} - {c['short_description']}": c["number"] for c in changes_list})
            st.selectbox("Related Change Request", options=list(chg_opts.keys()))
            
        # Update or Resolve logic
        payload = {
            "caller": caller_opts[caller_sel],
            "category": category,
            "subcategory": subcategory,
            "state": state,
            "impact": int(impact.split()[0]),
            "urgency": int(urgency.split()[0]),
            "assignment_group": selected_grp_id if selected_grp_id else None,
            "assigned_to": next((u["id"] for u in users_list if u["name"] == assigned_sel), None) if assigned_sel != "-- Unassigned --" else None,
            "short_description": short_description,
            "description": description,
            "close_code": close_code if is_resolved else None,
            "close_notes": close_notes if is_resolved else None,
            "work_notes": input_work_notes if input_work_notes else None,
            "comments": input_comments if input_comments else None,
            "updated_by": st.session_state.current_user["id"]
        }
        
        if btn_update:
            res = api_request("PUT", f"incidents/{inc_num}", data=payload)
            if "error" not in res:
                st.success("Record updated successfully!")
                st.rerun()
            else:
                st.error("Failed to update record.")
                
        if btn_resolve:
            payload["state"] = "Resolved"
            payload["close_code"] = "Solved (Permanently)"
            payload["close_notes"] = "Resolved via Portal button actions."
            res = api_request("PUT", f"incidents/{inc_num}", data=payload)
            if "error" not in res:
                st.success("Incident resolved!")
                st.rerun()
            else:
                st.error("Failed to resolve incident.")
                
        if btn_delete:
            res = api_request("DELETE", f"incidents/{inc_num}")
            if "error" not in res:
                st.success("Record deleted successfully.")
                st.session_state.active_view = "incident_all"
                st.session_state.selected_record = None
                st.rerun()
            else:
                st.error("Failed to delete record.")

elif view == "problem_all":
    problems = api_request("GET", "problems")
    ui.render_record_list(problems, "Problem Table - All Records", "problem")

elif view == "problem_new":
    ui.render_form_header("Create Problem")
    col1, col2 = st.columns(2)
    with col1:
        short_description = st.text_input("Short Description", placeholder="Describe the root-cause issue")
        description = st.text_area("Description")
    with col2:
        state = st.selectbox("State", ["New", "Under Investigation", "Known Error"], index=0)
        impact = st.selectbox("Impact", ["1 - High", "2 - Medium", "3 - Low"], index=1)
        urgency = st.selectbox("Urgency", ["1 - High", "2 - Medium", "3 - Low"], index=1)
        
        group_opts = {"-- Unassigned --": ""}
        group_opts.update({g["name"]: g["id"] for g in groups_list})
        group_sel = st.selectbox("Assignment Group", options=list(group_opts.keys()))
        
        selected_grp_id = group_opts[group_sel]
        filtered_users = ["-- Unassigned --"]
        if selected_grp_id:
            filtered_users.extend([u["name"] for u in users_list if u["group_id"] == selected_grp_id])
        else:
            filtered_users.extend([u["name"] for u in users_list if u["group_id"]])
        assigned_sel = st.selectbox("Assigned To", options=filtered_users)
        
    btn_submit, btn_cancel = st.columns([1, 10])
    if btn_submit.button("Submit", type="primary"):
        if not short_description:
            st.error("Short description is required.")
        else:
            payload = {
                "short_description": short_description,
                "description": description,
                "state": state,
                "impact": int(impact.split()[0]),
                "urgency": int(urgency.split()[0]),
                "assignment_group": selected_grp_id if selected_grp_id else None,
                "assigned_to": next((u["id"] for u in users_list if u["name"] == assigned_sel), None) if assigned_sel != "-- Unassigned --" else None,
                "updated_by": st.session_state.current_user["id"]
            }
            res = api_request("POST", "problems", data=payload)
            if "error" not in res:
                st.success(f"Problem {res['number']} submitted.")
                st.session_state.active_view = "problem_all"
                st.rerun()
            else:
                st.error("Failed to create Problem.")
    if btn_cancel.button("Cancel"):
        st.session_state.active_view = "problem_all"
        st.rerun()

elif view == "problem_form":
    prob_num = st.session_state.selected_record
    # Search and fetch problem details...
    problems = api_request("GET", "problems") or []
    prob = next((p for p in problems if p["number"] == prob_num), None)
    
    if not prob:
        st.error("Problem record not found.")
    else:
        ui.render_form_header("Problem Form", prob["number"])
        act_col1, act_col2, act_col3 = st.columns([1, 1, 8])
        btn_update = act_col1.button("Update Record")
        btn_delete = act_col2.button("Delete")
        
        col1, col2 = st.columns(2)
        with col1:
            short_description = st.text_input("Short Description", value=prob["short_description"])
            description = st.text_area("Description", value=prob["description"] or "")
        with col2:
            state_opts = ["New", "Under Investigation", "Known Error", "Resolved", "Closed"]
            state = st.selectbox("State", state_opts, index=state_opts.index(prob["state"]) if prob["state"] in state_opts else 0)
            
            impact_opts = ["1 - High", "2 - Medium", "3 - Low"]
            imp_idx = next((i for i, x in enumerate(impact_opts) if x.startswith(str(prob["impact"]))), 1)
            impact = st.selectbox("Impact", impact_opts, index=imp_idx)
            
            urgency_opts = ["1 - High", "2 - Medium", "3 - Low"]
            urg_idx = next((i for i, x in enumerate(urgency_opts) if x.startswith(str(prob["urgency"]))), 1)
            urgency = st.selectbox("Urgency", urgency_opts, index=urg_idx)
            
            # Local calculation
            prio_label = calculate_local_priority(impact, urgency)
            st.text_input("Priority", value=prio_label, disabled=True)
            
            group_opts = {"-- Unassigned --": ""}
            group_opts.update({g["name"]: g["id"] for g in groups_list})
            current_grp_name = group_names_map.get(prob["assignment_group"], "-- Unassigned --")
            group_sel = st.selectbox(
                "Assignment Group", 
                options=list(group_opts.keys()),
                index=list(group_opts.keys()).index(current_grp_name) if current_grp_name in group_opts else 0
            )
            
            selected_grp_id = group_opts[group_sel]
            filtered_users = ["-- Unassigned --"]
            if selected_grp_id:
                filtered_users.extend([u["name"] for u in users_list if u["group_id"] == selected_grp_id])
            else:
                filtered_users.extend([u["name"] for u in users_list if u["group_id"]])
                
            current_assigned_name = user_names_map.get(prob["assigned_to"], "-- Unassigned --")
            assigned_sel = st.selectbox(
                "Assigned To", 
                options=filtered_users,
                index=filtered_users.index(current_assigned_name) if current_assigned_name in filtered_users else 0
            )
            
        st.write("---")
        st.subheader("Auditing Activity Stream")
        logs = api_request("GET", f"activity_logs/{prob_num}")
        ui.render_activity_stream(logs)
        
        payload = {
            "short_description": short_description,
            "description": description,
            "state": state,
            "impact": int(impact.split()[0]),
            "urgency": int(urgency.split()[0]),
            "assignment_group": selected_grp_id if selected_grp_id else None,
            "assigned_to": next((u["id"] for u in users_list if u["name"] == assigned_sel), None) if assigned_sel != "-- Unassigned --" else None,
            "updated_by": st.session_state.current_user["id"]
        }
        
        if btn_update:
            res = api_request("PUT", f"problems/{prob_num}", data=payload)
            if "error" not in res:
                st.success("Problem updated successfully!")
                st.rerun()
            else:
                st.error("Failed to update Problem.")
                
        if btn_delete:
            res = api_request("DELETE", f"problems/{prob_num}")
            if "error" not in res:
                st.success("Problem record deleted.")
                st.session_state.active_view = "problem_all"
                st.session_state.selected_record = None
                st.rerun()

elif view == "change_all":
    changes = api_request("GET", "changes")
    ui.render_record_list(changes, "Change Table - All Records", "change")

elif view == "change_new":
    ui.render_form_header("Create Change Request")
    col1, col2 = st.columns(2)
    with col1:
        short_description = st.text_input("Short Description", placeholder="Enter change goal")
        description = st.text_area("Description")
        chg_type = st.selectbox("Change Type", ["Normal", "Standard", "Emergency"])
    with col2:
        state = st.selectbox("State", ["New", "Assess", "Authorize", "Scheduled", "Closed"], index=0)
        
        group_opts = {"-- Unassigned --": ""}
        group_opts.update({g["name"]: g["id"] for g in groups_list})
        group_sel = st.selectbox("Assignment Group", options=list(group_opts.keys()))
        
        selected_grp_id = group_opts[group_sel]
        filtered_users = ["-- Unassigned --"]
        if selected_grp_id:
            filtered_users.extend([u["name"] for u in users_list if u["group_id"] == selected_grp_id])
        else:
            filtered_users.extend([u["name"] for u in users_list if u["group_id"]])
        assigned_sel = st.selectbox("Assigned To", options=filtered_users)
        
        planned_start = st.text_input("Planned Start Date/Time", value=datetime.now().strftime("%Y-%m-%d 22:00:00"))
        planned_end = st.text_input("Planned End Date/Time", value=(datetime.now()).strftime("%Y-%m-%d 23:59:59"))
        
    btn_submit, btn_cancel = st.columns([1, 10])
    if btn_submit.button("Submit", type="primary"):
        if not short_description:
            st.error("Short description is required.")
        else:
            payload = {
                "short_description": short_description,
                "description": description,
                "state": state,
                "type": chg_type,
                "assignment_group": selected_grp_id if selected_grp_id else None,
                "assigned_to": next((u["id"] for u in users_list if u["name"] == assigned_sel), None) if assigned_sel != "-- Unassigned --" else None,
                "planned_start": planned_start,
                "planned_end": planned_end,
                "updated_by": st.session_state.current_user["id"]
            }
            res = api_request("POST", "changes", data=payload)
            if "error" not in res:
                st.success(f"Change request {res['number']} submitted.")
                st.session_state.active_view = "change_all"
                st.rerun()
            else:
                st.error("Failed to create Change Request.")
    if btn_cancel.button("Cancel"):
        st.session_state.active_view = "change_all"
        st.rerun()

elif view == "change_form":
    chg_num = st.session_state.selected_record
    changes = api_request("GET", "changes") or []
    chg = next((c for c in changes if c["number"] == chg_num), None)
    
    if not chg:
        st.error("Change record not found.")
    else:
        ui.render_form_header("Change Request Form", chg["number"])
        act_col1, act_col2, act_col3 = st.columns([1, 1, 8])
        btn_update = act_col1.button("Update Record")
        btn_delete = act_col2.button("Delete")
        
        col1, col2 = st.columns(2)
        with col1:
            short_description = st.text_input("Short Description", value=chg["short_description"])
            description = st.text_area("Description", value=chg["description"] or "")
            
            type_opts = ["Normal", "Standard", "Emergency"]
            chg_type = st.selectbox("Change Type", type_opts, index=type_opts.index(chg["type"]) if chg["type"] in type_opts else 0)
        with col2:
            state_opts = ["New", "Assess", "Authorize", "Scheduled", "Implement", "Review", "Closed"]
            state = st.selectbox("State", state_opts, index=state_opts.index(chg["state"]) if chg["state"] in state_opts else 0)
            
            group_opts = {"-- Unassigned --": ""}
            group_opts.update({g["name"]: g["id"] for g in groups_list})
            current_grp_name = group_names_map.get(chg["assignment_group"], "-- Unassigned --")
            group_sel = st.selectbox(
                "Assignment Group", 
                options=list(group_opts.keys()),
                index=list(group_opts.keys()).index(current_grp_name) if current_grp_name in group_opts else 0
            )
            
            selected_grp_id = group_opts[group_sel]
            filtered_users = ["-- Unassigned --"]
            if selected_grp_id:
                filtered_users.extend([u["name"] for u in users_list if u["group_id"] == selected_grp_id])
            else:
                filtered_users.extend([u["name"] for u in users_list if u["group_id"]])
                
            current_assigned_name = user_names_map.get(chg["assigned_to"], "-- Unassigned --")
            assigned_sel = st.selectbox(
                "Assigned To", 
                options=filtered_users,
                index=filtered_users.index(current_assigned_name) if current_assigned_name in filtered_users else 0
            )
            
            planned_start = st.text_input("Planned Start Date/Time", value=chg["planned_start"] or "")
            planned_end = st.text_input("Planned End Date/Time", value=chg["planned_end"] or "")
            
        st.write("---")
        st.subheader("Auditing Activity Stream")
        logs = api_request("GET", f"activity_logs/{chg_num}")
        ui.render_activity_stream(logs)
        
        payload = {
            "short_description": short_description,
            "description": description,
            "state": state,
            "type": chg_type,
            "assignment_group": selected_grp_id if selected_grp_id else None,
            "assigned_to": next((u["id"] for u in users_list if u["name"] == assigned_sel), None) if assigned_sel != "-- Unassigned --" else None,
            "planned_start": planned_start,
            "planned_end": planned_end,
            "updated_by": st.session_state.current_user["id"]
        }
        
        if btn_update:
            res = api_request("PUT", f"changes/{chg_num}", data=payload)
            if "error" not in res:
                st.success("Change request updated successfully!")
                st.rerun()
            else:
                st.error("Failed to update Change request.")
                
        if btn_delete:
            res = api_request("DELETE", f"changes/{chg_num}")
            if "error" not in res:
                st.success("Change request record deleted.")
                st.session_state.active_view = "change_all"
                st.session_state.selected_record = None
                st.rerun()

elif view == "admin_users":
    st.subheader("👥 System Administration - Users")
    st.write("Current active accounts registered in this ServiceNow instance.")
    
    df_users = pd.DataFrame(users_list)
    if not df_users.empty:
        # Style and project nicely
        df_users["Role Mode"] = df_users["role"].str.upper()
        df_users["Email ID"] = df_users["email"]
        df_users["Group Access"] = df_users["group_name"].fillna("None")
        
        st.table(df_users[["id", "name", "Email ID", "Role Mode", "Group Access"]])
    else:
        st.warning("No users seeded.")

elif view == "admin_groups":
    st.subheader("🏢 System Administration - Assignment Groups")
    st.write("Operational support queues and escalation groups.")
    
    df_groups = pd.DataFrame(groups_list)
    if not df_groups.empty:
        st.table(df_groups[["id", "name"]])
    else:
        st.warning("No groups seeded.")
