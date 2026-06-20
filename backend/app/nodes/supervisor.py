from __future__ import annotations

import logging
from backend.app.state import MedicalState

logger = logging.getLogger(__name__)


def supervisor(state: MedicalState) -> MedicalState:
    """Route the workflow according to the shared medical state."""
    logger.info("Exécution du Supervisor...")
    
    if not state.get("diagnostic_summary"):
        logger.info("Supervisor -> Aiguillage vers 'diagnostic_agent'")
        return {"next": "diagnostic_agent"}

    if state.get("review_status") != "approved":
        logger.info("Supervisor -> Aiguillage vers 'physician_review' (Attente validation médecin)")
        return {"next": "physician_review"}

    if not state.get("final_report"):
        logger.info("Supervisor -> Aiguillage vers 'report_agent'")
        return {"next": "report_agent"}

    logger.info("Supervisor -> Workflow Terminé ('FINISH')")
    return {"next": "FINISH"}
