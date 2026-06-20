from __future__ import annotations

from langchain_core.tools import tool


QUESTIONS: list[str] = [
    "Quel est votre age ?",
    "Quel symptome principal vous amene a consulter aujourd'hui ?",
    "Depuis combien de temps ce symptome est-il present ?",
    "Avez-vous de la fievre, une douleur intense, un essoufflement ou un malaise important ?",
    "Avez-vous des antecedents medicaux, traitements en cours, allergies ou grossesse a signaler ?",
]


@tool
def ask_patient(question_count: int) -> str:
    """Return exactly one patient question by zero-based index."""
    if question_count < 0 or question_count >= len(QUESTIONS):
        raise ValueError("Le systeme pose exactement 5 questions patient.")
    return QUESTIONS[question_count]


@tool
def recommend_interim_care(urgency_level: str, main_symptom: str = "") -> str:
    """Return cautious interim care advice without definitive diagnosis."""
    symptom = main_symptom.strip() or "les symptomes decrits"
    if urgency_level == "urgent":
        return (
            "Recommandation intermediaire prudente : signes potentiellement urgents. "
            "Contacter rapidement un service medical ou les urgences, surtout en cas "
            f"d'aggravation de {symptom}. Ne pas conduire si malaise ou essoufflement."
        )
    if urgency_level == "priority":
        return (
            "Recommandation intermediaire prudente : demander un avis medical dans un "
            "delai court. Surveiller l'evolution, se reposer, s'hydrater et eviter "
            "l'automedication risquee."
        )
    return (
        "Recommandation intermediaire prudente : repos, hydratation, surveillance des "
        "symptomes et prise de rendez-vous medical si persistance, aggravation ou doute."
    )


def get_patient_questions() -> list[str]:
    """Public helper used by FastAPI and the graph."""
    return [ask_patient.invoke({"question_count": index}) for index in range(len(QUESTIONS))]
