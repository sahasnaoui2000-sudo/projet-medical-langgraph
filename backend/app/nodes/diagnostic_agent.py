from __future__ import annotations

import logging
from backend.app.llm.provider import run_diagnostic_chain
from backend.app.state import MedicalState
from backend.app.tools.patient_tools import QUESTIONS, get_patient_questions

logger = logging.getLogger(__name__)


def diagnostic_agent(state: MedicalState) -> MedicalState:
    """Invoke the LLM-powered Diagnostic Agent to analyze the 5 patient answers."""
    answers = state.get("patient_answers", [])
    if len(answers) != 5:
        return {
            "questions": get_patient_questions(),
            "question_count": len(answers),
            "current_question": QUESTIONS[len(answers)] if len(answers) < 5 else "",
            "status": "questions_ready",
            "error": "Exactement 5 réponses patient sont requises.",
        }

    logger.info("Exécution du DiagnosticAgent LLM...")
    try:
        # Run the LLM diagnostic chain
        llm_output = run_diagnostic_chain(state)
        
        # Merge with state
        return {
            "questions": get_patient_questions(),
            "question_count": 5,
            "diagnostic_summary": llm_output.clinical_synthesis,
            "urgency_level": llm_output.urgency_level,
            "general_advice": llm_output.general_advice,
            "interim_care": llm_output.interim_care,
            "review_status": state.get("review_status", "pending"),
            "status": "awaiting_physician_review",
            "error": "",
        }
    except Exception as ex:
        logger.error(f"Erreur dans le nœud diagnostic_agent: {ex}")
        return {
            "error": f"Erreur lors de l'analyse clinique par le LLM : {str(ex)}",
            "status": "error"
        }
