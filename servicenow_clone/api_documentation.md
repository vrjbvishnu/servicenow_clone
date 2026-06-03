# ServiceNow Clone - REST API Documentation

This document provides detailed specifications for the ServiceNow clone backend REST API. The backend is built using Flask and communicates with a SQLite database.

## 🔗 Base URL
All API requests in this application are made to the following base URL:
```
http://127.0.0.1:5000/api
```

---

## 👥 Users & Groups

### 1. Retrieve All Users
*   **Method**: `GET`
*   **Endpoint**: `/users`
*   **Description**: Returns all users seeded in the database with their associated assignment group names.
*   **Response (200 OK)**:
    ```json
    [
      {
        "id": "admin",
        "name": "System Administrator",
        "email": "admin@example.com",
        "role": "admin",
        "group_id": "service_desk",
        "group_name": "Service Desk"
      },
      {
        "id": "john.doe",
        "name": "John Doe",
        "email": "john.doe@example.com",
        "role": "itil",
        "group_id": "database",
        "group_name": "Database Support"
      }
    ]
    ```

### 2. Retrieve All Groups
*   **Method**: `GET`
*   **Endpoint**: `/groups`
*   **Description**: Returns all operational support/assignment groups.
*   **Response (200 OK)**:
    ```json
    [
      {
        "id": "service_desk",
        "name": "Service Desk"
      },
      {
        "id": "database",
        "name": "Database Support"
      }
    ]
    ```

---

## ⚠️ Incident Management

### 1. Retrieve Incidents
*   **Method**: `GET`
*   **Endpoint**: `/incidents`
*   **Query Parameters** (Optional):
    *   `state`: Filter incidents by state (e.g. `New`, `In Progress`, `On Hold`, `Resolved`, `Closed`).
    *   `assigned_to`: Filter by assigned user ID.
    *   `assignment_group`: Filter by assignment group ID.
    *   `search`: String to search against `number`, `short_description`, or `description`.
*   **Response (200 OK)**:
    ```json
    [
      {
        "number": "INC0009001",
        "caller": "alice.wonder",
        "caller_name": "Alice Wonder",
        "category": "Database",
        "subcategory": "Oracle",
        "short_description": "Unable to connect to Oracle database server on DB-01",
        "description": "Getting ORA-12154 TNS:could not resolve the connect identifier specified...",
        "state": "In Progress",
        "impact": 2,
        "impact_label": "2 - Medium",
        "urgency": 1,
        "urgency_label": "1 - High",
        "priority": 2,
        "priority_label": "2 - High",
        "assignment_group": "database",
        "assignment_group_name": "Database Support",
        "assigned_to": "john.doe",
        "assigned_to_name": "John Doe",
        "close_code": null,
        "close_notes": null,
        "resolved_by": null,
        "resolved_at": null,
        "closed_by": null,
        "closed_at": null,
        "created_at": "2026-05-30 12:00:00",
        "updated_at": "2026-06-01 10:15:30"
      }
    ]
    ```

### 2. Retrieve a Specific Incident
*   **Method**: `GET`
*   **Endpoint**: `/incidents/<number>`
*   **URL Wildcard**: `<number>` (e.g., `INC0009001`)
*   **Response (200 OK)**: Returns the single incident object.
*   **Response (404 Not Found)**:
    ```json
    {
      "error": "Incident not found"
    }
    ```

### 3. Create Incident
*   **Method**: `POST`
*   **Endpoint**: `/incidents`
*   **Description**: Creates a new incident. Automatically calculates `priority` based on impact/urgency. Generates a new auto-incremented incident number.
*   **Request Payload**:
    ```json
    {
      "caller": "alice.wonder",
      "category": "Database",
      "subcategory": "Oracle",
      "short_description": "Oracle listener is crashed",
      "description": "The Oracle listener service crashed on server DB-02.",
      "impact": 2,
      "urgency": 1,
      "assignment_group": "database",
      "assigned_to": "john.doe",
      "work_notes": "First check: listener restarted successfully.",
      "comments": "Hi Alice, please test connection now.",
      "updated_by": "admin"
    }
    ```
*   **Response (201 Created)**:
    ```json
    {
      "success": true,
      "number": "INC0009004"
    }
    ```

### 4. Update Incident
*   **Method**: `PUT`
*   **Endpoint**: `/incidents/<number>`
*   **Description**: Updates fields on an existing incident. Tracks diffs and automatically logs audit history logs when tracked fields change.
*   **Audited Fields**: `caller`, `state`, `impact`, `urgency`, `priority`, `assignment_group`, `assigned_to`.
*   **Request Payload**:
    ```json
    {
      "caller": "alice.wonder",
      "category": "Database",
      "subcategory": "Oracle",
      "short_description": "Oracle listener is crashed",
      "description": "The Oracle listener service crashed on server DB-02.",
      "state": "Resolved",
      "impact": 2,
      "urgency": 1,
      "assignment_group": "database",
      "assigned_to": "john.doe",
      "close_code": "Solved (Permanently)",
      "close_notes": "Restarted Oracle TNS Listener service.",
      "work_notes": "Internal note: TNS service memory leak suspected.",
      "comments": "Hi Alice, the service has been restarted. Resolving ticket.",
      "updated_by": "john.doe"
    }
    ```
*   **Response (200 OK)**:
    ```json
    {
      "success": true
    }
    ```

### 5. Delete Incident
*   **Method**: `DELETE`
*   **Endpoint**: `/incidents/<number>`
*   **Description**: Deletes the incident and removes all associated activity logs from the database.
*   **Response (200 OK)**:
    ```json
    {
      "success": true
    }
    ```

---

## 🧩 Problem Management

### 1. Retrieve All Problems
*   **Method**: `GET`
*   **Endpoint**: `/problems`
*   **Response (200 OK)**: Returns list of problems.

### 2. Create Problem
*   **Method**: `POST`
*   **Endpoint**: `/problems`
*   **Request Payload**:
    ```json
    {
      "short_description": "DB Listener memory leaks",
      "description": "Listener leaks memory weekly on Oracle DB-01.",
      "state": "Under Investigation",
      "impact": 2,
      "urgency": 2,
      "assignment_group": "database",
      "assigned_to": "john.doe",
      "updated_by": "admin"
    }
    ```
*   **Response (201 Created)**:
    ```json
    {
      "success": true,
      "number": "PRB0000102"
    }
    ```

### 3. Update Problem
*   **Method**: `PUT`
*   **Endpoint**: `/problems/<number>`
*   **Request Payload**: similar to POST inputs (supports updating `state`, `impact`, `urgency`, etc.).
*   **Response (200 OK)**:
    ```json
    {
      "success": true
    }
    ```

### 4. Delete Problem
*   **Method**: `DELETE`
*   **Endpoint**: `/problems/<number>`
*   **Response (200 OK)**:
    ```json
    {
      "success": true
    }
    ```

---

## ⚙️ Change Management

### 1. Retrieve All Change Requests
*   **Method**: `GET`
*   **Endpoint**: `/changes`
*   **Response (200 OK)**: Returns list of changes.

### 2. Create Change Request
*   **Method**: `POST`
*   **Endpoint**: `/changes`
*   **Request Payload**:
    ```json
    {
      "short_description": "Upgrade Oracle TNS listener version",
      "description": "Upgrading Oracle TNS listener package from 19.3 to 19.12.",
      "state": "New",
      "type": "Normal",
      "assignment_group": "database",
      "assigned_to": "john.doe",
      "planned_start": "2026-06-15 22:00:00",
      "planned_end": "2026-06-16 02:00:00",
      "updated_by": "admin"
    }
    ```
*   **Response (201 Created)**:
    ```json
    {
      "success": true,
      "number": "CHG0000102"
    }
    ```

### 3. Update Change Request
*   **Method**: `PUT`
*   **Endpoint**: `/changes/<number>`
*   **Response (200 OK)**:
    ```json
    {
      "success": true
    }
    ```

### 4. Delete Change Request
*   **Method**: `DELETE`
*   **Endpoint**: `/changes/<number>`
*   **Response (200 OK)**:
    ```json
    {
      "success": true
    }
    ```

---

## 📜 Activity Logs (Audits & Notes Streams)

### 1. Retrieve Activity Logs for a Record
*   **Method**: `GET`
*   **Endpoint**: `/activity_logs/<number>`
*   **URL Wildcard**: `<number>` represents the Incident, Problem, or Change record number (e.g. `INC0009001`, `PRB0000101`, `CHG0000101`).
*   **Description**: Returns all chronological updates, internal work notes, and customer comments for a given record, ordered from newest to oldest.
*   **Response (200 OK)**:
    ```json
    [
      {
        "id": 4,
        "record_type": "incident",
        "record_number": "INC0009001",
        "author": "john.doe",
        "author_name": "John Doe",
        "type": "comments",
        "field": null,
        "old_value": null,
        "new_value": null,
        "message": "Hi Alice, could you try restarting your Cisco VPN client and trying the DB connection again?",
        "created_at": "2026-06-01 10:15:30"
      },
      {
        "id": 3,
        "record_type": "incident",
        "record_number": "INC0009001",
        "author": "john.doe",
        "author_name": "John Doe",
        "type": "work_notes",
        "field": null,
        "old_value": null,
        "new_value": null,
        "message": "I checked the DB listener and confirmed it is running. Checking network routes next.",
        "created_at": "2026-05-31 09:30:15"
      },
      {
        "id": 2,
        "record_type": "incident",
        "record_number": "INC0009001",
        "author": "admin",
        "author_name": "System Administrator",
        "type": "audit",
        "field": "state",
        "old_value": "New",
        "new_value": "In Progress",
        "message": "State updated from New to In Progress",
        "created_at": "2026-05-30 14:22:00"
      }
    ]
    ```
