from backend.app.state import MedicalState


def physician_review(state: MedicalState) -> MedicalState:
    """Human-in-the-loop gate. The graph stops here until a physician approves."""
    if state.get("physician_treatment") and state.get("review_status") == "approved":
        return {
            "review_status": "approved",
            "status": "awaiting_physician_review",
            "error": "",
        }

    return {
        "review_status": "pending",
        "status": "awaiting_physician_review",
        "error": "Revue medecin requise avant generation du rapport final.",
    }
