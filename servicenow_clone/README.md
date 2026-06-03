# ServiceNow Next Experience (Polaris) Clone

A high-fidelity clone of **ServiceNow’s Next Experience (Polaris)** IT Service Management (ITSM) web portal, leveraging a **Python Flask** REST API backend, **SQLite** database, and a customized **Streamlit** reactive frontend.

---

## 🚀 App Highlights & Key Features

This application implements key ServiceNow core functionalities with premium enterprise-grade styling:

1.  **ServiceNow Polaris CSS Theme**: Fully replicates the modern Next Experience aesthetic—deep navy gradient header, teal active indicators, harmonized state and priority color-coded badges, and light gray styled borders.
2.  **Filter Navigator**: Located at the top of the left sidebar. Type searching terms (e.g. "inc" or "new") to dynamically hide and filter irrelevant navigation modules in real-time, exactly like the ServiceNow sidebar.
3.  **Role Switcher Context**: Switch between simulated system personas (e.g., *System Administrator*, *ITIL Database Specialist*, *Network Ops*, or *End User*) to view how individual context updates metrics, assignments, and access.
4.  **Automatic Priority Calculation**: Local client-side script that instantly calculates record priority based on the standard ServiceNow 3x3 matrix mapping `Impact` and `Urgency` prior to submitting.
5.  **Audit Trail Activity Stream**: Maintains a detailed history of updates. 
    *   **Audit logs** (e.g., changes to assignment groups, priority, or state) are tracked automatically.
    *   **Activity notes** are beautifully formatted with specific colors (Private ITIL *Work Notes* are yellow; customer-visible *Comments* are light blue).
6.  **Full CRUD Operations**: Implement creating, reading, updating, resolving, closing, and deleting tickets for **Incident**, **Problem**, and **Change Management** tables with SQLite data persistence.
7.  **Dynamic Interactive Dashboards**: Summary statistic cards and Plotly metric graphs dynamically tracking incident states, prioritization breakdowns, and Assignment Group workloads.

---

## 📂 Project Structure

```
servicenow_clone/
├── backend/
│   ├── app.py             # Flask Web Service & REST API routing
│   ├── database.py        # SQLite Database schema definition & Seeding
│   └── models.py          # Priority Matrix, labels, and serialization helpers
├── frontend/
│   ├── app.py             # Streamlit Main execution controller & API Client
│   ├── styles.py          # Custom Polaris CSS Stylesheet injection
│   └── components.py      # Reusable visual widgets (Header, Sidebar, Forms, Notes)
├── requirements.txt       # Software dependencies
├── run.py                 # Convenience server launch orchestrator
└── README.md              # Documentation manual
```

---

## 🛠️ Step-by-Step Launch Instructions

Follow these simple instructions to launch the servers in parallel:

### 1. Open Terminal and Install Dependencies
If not already installed, make sure to install the python packages:
```bash
pip install -r requirements.txt
```

### 2. Start Support Servers
Run the convenience orchestrator script. It launches the SQLite database setup, the Flask REST API (on Port 5000), and the Streamlit Frontend (on Port 8501) simultaneously:
```bash
python run.py
```

### 3. Open the App in Your Browser
*   **ServiceNow Portal Interface**: [http://localhost:8501](http://localhost:8501)
*   **Flask REST API Backend (Swagger equivalent)**: [http://localhost:5000/api/incidents](http://localhost:5000/api/incidents)

To stop both servers, simply press `Ctrl + C` in your running terminal.

---

## 📊 Database Specifications

*   **Users Table**: Seeded with default support agents and end-users (System Administrator, John Doe, Jane Smith, Bob Jones, Alice Wonder, and End User Caller).
*   **Groups Table**: Preloaded with escalation paths: *Service Desk*, *Database Support*, *Network Operations*, *Software Engineering*, and *Hardware Support*.
*   **Incidents, Problems & Changes**: Pre-populated with realistic server outages, memory upgrade change requests, and client network dropped connections.
*   **Audit Activity Logging**: Automatically tracks the author, action, field changes (old vs new values), timestamp, and note inputs for transparency.
