from __future__ import annotations

def evaluate_urgency(red_flags: str, symptom: str = "") -> str:
    """Classify the urgency level based on symptoms and red flags.
    
    Returns 'urgent', 'priority', or 'routine'.
    """
    text = f"{red_flags} {symptom}".lower()
    
    urgent_terms = [
        "essoufflement", "douleur thoracique", "malaise", "confusion",
        "perte de connaissance", "saignement", "paralysie", "intense",
        "respirer", "poitrine", "inconscient"
    ]
    priority_terms = [
        "fievre", "fièvre", "douleur", "grossesse", "diabete", "diabète",
        "vomissement", "symptômes persistants", "fatigue intense"
    ]
    
    if any(term in text for term in urgent_terms):
        return "urgent"
    if any(term in text for term in priority_terms):
        return "priority"
    return "routine"
