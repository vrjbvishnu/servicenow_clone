# Priority Matrix Mappings
# Impact and Urgency are both integers: 1 (High), 2 (Medium), 3 (Low)
# Priority is an integer: 1 (Critical), 2 (High), 3 (Moderate), 4 (Low), 5 (Planning)
PRIORITY_MATRIX = {
    (1, 1): 1, # High Impact, High Urgency -> Critical
    (1, 2): 2, # High Impact, Medium Urgency -> High
    (1, 3): 3, # High Impact, Low Urgency -> Moderate
    (2, 1): 2, # Medium Impact, High Urgency -> High
    (2, 2): 3, # Medium Impact, Medium Urgency -> Moderate
    (2, 3): 4, # Medium Impact, Low Urgency -> Low
    (3, 1): 3, # Low Impact, High Urgency -> Moderate
    (3, 2): 4, # Low Impact, Medium Urgency -> Low
    (3, 3): 5, # Low Impact, Low Urgency -> Planning
}

PRIORITY_LABELS = {
    1: "1 - Critical",
    2: "2 - High",
    3: "3 - Moderate",
    4: "4 - Low",
    5: "5 - Planning"
}

IMPACT_LABELS = {
    1: "1 - High",
    2: "2 - Medium",
    3: "3 - Low"
}

URGENCY_LABELS = {
    1: "1 - High",
    2: "2 - Medium",
    3: "3 - Low"
}

def calculate_priority(impact: int, urgency: int) -> int:
    """Calculates standard ServiceNow priority from impact and urgency."""
    return PRIORITY_MATRIX.get((impact, urgency), 3) # default to Moderate

def get_priority_label(priority: int) -> str:
    return PRIORITY_LABELS.get(priority, "3 - Moderate")

def get_impact_label(impact: int) -> str:
    return IMPACT_LABELS.get(impact, "2 - Medium")

def get_urgency_label(urgency: int) -> str:
    return URGENCY_LABELS.get(urgency, "2 - Medium")

def row_to_dict(row):
    """Converts a sqlite3.Row object to a standard Python dictionary."""
    if row is None:
        return None
    return dict(row)

def incident_to_json(row):
    """Formats an incident row into a rich JSON response."""
    d = row_to_dict(row)
    if d:
        d["priority_label"] = get_priority_label(d["priority"])
        d["impact_label"] = get_impact_label(d["impact"])
        d["urgency_label"] = get_urgency_label(d["urgency"])
    return d

def problem_to_json(row):
    """Formats a problem row into a JSON response."""
    d = row_to_dict(row)
    if d:
        d["priority_label"] = get_priority_label(d["priority"])
        d["impact_label"] = get_impact_label(d["impact"])
        d["urgency_label"] = get_urgency_label(d["urgency"])
    return d
