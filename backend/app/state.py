from typing import Annotated, Literal
from typing_extensions import TypedDict

from langgraph.graph.message import add_messages


Route = Literal["diagnostic_agent", "physician_review", "report_agent", "FINISH"]
ReviewStatus = Literal["not_required", "pending", "approved"]


class MedicalState(TypedDict, total=False):
    """Shared state passed between every LangGraph node."""

    messages: Annotated[list, add_messages]
    next: Route

    consultation_id: str
    created_at: str

    patient_name: str
    patient_age: str
    patient_context: str

    questions: list[str]
    patient_answers: list[str]
    question_count: int
    current_question: str

    diagnostic_summary: str
    urgency_level: str
    general_advice: str
    interim_care: str

    review_status: ReviewStatus
    physician_name: str
    physician_treatment: str
    physician_notes: str

    final_report: str
    status: Literal[
        "created",
        "questions_ready",
        "awaiting_physician_review",
        "completed",
        "error",
    ]
    error: str
