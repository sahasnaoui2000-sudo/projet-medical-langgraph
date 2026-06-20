from __future__ import annotations

import logging
from backend.app.llm.provider import run_report_chain
from backend.app.state import MedicalState

logger = logging.getLogger(__name__)


def report_agent(state: MedicalState) -> MedicalState:
    """Invoke the LLM-powered Report Agent to generate the final structured medical report."""
    logger.info("Exécution du ReportAgent LLM...")
    try:
        # Generate the structured report via the LLM chain
        llm_output = run_report_chain(state)
        
        return {
            "final_report": llm_output.final_report,
            "status": "completed",
            "error": "",
        }
    except Exception as ex:
        logger.error(f"Erreur dans le nœud report_agent: {ex}")
        return {
            "error": f"Erreur lors de la rédaction du rapport final par le LLM : {str(ex)}",
            "status": "error"
        }
