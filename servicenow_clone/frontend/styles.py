def get_custom_css():
    return """
    <style>
    /* Import modern Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Global Background Adjustments */
    .stApp {
        background-color: #f8fafc;
    }
    
    /* ServiceNow Polaris Top Navigation Bar */
    .polaris-header {
        background: linear-gradient(135deg, #0b1a30 0%, #1e293b 100%);
        padding: 12px 24px;
        color: #ffffff;
        border-radius: 8px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    
    .polaris-brand {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .polaris-logo {
        background-color: #30b0a8;
        color: #0b1a30;
        width: 32px;
        height: 32px;
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 16px;
    }
    
    .polaris-title {
        font-size: 18px;
        font-weight: 600;
        letter-spacing: -0.5px;
    }
    
    .polaris-search {
        flex-grow: 1;
        max-width: 450px;
        margin: 0 40px;
    }
    
    .polaris-user {
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    .user-avatar {
        background-color: #475569;
        color: #f8fafc;
        width: 32px;
        height: 32px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 600;
        font-size: 13px;
        border: 2px solid #30b0a8;
    }
    
    /* Sidebar styling overrides */
    section[data-testid="stSidebar"] {
        background-color: #1e293b !important;
        border-right: 1px solid #334155;
    }
    
    section[data-testid="stSidebar"] .stMarkdown h2, 
    section[data-testid="stSidebar"] .stMarkdown h3, 
    section[data-testid="stSidebar"] p {
        color: #f1f5f9 !important;
    }
    
    /* Sidebar Navigation Links */
    .nav-item {
        padding: 8px 12px;
        margin: 4px 0;
        border-radius: 6px;
        cursor: pointer;
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 14px;
        color: #cbd5e1;
        transition: all 0.2s ease;
    }
    
    .nav-item:hover {
        background-color: #334155;
        color: #ffffff;
    }
    
    .nav-item.active {
        background-color: #30b0a8;
        color: #0b1a30;
        font-weight: 600;
    }
    
    /* ServiceNow Action Bar (Form view top) */
    .servicenow-form-header {
        background-color: #ffffff;
        padding: 12px 20px;
        border-radius: 8px 8px 0 0;
        border: 1px solid #e2e8f0;
        border-bottom: 2px solid #cbd5e1;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0px;
    }
    
    .form-title {
        font-size: 16px;
        font-weight: 600;
        color: #1e293b;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    .form-number {
        font-family: monospace;
        background-color: #f1f5f9;
        padding: 2px 8px;
        border-radius: 4px;
        color: #3b82f6;
    }
    
    /* Activity Stream Styling */
    .activity-container {
        max-height: 400px;
        overflow-y: auto;
        padding: 10px 0;
    }
    
    .work-note-card {
        background-color: #fffbeb;
        border-left: 4px solid #f59e0b;
        padding: 12px;
        border-radius: 0 8px 8px 0;
        margin-bottom: 12px;
        box-shadow: 0 1px 2px 0 rgb(0 0 0 / 0.05);
    }
    
    .work-note-header {
        font-size: 12px;
        font-weight: 600;
        color: #b45309;
        margin-bottom: 4px;
        display: flex;
        justify-content: space-between;
    }
    
    .work-note-body {
        font-size: 13.5px;
        color: #451a03;
        white-space: pre-wrap;
    }
    
    .comment-card {
        background-color: #eff6ff;
        border-left: 4px solid #3b82f6;
        padding: 12px;
        border-radius: 0 8px 8px 0;
        margin-bottom: 12px;
        box-shadow: 0 1px 2px 0 rgb(0 0 0 / 0.05);
    }
    
    .comment-header {
        font-size: 12px;
        font-weight: 600;
        color: #1d4ed8;
        margin-bottom: 4px;
        display: flex;
        justify-content: space-between;
    }
    
    .comment-body {
        font-size: 13.5px;
        color: #1e3a8a;
        white-space: pre-wrap;
    }
    
    .audit-card {
        padding: 6px 12px;
        font-size: 12px;
        color: #64748b;
        border-left: 4px solid #cbd5e1;
        margin-bottom: 8px;
        background-color: #f8fafc;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    
    /* Metrics Summary Cards */
    .metric-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 16px;
        box-shadow: 0 1px 3px 0 rgb(0 0 0 / 0.1);
        text-align: center;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
    }
    
    .metric-value {
        font-size: 28px;
        font-weight: 700;
        color: #0b1a30;
    }
    
    .metric-label {
        font-size: 13px;
        font-weight: 500;
        color: #64748b;
        margin-top: 4px;
    }
    
    /* ServiceNow Grid List Design */
    .servicenow-table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 10px;
        font-size: 13.5px;
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        overflow: hidden;
    }
    
    .servicenow-table th {
        background-color: #f1f5f9;
        color: #334155;
        font-weight: 600;
        text-align: left;
        padding: 10px 14px;
        border-bottom: 1.5px solid #cbd5e1;
    }
    
    .servicenow-table td {
        padding: 10px 14px;
        border-bottom: 1px solid #e2e8f0;
        color: #475569;
    }
    
    .servicenow-table tr:hover {
        background-color: #f8fafc;
    }
    
    .badge {
        padding: 3px 8px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 600;
        text-transform: uppercase;
    }
    
    .badge-critical { background-color: #fee2e2; color: #991b1b; }
    .badge-high { background-color: #ffedd5; color: #c2410c; }
    .badge-moderate { background-color: #fef9c3; color: #854d0e; }
    .badge-low { background-color: #dcfce7; color: #166534; }
    .badge-planning { background-color: #e2e8f0; color: #475569; }
    
    .badge-new { background-color: #dbeafe; color: #1e40af; }
    .badge-inprogress { background-color: #eff6ff; color: #2563eb; }
    .badge-onhold { background-color: #fef3c7; color: #d97706; }
    .badge-resolved { background-color: #dcfce7; color: #15803d; }
    .badge-closed { background-color: #f1f5f9; color: #64748b; }
    </style>
    """
