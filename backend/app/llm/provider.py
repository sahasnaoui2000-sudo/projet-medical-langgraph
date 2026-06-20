from __future__ import annotations

import json
import logging
from typing import Any

from backend.app.llm.config import LLMConfig
from backend.app.llm.models import DiagnosticOutput, ReportOutput, PhysicianSuggestionOutput

logger = logging.getLogger(__name__)


# Mock generator class to run the entire app offline and without LLM keys
class MockLLMProvider:
    """Generates structured outputs using rules and templates.
    
    Used when no API keys are available or as a fallback.
    """
    
    def generate_diagnostic(
        self, 
        patient_name: str, 
        patient_age: str, 
        patient_context: str, 
        answers: list[str]
    ) -> DiagnosticOutput:
        main_symptom = answers[1] if len(answers) > 1 else "Symptômes indéterminés"
        duration = answers[2] if len(answers) > 2 else "Non renseigné"
        red_flags = answers[3] if len(answers) > 3 else "Aucun"
        history = answers[4] if len(answers) > 4 else "Aucun"
        
        # Simple urgency heuristics
        text_to_eval = f"{main_symptom} {red_flags}".lower()
        urgent_terms = ["essoufflement", "douleur thoracique", "malaise", "confusion", "saignement", "intense"]
        priority_terms = ["fièvre", "fievre", "douleur", "grossesse", "diabète", "diabete"]
        
        if any(term in text_to_eval for term in urgent_terms):
            urgency = "urgent"
        elif any(term in text_to_eval for term in priority_terms):
            urgency = "priority"
        else:
            urgency = "routine"
            
        clinical_synthesis = (
            f"Synthese clinique preliminaire (non diagnostique) - Académique pour {patient_name} ({patient_age} ans).\n\n"
            f"Le patient rapporte comme motif principal : '{main_symptom}' évoluant depuis '{duration}'.\n"
            f"Signes de vigilance mentionnés : '{red_flags}'.\n"
            f"Antécédents et traitements : '{history}'.\n"
            f"Contexte additionnel : '{patient_context or 'Aucun context académique particulier'}'.\n\n"
            f"Orientation d'attente (simulation IA) : L'analyse des symptômes évoque un tableau clinique de niveau de priorité '{urgency.upper()}'. "
            "Les informations fournies ne permettent pas de formuler un diagnostic médical définitif. "
            "Une évaluation physique par un professionnel de santé est indispensable."
        )
        
        # Outils MCP mock
        from backend.app.mcp.client import get_general_advice, get_interim_care_advice
        general_advice = get_general_advice(main_symptom)
        interim_care = get_interim_care_advice(urgency, main_symptom)
        
        red_flags_list = [f for f in [red_flags] if f.strip() and f.lower() != "aucun"]
        
        return DiagnosticOutput(
            clinical_synthesis=clinical_synthesis,
            urgency_level=urgency,
            general_advice=general_advice,
            interim_care=interim_care,
            red_flags=red_flags_list
        )

    def generate_physician_suggestions(self, state: dict[str, Any]) -> PhysicianSuggestionOutput:
        answers = state.get("patient_answers", [])
        main_symptom = answers[1] if len(answers) > 1 else ""
        red_flags = answers[3] if len(answers) > 3 else ""
        
        text_to_eval = f"{main_symptom} {red_flags}".lower()
        urgent_terms = ["essoufflement", "douleur thoracique", "malaise", "confusion", "saignement", "intense"]
        priority_terms = ["fièvre", "fievre", "douleur", "grossesse", "diabète", "diabete", "toux"]
        
        if any(term in text_to_eval for term in urgent_terms):
            return PhysicianSuggestionOutput(
                suggested_treatment="Repos strict. Aucun traitement a domicile en attente d'orientation.",
                recommended_action="Appel immediat du SAMU (15) ou transfert securise aux urgences pour ECG et troponines.",
                clinical_notes="Signes cliniques d'alerte vitale (douleur thoracique / dyspnee). Suspicion clinique de syndrome coronaire aigu ou embolie pulmonaire.",
                urgency_level="urgent",
                follow_up="Surveillance constante des parametres vitaux par l'equipe de secours. Reevaluation clinique immediate."
            )
        elif any(term in text_to_eval for term in priority_terms):
            return PhysicianSuggestionOutput(
                suggested_treatment="Traitement symptomatique indicatif : Paracetamol 1g en cas de fievre/douleur (max 3g/jour), hydratation (1.5L d'eau/jour).",
                recommended_action="Consultation medicale physique sous 24-48 heures chez le generaliste. Bilan biologique simple si fievre persistante.",
                clinical_notes="Symptomes significatifs sans signe de gravite immediate. Infection respiratoire ou syndrome douloureux modere a controler.",
                urgency_level="priority",
                follow_up="Reevaluation clinique par le patient sous 48h. Consulter immediatement en cas de gene respiratoire."
            )
        else:
            return PhysicianSuggestionOutput(
                suggested_treatment="Mesures hygieno-dietetiques : Repos, hydratation, alimentation equilibree.",
                recommended_action="Surveillance simple. Consultation medicale ordinaire si persistance des symptomes au-dela de 7 jours.",
                clinical_notes="Tableau clinique begnin et stable, ne necessitant pas d'intervention therapeutique urgente.",
                urgency_level="routine",
                follow_up="Auto-surveillance par le patient. Prise de temperature si sensation de fievre."
            )

    def generate_report(self, state: dict[str, Any]) -> ReportOutput:
        from datetime import datetime, timezone
        
        disclaimer = "Ce systeme ne remplace pas une consultation medicale."
        
        report_md = f"""# RAPPORT MÉDICAL DE SYNTHÈSE ACADÉMIQUE
        
**Date de génération :** {datetime.now(timezone.utc).strftime("%d/%m/%Y à %H:%M UTC")}
**ID Consultation :** `{state.get('consultation_id', 'DEMO-ID')}`

---

## 1. Informations Patient
* **Nom :** {state.get('patient_name', 'Non renseigné')}
* **Âge :** {state.get('patient_age', 'Non renseigné')} ans
* **Contexte :** {state.get('patient_context', 'Non renseigné')}

## 2. Synthèse Clinique Préliminaire (IA)
{state.get('diagnostic_summary', 'Non disponible')}

## 3. Niveau d'Urgence Estimé & Conseils
* **Niveau :** {state.get('urgency_level', 'routine').upper()}
* **Orientation d'attente :**
{state.get('interim_care', 'Non disponible')}

## 4. Éducation Thérapeutique Générale
{state.get('general_advice', 'Non disponible')}

## 5. Revue Clinique Humaine (Médecin)
* **Médecin Validateur :** Dr/Pr {state.get('physician_name', 'Non validé')}
* **Décision Thérapeutique / Conduite à tenir :**
> {state.get('physician_treatment', 'Aucun traitement saisi.')}
* **Notes de révision :**
{state.get('physician_notes', 'Aucune note additionnelle.')}

---

## 6. Limites & Avertissement Légal
Ce rapport a été généré dans le cadre d'un projet académique universitaire. Le système d'intelligence artificielle n'a pas vocation à poser des actes de diagnostic ou de prescription. La décision finale incombe au médecin validateur humain.

> [!CAUTION]
> **{disclaimer}**
"""
        return ReportOutput(final_report=report_md)


def get_llm():
    """Instantiate LangChain ChatModel based on configuration."""
    provider = LLMConfig.PROVIDER
    
    if provider == "openai":
        try:
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(
                model=LLMConfig.MODEL_NAME,
                openai_api_key=LLMConfig.OPENAI_API_KEY,
                temperature=0.2
            )
        except ImportError:
            logger.warning("langchain-openai non installé. Utilisation du fallback.")
            
    elif provider == "ollama":
        try:
            from langchain_community.chat_models import ChatOllama
            return ChatOllama(
                base_url=LLMConfig.OLLAMA_BASE_URL,
                model=LLMConfig.MODEL_NAME,
                temperature=0.2
            )
        except ImportError:
            logger.warning("langchain-community non installé. Utilisation du fallback.")
            
    # Mock fallback
    return None


def run_diagnostic_chain(state: dict[str, Any]) -> DiagnosticOutput:
    """Run the diagnostic agent chain with LLM or fallback mock."""
    llm = get_llm()
    
    patient_name = state.get("patient_name", "Patient")
    patient_age = state.get("patient_age", "25")
    patient_context = state.get("patient_context", "")
    answers = state.get("patient_answers", [])
    
    if llm is None:
        logger.info("Utilisation du fournisseur Mock pour la synthèse clinique.")
        return MockLLMProvider().generate_diagnostic(patient_name, patient_age, patient_context, answers)
        
    try:
        # Build prompt
        from backend.app.llm.prompts.diagnostic_prompt import DIAGNOSTIC_SYSTEM_PROMPT
        from langchain_core.prompts import ChatPromptTemplate
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", DIAGNOSTIC_SYSTEM_PROMPT),
            ("human", (
                "Nom: {name}\nÂge: {age}\nContexte: {context}\n"
                "Réponses aux questions:\n"
                "1. Âge: {q1}\n"
                "2. Symptôme principal: {q2}\n"
                "3. Durée: {q3}\n"
                "4. Signes d'alerte: {q4}\n"
                "5. Antécédents: {q5}"
            ))
        ])
        
        # Try structured output
        try:
            structured_llm = llm.with_structured_output(DiagnosticOutput)
            chain = prompt | structured_llm
            result = chain.invoke({
                "name": patient_name,
                "age": patient_age,
                "context": patient_context,
                "q1": answers[0] if len(answers) > 0 else "",
                "q2": answers[1] if len(answers) > 1 else "",
                "q3": answers[2] if len(answers) > 2 else "",
                "q4": answers[3] if len(answers) > 3 else "",
                "q5": answers[4] if len(answers) > 4 else ""
            })
            
            # Enrich with MCP if empty
            from backend.app.mcp.client import get_general_advice, get_interim_care_advice
            if not result.general_advice:
                result.general_advice = get_general_advice(answers[1])
            if not result.interim_care:
                result.interim_care = get_interim_care_advice(result.urgency_level, answers[1])
                
            return result
        except Exception as e:
            logger.warning(f"Structured output failed: {e}. Fallback to string parsing.")
            # Fallback to string completion and manual mapping
            chain = prompt | llm
            response = chain.invoke({
                "name": patient_name,
                "age": patient_age,
                "context": patient_context,
                "q1": answers[0],
                "q2": answers[1],
                "q3": answers[2],
                "q4": answers[3],
                "q5": answers[4]
            })
            # Try parsing JSON from response
            text = response.content if hasattr(response, "content") else str(response)
            try:
                if "```json" in text:
                    text = text.split("```json")[1].split("```")[0].strip()
                elif "```" in text:
                    text = text.split("```")[1].split("```")[0].strip()
                data = json.loads(text)
                return DiagnosticOutput(**data)
            except Exception:
                return MockLLMProvider().generate_diagnostic(patient_name, patient_age, patient_context, answers)
    except Exception as ex:
        logger.error(f"Erreur lors de la génération LLM diagnostic: {ex}")
        return MockLLMProvider().generate_diagnostic(patient_name, patient_age, patient_context, answers)


def run_physician_suggest_chain(state: dict[str, Any]) -> PhysicianSuggestionOutput:
    """Run the physician suggestion assistant chain with LLM or fallback mock."""
    llm = get_llm()
    if llm is None:
        logger.info("Utilisation du fournisseur Mock pour les suggestions du médecin.")
        return MockLLMProvider().generate_physician_suggestions(state)
        
    try:
        from backend.app.llm.prompts.physician_suggest_prompt import PHYSICIAN_SUGGEST_SYSTEM_PROMPT
        from langchain_core.prompts import ChatPromptTemplate
        
        patient_name = state.get("patient_name", "Patient")
        patient_age = state.get("patient_age", "25")
        patient_context = state.get("patient_context", "")
        answers = state.get("patient_answers", [])
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", PHYSICIAN_SUGGEST_SYSTEM_PROMPT),
            ("human", (
                "Patient: {name} ({age} ans)\n"
                "Contexte: {context}\n"
                "Réponses du patient:\n"
                "1. Âge: {q1}\n"
                "2. Symptôme: {q2}\n"
                "3. Durée: {q3}\n"
                "4. Signes d'alerte: {q4}\n"
                "5. Antécédents: {q5}\n\n"
                "Synthèse initiale IA: {diagnostic_summary}\n"
                "Urgence estimée: {urgency_level}\n"
                "Orientation d'attente MCP: {interim_care}"
            ))
        ])
        
        try:
            structured_llm = llm.with_structured_output(PhysicianSuggestionOutput)
            chain = prompt | structured_llm
            result = chain.invoke({
                "name": patient_name,
                "age": patient_age,
                "context": patient_context,
                "q1": answers[0] if len(answers) > 0 else "",
                "q2": answers[1] if len(answers) > 1 else "",
                "q3": answers[2] if len(answers) > 2 else "",
                "q4": answers[3] if len(answers) > 3 else "",
                "q5": answers[4] if len(answers) > 4 else "",
                "diagnostic_summary": state.get("diagnostic_summary", ""),
                "urgency_level": state.get("urgency_level", ""),
                "interim_care": state.get("interim_care", "")
            })
            return result
        except Exception as e:
            logger.warning(f"Structured physician suggestions failed: {e}. Fallback to string parsing.")
            chain = prompt | llm
            response = chain.invoke({
                "name": patient_name,
                "age": patient_age,
                "context": patient_context,
                "q1": answers[0] if len(answers) > 0 else "",
                "q2": answers[1] if len(answers) > 1 else "",
                "q3": answers[2] if len(answers) > 2 else "",
                "q4": answers[3] if len(answers) > 3 else "",
                "q5": answers[4] if len(answers) > 4 else "",
                "diagnostic_summary": state.get("diagnostic_summary", ""),
                "urgency_level": state.get("urgency_level", ""),
                "interim_care": state.get("interim_care", "")
            })
            text = response.content if hasattr(response, "content") else str(response)
            try:
                if "```json" in text:
                    text = text.split("```json")[1].split("```")[0].strip()
                elif "```" in text:
                    text = text.split("```")[1].split("```")[0].strip()
                data = json.loads(text)
                return PhysicianSuggestionOutput(**data)
            except Exception:
                return MockLLMProvider().generate_physician_suggestions(state)
    except Exception as ex:
        logger.error(f"Erreur lors de la génération des suggestions médecin par le LLM: {ex}")
        return MockLLMProvider().generate_physician_suggestions(state)


def run_report_chain(state: dict[str, Any]) -> ReportOutput:
    """Run the report agent chain with LLM or fallback mock."""
    llm = get_llm()
    if llm is None:
        return MockLLMProvider().generate_report(state)
        
    try:
        from backend.app.llm.prompts.report_prompt import REPORT_SYSTEM_PROMPT
        from langchain_core.prompts import ChatPromptTemplate
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", REPORT_SYSTEM_PROMPT),
            ("human", (
                "Dossier de consultation:\n"
                "- Patient: {patient_name} ({patient_age} ans)\n"
                "- Contexte: {patient_context}\n"
                "- Synthèse Clinique Initiale: {diagnostic_summary}\n"
                "- Urgence estimée: {urgency_level}\n"
                "- Conseils généraux MCP: {general_advice}\n"
                "- Recommandation d'attente MCP: {interim_care}\n"
                "- Médecin Validateur: Dr/Pr {physician_name}\n"
                "- Conduite à tenir proposée: {physician_treatment}\n"
                "- Notes additionnelles: {physician_notes}"
            ))
        ])
        
        try:
            structured_llm = llm.with_structured_output(ReportOutput)
            chain = prompt | structured_llm
            result = chain.invoke({
                "patient_name": state.get("patient_name", ""),
                "patient_age": state.get("patient_age", ""),
                "patient_context": state.get("patient_context", ""),
                "diagnostic_summary": state.get("diagnostic_summary", ""),
                "urgency_level": state.get("urgency_level", ""),
                "general_advice": state.get("general_advice", ""),
                "interim_care": state.get("interim_care", ""),
                "physician_name": state.get("physician_name", ""),
                "physician_treatment": state.get("physician_treatment", ""),
                "physician_notes": state.get("physician_notes", "")
            })
            return result
        except Exception as e:
            logger.warning(f"Structured report output failed: {e}. Fallback to text generation.")
            chain = prompt | llm
            response = chain.invoke({
                "patient_name": state.get("patient_name", ""),
                "patient_age": state.get("patient_age", ""),
                "patient_context": state.get("patient_context", ""),
                "diagnostic_summary": state.get("diagnostic_summary", ""),
                "urgency_level": state.get("urgency_level", ""),
                "general_advice": state.get("general_advice", ""),
                "interim_care": state.get("interim_care", ""),
                "physician_name": state.get("physician_name", ""),
                "physician_treatment": state.get("physician_treatment", ""),
                "physician_notes": state.get("physician_notes", "")
            })
            text = response.content if hasattr(response, "content") else str(response)
            try:
                if "```json" in text:
                    text = text.split("```json")[1].split("```")[0].strip()
                data = json.loads(text)
                return ReportOutput(final_report=data.get("final_report", text))
            except Exception:
                return ReportOutput(final_report=text)
    except Exception as ex:
        logger.error(f"Erreur lors de la génération LLM du rapport: {ex}")
        return MockLLMProvider().generate_report(state)
