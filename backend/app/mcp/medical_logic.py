from __future__ import annotations


def general_medical_advice(symptom: str) -> str:
    symptom_text = symptom.strip() or "les symptomes rapportes"
    return (
        f"Conseil medical general pour {symptom_text} : surveiller l'evolution, "
        "noter les signes nouveaux, eviter l'automedication non encadree et demander "
        "un avis professionnel en cas de doute."
    )


def urgency_level(red_flags: str, symptom: str = "") -> str:
    text = f"{red_flags} {symptom}".lower()
    urgent_terms = [
        "essoufflement",
        "douleur thoracique",
        "malaise",
        "confusion",
        "perte de connaissance",
        "saignement",
        "paralysie",
        "intense",
    ]
    priority_terms = ["fievre", "fièvre", "douleur", "grossesse", "diabete", "diabète"]
    if any(term in text for term in urgent_terms):
        return "urgent"
    if any(term in text for term in priority_terms):
        return "priority"
    return "routine"


def interim_recommendations(urgency_level_value: str, symptom: str) -> str:
    symptom_text = symptom.strip() or "les symptomes rapportes"
    if urgency_level_value == "urgent":
        return (
            "Niveau urgent : contacter immediatement un service medical, appeler les "
            "urgences locales si detresse, douleur thoracique, malaise ou aggravation rapide."
        )
    if urgency_level_value == "priority":
        return (
            "Niveau prioritaire : organiser une consultation medicale rapidement, "
            f"surveiller {symptom_text}, se reposer et maintenir une hydratation adaptee."
        )
    return (
        "Niveau routine : surveiller l'evolution, prendre rendez-vous si persistance ou "
        f"aggravation de {symptom_text}, et appliquer des mesures simples de confort."
    )
