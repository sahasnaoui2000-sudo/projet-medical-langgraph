from __future__ import annotations

def get_interim_care(urgency_level: str, symptom: str = "") -> str:
    """Provide cautious, non-diagnostic interim care advice depending on urgency."""
    symptom_text = symptom.strip() or "les symptômes décrits"
    
    if urgency_level == "urgent":
        return (
            "Orientation d'attente (URGENT) :\n"
            "- Contactez immédiatement le 15, le 112 ou rendez-vous aux urgences les plus proches.\n"
            "- Ne prenez aucun médicament (notamment anti-inflammatoire ou sédatif) sans avis médical.\n"
            f"- Restez au repos complet et faites-vous accompagner. Ne conduisez pas en cas de malaise ou d'essoufflement."
        )
    elif urgency_level == "priority":
        return (
            "Orientation d'attente (PRIORITAIRE) :\n"
            "- Prenez contact avec votre médecin traitant ou un service de téléconsultation dans la journée.\n"
            f"- Surveillez l'évolution de la température et l'apparition de nouveaux signes pour {symptom_text}.\n"
            "- Hydratez-vous régulièrement, reposez-vous et évitez l'automédication prolongée."
        )
    else:
        return (
            "Orientation d'attente (ROUTINE) :\n"
            "- Prenez rendez-vous de consultation de routine si les symptômes persistent au-delà de 48-72h.\n"
            f"- Reposez-vous, hydratez-vous correctement et notez l'évolution de {symptom_text}.\n"
            "- En cas de doute ou d'aggravation, demandez conseil à un pharmacien ou à votre médecin."
        )
