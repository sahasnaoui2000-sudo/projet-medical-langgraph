from __future__ import annotations

from langgraph.graph import END, StateGraph

from backend.app.nodes.diagnostic_agent import diagnostic_agent
from backend.app.nodes.physician_review import physician_review
from backend.app.nodes.report_agent import report_agent
from backend.app.nodes.supervisor import supervisor
from backend.app.state import MedicalState


def route_from_supervisor(state: MedicalState) -> str:
    return state["next"]


def route_after_physician_review(state: MedicalState) -> str:
    if state.get("review_status") == "approved" and state.get("physician_treatment"):
        return "supervisor"
    return "END"


builder = StateGraph(MedicalState)

builder.add_node("supervisor", supervisor)
builder.add_node("diagnostic_agent", diagnostic_agent)
builder.add_node("physician_review", physician_review)
builder.add_node("report_agent", report_agent)

builder.set_entry_point("supervisor")

builder.add_conditional_edges(
    "supervisor",
    route_from_supervisor,
    {
        "diagnostic_agent": "diagnostic_agent",
        "physician_review": "physician_review",
        "report_agent": "report_agent",
        "FINISH": END,
    },
)

builder.add_edge("diagnostic_agent", "supervisor")
builder.add_conditional_edges(
    "physician_review",
    route_after_physician_review,
    {"supervisor": "supervisor", "END": END},
)
builder.add_edge("report_agent", "supervisor")

graph = builder.compile()


if __name__ == "__main__":
    demo_state = {
        "consultation_id": "demo",
        "patient_name": "Patient Demo",
        "patient_age": "25",
        "patient_context": "Projet academique",
        "patient_answers": [
            "25 ans",
            "Toux et fatigue",
            "3 jours",
            "Fievre moderee sans essoufflement",
            "Aucun antecedent connu",
        ],
        "question_count": 5,
        "review_status": "approved",
        "physician_name": "Dr Demo",
        "physician_treatment": "Surveillance, hydratation, consultation si aggravation.",
        "physician_notes": "Validation academique.",
    }
    print(graph.invoke(demo_state)["final_report"])
