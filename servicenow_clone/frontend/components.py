import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# Priority and State badge helper functions
def get_priority_badge(priority_str):
    if "1" in priority_str or "Critical" in priority_str:
        return f'<span class="badge badge-critical">{priority_str}</span>'
    elif "2" in priority_str or "High" in priority_str:
        return f'<span class="badge badge-high">{priority_str}</span>'
    elif "3" in priority_str or "Moderate" in priority_str:
        return f'<span class="badge badge-moderate">{priority_str}</span>'
    elif "4" in priority_str or "Low" in priority_str:
        return f'<span class="badge badge-low">{priority_str}</span>'
    else:
        return f'<span class="badge badge-planning">{priority_str}</span>'

def get_state_badge(state):
    state_clean = state.lower().replace(" ", "")
    if "new" in state_clean:
        return f'<span class="badge badge-new">{state}</span>'
    elif "inprogress" in state_clean or "investigation" in state_clean or "implement" in state_clean:
        return f'<span class="badge badge-inprogress">{state}</span>'
    elif "hold" in state_clean or "scheduled" in state_clean:
        return f'<span class="badge badge-onhold">{state}</span>'
    elif "resolve" in state_clean:
        return f'<span class="badge badge-resolved">{state}</span>'
    else:
        return f'<span class="badge badge-closed">{state}</span>'

# --- HEADER COMPONENT ---
def render_header(user_name, user_role):
    avatar_initials = "".join([part[0].upper() for part in user_name.split() if part])[:2]
    
    header_html = f"""
    <div class="polaris-header">
        <div class="polaris-brand">
            <div class="polaris-logo">S</div>
            <div class="polaris-title">servicenow <span style="font-weight:300; font-size:14px; opacity:0.8; margin-left:8px;">Next Experience</span></div>
        </div>
        <div style="font-size:13.5px; opacity:0.9; font-weight:500; letter-spacing:0.2px;">
            ITSM Service Portal
        </div>
        <div class="polaris-user">
            <div style="text-align: right;">
                <div style="font-weight: 600; font-size: 14px; color: #ffffff;">{user_name}</div>
                <div style="font-size: 11px; color: #94a3b8; text-transform: uppercase; font-weight:700;">{user_role}</div>
            </div>
            <div class="user-avatar">{avatar_initials}</div>
        </div>
    </div>
    """
    st.markdown(header_html, unsafe_allow_html=True)

# --- SIDEBAR NAVIGATION COMPONENT ---
def render_sidebar_navigation(filter_text):
    st.sidebar.markdown("""
        <div style="text-align: center; padding: 10px 0; border-bottom: 1px solid #334155; margin-bottom:15px;">
            <span style="font-size: 20px; font-weight: 700; color: #ffffff; letter-spacing: -0.5px;">Navigation</span>
        </div>
    """, unsafe_allow_html=True)
    
    # Navigation Structure Definition
    nav_structure = {
        "Dashboard": [
            ("📊 Dashboard", "dashboard")
        ],
        "Incident Management": [
            ("➕ Create New", "incident_new"),
            ("👤 Assigned to me", "incident_assigned"),
            ("🔓 Open Incidents", "incident_open"),
            ("✅ Resolved Incidents", "incident_resolved"),
            ("📁 All Incidents", "incident_all")
        ],
        "Problem Management": [
            ("➕ Create New Problem", "problem_new"),
            ("📁 All Problems", "problem_all")
        ],
        "Change Management": [
            ("➕ Create New Change", "change_new"),
            ("📁 All Changes", "change_all")
        ],
        "User Administration": [
            ("👥 All Users", "admin_users"),
            ("🏢 All Groups", "admin_groups")
        ]
    }
    
    selected_view = None
    
    # Simple navigation filter search implementation
    if filter_text:
        term = filter_text.lower()
        st.sidebar.caption("Filtered Navigation Results:")
        
        flat_results = []
        for category, items in nav_structure.items():
            for label, view_id in items:
                if term in label.lower() or term in category.lower():
                    flat_results.append((category, label, view_id))
                    
        if flat_results:
            for cat, label, view_id in flat_results:
                if st.sidebar.button(f"{cat} > {label}", key=f"filter_{view_id}", use_container_width=True):
                    selected_view = view_id
        else:
            st.sidebar.info("No matching modules found")
    else:
        # Render standard ServiceNow collapsibles (expanders)
        for category, items in nav_structure.items():
            # Keep dashboards and important groups expanded by default
            is_expanded = category in ["Dashboard", "Incident Management"]
            with st.sidebar.expander(category, expanded=is_expanded):
                for label, view_id in items:
                    # Highlight active view
                    active_class = "active" if st.session_state.get("active_view") == view_id else ""
                    if st.button(label, key=f"nav_{view_id}", use_container_width=True):
                        selected_view = view_id
                        
    return selected_view

# --- DASHBOARD COMPONENT ---
def render_dashboard(incidents, problems, changes, current_user_id):
    df_inc = pd.DataFrame(incidents) if incidents else pd.DataFrame()
    df_prb = pd.DataFrame(problems) if problems else pd.DataFrame()
    df_chg = pd.DataFrame(changes) if changes else pd.DataFrame()
    
    # Calculate key metrics
    total_open_inc = 0
    assigned_to_me_inc = 0
    high_priority_inc = 0
    resolved_inc = 0
    
    if not df_inc.empty:
        total_open_inc = len(df_inc[df_inc["state"].isin(["New", "In Progress", "On Hold"])])
        assigned_to_me_inc = len(df_inc[df_inc["assigned_to"] == current_user_id])
        high_priority_inc = len(df_inc[df_inc["priority"].isin([1, 2])])
        resolved_inc = len(df_inc[df_inc["state"] == "Resolved"])
        
    # Render premium Metric Cards with custom design styles
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-card" style="border-top: 4px solid #3b82f6;">
            <div class="metric-value">{total_open_inc}</div>
            <div class="metric-label">Active Incidents</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card" style="border-top: 4px solid #14b8a6;">
            <div class="metric-value">{assigned_to_me_inc}</div>
            <div class="metric-label">Assigned to Me</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-card" style="border-top: 4px solid #ef4444;">
            <div class="metric-value">{high_priority_inc}</div>
            <div class="metric-label">Critical & High</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-card" style="border-top: 4px solid #22c55e;">
            <div class="metric-value">{resolved_inc}</div>
            <div class="metric-label">Resolved / Solved</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.write("---")
    
    # Render Interactive Plotly Charts
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        st.subheader("Incidents by State")
        if not df_inc.empty:
            state_counts = df_inc["state"].value_counts().reset_index()
            state_counts.columns = ["State", "Count"]
            fig1 = px.pie(
                state_counts, 
                values="Count", 
                names="State", 
                hole=0.45,
                color_discrete_sequence=["#2563eb", "#60a5fa", "#fbbf24", "#10b981", "#64748b"]
            )
            fig1.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=300, showlegend=True)
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.info("No data available")
            
    with chart_col2:
        st.subheader("Incidents by Priority")
        if not df_inc.empty:
            prio_counts = df_inc["priority_label"].value_counts().reset_index()
            prio_counts.columns = ["Priority", "Count"]
            # Sort by priority order
            prio_counts = prio_counts.sort_values("Priority")
            fig2 = px.bar(
                prio_counts,
                x="Priority",
                y="Count",
                color="Priority",
                color_discrete_map={
                    "1 - Critical": "#ef4444",
                    "2 - High": "#f97316",
                    "3 - Moderate": "#facc15",
                    "4 - Low": "#4ade80",
                    "5 - Planning": "#94a3b8"
                }
            )
            fig2.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=300, showlegend=False)
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No data available")
            
    st.write("---")
    
    # 3rd chart: Assignment Group Load
    st.subheader("Assignment Group Workload (Active incidents)")
    if not df_inc.empty:
        active_df = df_inc[df_inc["state"].isin(["New", "In Progress", "On Hold"])]
        if not active_df.empty:
            group_counts = active_df["assignment_group_name"].fillna("Unassigned").value_counts().reset_index()
            group_counts.columns = ["Assignment Group", "Incidents Count"]
            fig3 = px.bar(
                group_counts,
                y="Assignment Group",
                x="Incidents Count",
                orientation="h",
                color="Assignment Group",
                color_discrete_sequence=px.colors.qualitative.Prism
            )
            fig3.update_layout(margin=dict(t=10, b=10, l=10, r=10), height=250, showlegend=False)
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info("No active incidents found.")
    else:
        st.info("No data available")

# --- RECORD LIST TABLE COMPONENT ---
def render_record_list(records, title, type_key="incident"):
    st.subheader(title)
    
    if not records:
        st.info(f"No {type_key} records found.")
        return
        
    df = pd.DataFrame(records)
    
    # Add a custom filter UI bar
    filter_col1, filter_col2 = st.columns([3, 1])
    with filter_col1:
        search_query = st.text_input("🔍 Filter list (numbers, short descriptions)...", key=f"search_{type_key}")
    with filter_col2:
        state_filter = st.selectbox("State filter", ["All States"] + list(df["state"].unique()), key=f"state_{type_key}")
        
    # Apply local quick filter
    if search_query:
        df = df[
            df["number"].str.contains(search_query, case=False) |
            df["short_description"].str.contains(search_query, case=False)
        ]
        
    if state_filter != "All States":
        df = df[df["state"] == state_filter]
        
    if df.empty:
        st.warning("No records matched your search filters.")
        return
        
    # Render standard columns
    if type_key == "incident":
        # Render clean header
        col_num, col_desc, col_caller, col_state, col_priority, col_group, col_user = st.columns([1.2, 3, 1.5, 1.2, 1.2, 1.5, 1.5])
        col_num.markdown("**Number**")
        col_desc.markdown("**Short Description**")
        col_caller.markdown("**Caller**")
        col_state.markdown("**State**")
        col_priority.markdown("**Priority**")
        col_group.markdown("**Group**")
        col_user.markdown("**Assigned To**")
        
        st.markdown('<div style="margin-top:-10px; border-bottom:2px solid #cbd5e1; margin-bottom:10px;"></div>', unsafe_allow_html=True)
        
        for idx, row in df.iterrows():
            c_num, c_desc, c_caller, c_state, c_priority, c_group, c_user = st.columns([1.2, 3, 1.5, 1.2, 1.2, 1.5, 1.5])
            
            # Interactive Number button (looks like link)
            if c_num.button(row["number"], key=f"btn_inc_{row['number']}", use_container_width=True):
                st.session_state.selected_record = row["number"]
                st.session_state.active_view = "incident_form"
                st.rerun()
                
            c_desc.markdown(f'<div style="font-size:13.5px; padding-top:4px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">{row["short_description"]}</div>', unsafe_allow_html=True)
            c_caller.markdown(f'<div style="font-size:13px; padding-top:4px;">{row.get("caller_name", row["caller"])}</div>', unsafe_allow_html=True)
            
            # Colored Badges
            c_state.markdown(f'<div style="padding-top:2px;">{get_state_badge(row["state"])}</div>', unsafe_allow_html=True)
            c_priority.markdown(f'<div style="padding-top:2px;">{get_priority_badge(row.get("priority_label", "3 - Moderate"))}</div>', unsafe_allow_html=True)
            
            c_group.markdown(f'<div style="font-size:13px; padding-top:4px;">{row.get("assignment_group_name") or "-"}</div>', unsafe_allow_html=True)
            c_user.markdown(f'<div style="font-size:13px; padding-top:4px;">{row.get("assigned_to_name") or "-"}</div>', unsafe_allow_html=True)
            st.markdown('<div style="border-bottom:1px solid #e2e8f0; margin: 4px 0;"></div>', unsafe_allow_html=True)
            
    elif type_key == "problem":
        col_num, col_desc, col_state, col_priority, col_group, col_user = st.columns([1.5, 4, 1.5, 1.5, 2, 2])
        col_num.markdown("**Number**")
        col_desc.markdown("**Short Description**")
        col_state.markdown("**State**")
        col_priority.markdown("**Priority**")
        col_group.markdown("**Group**")
        col_user.markdown("**Assigned To**")
        st.markdown('<div style="margin-top:-10px; border-bottom:2px solid #cbd5e1; margin-bottom:10px;"></div>', unsafe_allow_html=True)
        
        for idx, row in df.iterrows():
            c_num, c_desc, c_state, c_priority, c_group, c_user = st.columns([1.5, 4, 1.5, 1.5, 2, 2])
            if c_num.button(row["number"], key=f"btn_prb_{row['number']}", use_container_width=True):
                st.session_state.selected_record = row["number"]
                st.session_state.active_view = "problem_form"
                st.rerun()
                
            c_desc.markdown(f'<div style="font-size:13.5px; padding-top:4px;">{row["short_description"]}</div>', unsafe_allow_html=True)
            c_state.markdown(f'<div style="padding-top:2px;">{get_state_badge(row["state"])}</div>', unsafe_allow_html=True)
            c_priority.markdown(f'<div style="padding-top:2px;">{get_priority_badge(row.get("priority_label", "3 - Moderate"))}</div>', unsafe_allow_html=True)
            c_group.markdown(f'<div style="font-size:13px; padding-top:4px;">{row.get("assignment_group_name") or "-"}</div>', unsafe_allow_html=True)
            c_user.markdown(f'<div style="font-size:13px; padding-top:4px;">{row.get("assigned_to_name") or "-"}</div>', unsafe_allow_html=True)
            st.markdown('<div style="border-bottom:1px solid #e2e8f0; margin: 4px 0;"></div>', unsafe_allow_html=True)
            
    elif type_key == "change":
        col_num, col_desc, col_type, col_state, col_group, col_user = st.columns([1.5, 4, 1.5, 1.5, 2, 2])
        col_num.markdown("**Number**")
        col_desc.markdown("**Short Description**")
        col_type.markdown("**Type**")
        col_state.markdown("**State**")
        col_group.markdown("**Group**")
        col_user.markdown("**Assigned To**")
        st.markdown('<div style="margin-top:-10px; border-bottom:2px solid #cbd5e1; margin-bottom:10px;"></div>', unsafe_allow_html=True)
        
        for idx, row in df.iterrows():
            c_num, c_desc, c_type, c_state, c_group, c_user = st.columns([1.5, 4, 1.5, 1.5, 2, 2])
            if c_num.button(row["number"], key=f"btn_chg_{row['number']}", use_container_width=True):
                st.session_state.selected_record = row["number"]
                st.session_state.active_view = "change_form"
                st.rerun()
                
            c_desc.markdown(f'<div style="font-size:13.5px; padding-top:4px;">{row["short_description"]}</div>', unsafe_allow_html=True)
            c_type.markdown(f'<div style="font-size:13px; padding-top:4px;">{row["type"]}</div>', unsafe_allow_html=True)
            c_state.markdown(f'<div style="padding-top:2px;">{get_state_badge(row["state"])}</div>', unsafe_allow_html=True)
            c_group.markdown(f'<div style="font-size:13px; padding-top:4px;">{row.get("assignment_group_name") or "-"}</div>', unsafe_allow_html=True)
            c_user.markdown(f'<div style="font-size:13px; padding-top:4px;">{row.get("assigned_to_name") or "-"}</div>', unsafe_allow_html=True)
            st.markdown('<div style="border-bottom:1px solid #e2e8f0; margin: 4px 0;"></div>', unsafe_allow_html=True)

# --- REUSABLE ACTIVITY STREAM TIMELINE ---
def render_activity_stream(logs):
    if not logs:
        st.markdown("<div style='color:#64748b; font-size:13.5px; font-style:italic;'>No activity recorded on this record yet.</div>", unsafe_allow_html=True)
        return
        
    st.markdown('<div class="activity-container">', unsafe_allow_html=True)
    for log in logs:
        log_type = log["type"]
        author = log.get("author_name", log["author"])
        created = log["created_at"]
        msg = log["message"]
        
        if log_type == "work_notes":
            st.markdown(f"""
            <div class="work-note-card">
                <div class="work-note-header">
                    <span>🟡 Work Notes - {author}</span>
                    <span>{created}</span>
                </div>
                <div class="work-note-body">{msg}</div>
            </div>
            """, unsafe_allow_html=True)
            
        elif log_type == "comments":
            st.markdown(f"""
            <div class="comment-card">
                <div class="comment-header">
                    <span>🔵 Customer Comments - {author}</span>
                    <span>{created}</span>
                </div>
                <div class="comment-body">{msg}</div>
            </div>
            """, unsafe_allow_html=True)
            
        elif log_type == "audit":
            st.markdown(f"""
            <div class="audit-card">
                <span>🕒</span>
                <span><b>{author}</b> {msg} ({created})</span>
            </div>
            """, unsafe_allow_html=True)
            
    st.markdown('</div>', unsafe_allow_html=True)

# --- INCIDENT FORM HEADER ---
def render_form_header(title, number=None):
    num_tag = f'<span class="form-number">{number}</span>' if number else '<span class="form-number">[New Record]</span>'
    header_html = f"""
    <div class="servicenow-form-header">
        <div class="form-title">
            <span>📋 {title}</span>
            {num_tag}
        </div>
    </div>
    """
    st.markdown(header_html, unsafe_allow_html=True)
