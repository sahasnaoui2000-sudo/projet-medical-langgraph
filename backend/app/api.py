from __future__ import annotations

import logging
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from backend.app.graph import graph
from backend.app.services.pdf import build_report_pdf
from backend.app.services.store import store, DB_PATH
from backend.app.tools.patient_tools import get_patient_questions

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("medical-api")


class StartConsultationRequest(BaseModel):
    patient_name: str = Field(..., min_length=1, examples=["Sara Patient"])
    patient_age: str = Field(..., min_length=1, examples=["25"])
    patient_context: str = Field(default="", examples=["Consultation académique de démonstration"])


class AnswersRequest(BaseModel):
    answers: list[str] = Field(..., min_length=5, max_length=5)

    @field_validator("answers")
    @classmethod
    def validate_answers(cls, value: list[str]) -> list[str]:
        if len(value) != 5:
            raise ValueError("Exactement 5 réponses patient sont requises.")
        if any(not item.strip() for item in value):
            raise ValueError("Chaque réponse patient doit être renseignée.")
        return value


class PhysicianReviewRequest(BaseModel):
    physician_name: str = Field(..., min_length=1, examples=["Dr Encadrant"])
    physician_treatment: str = Field(..., min_length=1, examples=["Repos, hydratation et surveillance."])
    physician_notes: str = Field(default="", examples=["Avis validé pour démonstration académique."])


app = FastAPI(
    title="Medical Multi-Agent Academic API",
    description=(
        "API FastAPI pour un workflow LangGraph multi-agents académique. "
        "Le système ne fournit jamais de diagnostic médical définitif."
    ),
    version="1.0.0",
)

# Robust CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:8000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "Medical Multi-Agent API running", "docs": "/docs"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "database": "connected" if store else "error"}


@app.get("/questions")
def questions() -> dict[str, list[str]]:
    try:
        return {"questions": get_patient_questions()}
    except Exception as e:
        logger.error(f"Error fetching questions: {e}")
        raise HTTPException(status_code=500, detail="Impossible de récupérer les questions.")


@app.post("/consultation/start")
def start_consultation(payload: StartConsultationRequest) -> dict:
    logger.info(f"Starting consultation for: {payload.patient_name}")
    try:
        state = store.create(
            patient_name=payload.patient_name,
            patient_age=payload.patient_age,
            patient_context=payload.patient_context,
        )
        state["questions"] = get_patient_questions()
        state["status"] = "questions_ready"
        store.save(state)
        return state
    except Exception as e:
        logger.error(f"Error starting consultation: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors du démarrage : {str(e)}")


@app.post("/consultation/{consultation_id}/answers")
def submit_answers(consultation_id: str, payload: AnswersRequest) -> dict:
    logger.info(f"Submitting answers for consultation: {consultation_id}")
    state = _get_state(consultation_id)
    
    state["patient_answers"] = payload.answers
    state["question_count"] = 5
    state["review_status"] = "pending"
    
    try:
        # Invoke LangGraph workflow
        result = graph.invoke(state)
        
        # Check if the graph execution returned errors inside state
        if result.get("status") == "error":
            logger.error(f"Graph execution returned error status: {result.get('error')}")
            raise HTTPException(status_code=500, detail=result.get("error"))
            
        # Dynamically pre-generate physician review suggestions
        try:
            from backend.app.llm.provider import run_physician_suggest_chain
            suggestions = run_physician_suggest_chain(result)
            result["suggested_treatment"] = suggestions.suggested_treatment
            result["recommended_action"] = suggestions.recommended_action
            result["clinical_notes"] = suggestions.clinical_notes
            result["suggested_urgency_level"] = suggestions.urgency_level
            result["follow_up"] = suggestions.follow_up
        except Exception as suggest_err:
            logger.warning(f"Failed to auto-generate physician suggestions: {suggest_err}")

        saved = store.save(result)
        return saved
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error invoking graph for answers: {e}")
        state["status"] = "error"
        state["error"] = str(e)
        store.save(state)
        raise HTTPException(status_code=500, detail=f"Erreur d'analyse clinique : {str(e)}")


@app.post("/consultation/{consultation_id}/suggest-review")
def suggest_physician_review(consultation_id: str) -> dict:
    logger.info(f"Generating dynamic physician suggestions for: {consultation_id}")
    state = _get_state(consultation_id)
    if not state.get("diagnostic_summary"):
        raise HTTPException(status_code=409, detail="La synthèse clinique doit être générée au préalable.")
    try:
        from backend.app.llm.provider import run_physician_suggest_chain
        suggestions = run_physician_suggest_chain(state)
        
        # Merge directly to state so they are saved
        state["suggested_treatment"] = suggestions.suggested_treatment
        state["recommended_action"] = suggestions.recommended_action
        state["clinical_notes"] = suggestions.clinical_notes
        state["suggested_urgency_level"] = suggestions.urgency_level
        state["follow_up"] = suggestions.follow_up
        store.save(state)
        
        return {
            "suggested_treatment": suggestions.suggested_treatment,
            "recommended_action": suggestions.recommended_action,
            "clinical_notes": suggestions.clinical_notes,
            "urgency_level": suggestions.urgency_level,
            "follow_up": suggestions.follow_up
        }
    except Exception as e:
        logger.error(f"Error generating suggestions: {e}")
        raise HTTPException(status_code=500, detail=f"Erreur lors de la génération IA : {str(e)}")


@app.post("/consultation/{consultation_id}/review")
def submit_physician_review(consultation_id: str, payload: PhysicianReviewRequest) -> dict:
    logger.info(f"Submitting physician review for consultation: {consultation_id}")
    state = _get_state(consultation_id)
    
    if not state.get("diagnostic_summary"):
        raise HTTPException(status_code=409, detail="La synthèse clinique doit être générée avant la revue.")

    state["physician_name"] = payload.physician_name
    state["physician_treatment"] = payload.physician_treatment
    state["physician_notes"] = payload.physician_notes
    state["review_status"] = "approved"
    
    try:
        # Resume LangGraph workflow
        result = graph.invoke(state)
        
        if result.get("status") == "error":
            logger.error(f"Graph execution returned error status on review: {result.get('error')}")
            raise HTTPException(status_code=500, detail=result.get("error"))
            
        saved = store.save(result)
        return saved
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error invoking graph for review: {e}")
        state["status"] = "error"
        state["error"] = str(e)
        store.save(state)
        raise HTTPException(status_code=500, detail=f"Erreur de génération du rapport : {str(e)}")


@app.get("/consultations")
def consultation_history() -> dict[str, list[dict]]:
    try:
        items = store.list()
        return {
            "items": [
                {
                    "consultation_id": item.get("consultation_id"),
                    "created_at": item.get("created_at"),
                    "patient_name": item.get("patient_name"),
                    "status": item.get("status"),
                    "urgency_level": item.get("urgency_level"),
                }
                for item in items
            ]
        }
    except Exception as e:
        logger.error(f"Error listing history: {e}")
        return {"items": []}


@app.get("/consultation/{consultation_id}")
def consultation_detail(consultation_id: str) -> dict:
    return _get_state(consultation_id)


@app.delete("/consultation/{consultation_id}")
def delete_consultation(consultation_id: str) -> dict[str, str]:
    logger.info(f"Deleting consultation: {consultation_id}")
    import sqlite3
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM consultations WHERE consultation_id = ?", (consultation_id,))
        conn.commit()
        
        if cursor.rowcount == 0:
            conn.close()
            raise HTTPException(status_code=404, detail="Consultation introuvable.")
            
        conn.close()
        return {"status": "deleted", "message": "Consultation supprimée avec succès."}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting consultation: {e}")
        raise HTTPException(status_code=500, detail="Erreur lors de la suppression.")


@app.get("/consultation/{consultation_id}/report.pdf")
def export_report_pdf(consultation_id: str) -> Response:
    state = _get_state(consultation_id)
    report = state.get("final_report")
    if not report:
        raise HTTPException(status_code=409, detail="Rapport final non disponible.")

    try:
        pdf = build_report_pdf(report)
        headers = {
            "Content-Disposition": f'attachment; filename="rapport-{consultation_id}.pdf"',
            "Access-Control-Expose-Headers": "Content-Disposition"
        }
        return Response(content=pdf, media_type="application/pdf", headers=headers)
    except Exception as e:
        logger.error(f"Error generating PDF file: {e}")
        raise HTTPException(status_code=500, detail="Impossible de générer le fichier PDF.")


def _get_state(consultation_id: str) -> dict:
    state = store.get(consultation_id)
    if not state:
        raise HTTPException(status_code=404, detail="Consultation introuvable.")
    return state
