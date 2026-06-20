from __future__ import annotations

def get_symptom_guidance(symptom: str) -> str:
    """Return general educational guidance for standard symptoms."""
    symptom_text = symptom.strip().lower()
    
    if not symptom_text:
        return "Veuillez préciser le symptôme pour obtenir des informations générales d'éducation à la santé."
        
    guidance = f"Informations d'éducation médicale (symptôme : {symptom_text}) :\n"
    
    if "toux" in symptom_text or "rhume" in symptom_text or "gorge" in symptom_text:
        guidance += (
            "- Hydratation fréquente (boissons tièdes, eau).\n"
            "- Aération régulière de la chambre (10 minutes par jour) et maintien d'une température autour de 19°C.\n"
            "- Lavage de nez régulier au sérum physiologique.\n"
            "- Consulter en urgence en cas de difficulté à respirer ou de sifflement."
        )
    elif "fièvre" in symptom_text or "fievre" in symptom_text or "température" in symptom_text:
        guidance += (
            "- Ne pas trop se couvrir pour permettre à la chaleur de s'évacuer.\n"
            "- Boire régulièrement de l'eau pour éviter la déshydratation.\n"
            "- Mesurer régulièrement la température et noter son évolution.\n"
            "- Consulter un médecin si la fièvre persiste plus de 3 jours ou dépasse 39.5°C."
        )
    elif "ventre" in symptom_text or "estomac" in symptom_text or "nausée" in symptom_text or "diarrhée" in symptom_text:
        guidance += (
            "- Privilégier une alimentation légère, fractionnée et digeste (riz, carottes cuites, compote).\n"
            "- Veiller à une réhydratation importante par de petites gorgées régulières.\n"
            "- Se laver les mains régulièrement pour limiter les transmissions.\n"
            "- Surveiller l'apparition de douleurs abdominales aiguës ou de sang."
        )
    else:
        guidance += (
            "- Repos dans un endroit calme et bien aéré.\n"
            "- Hydratation adéquate.\n"
            "- Surveillance rigoureuse de toute évolution ou apparition de signes d'alerte.\n"
            "- Consulter un professionnel de santé en cas de doute persistant."
        )
        
    return guidance
