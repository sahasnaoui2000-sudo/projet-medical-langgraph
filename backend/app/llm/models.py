from __future__ import annotations
from pydantic import BaseModel, Field

class DiagnosticOutput(BaseModel):
    """Pydantic model representing structured diagnostic synthesis from symptoms."""
    clinical_synthesis: str = Field(
        ..., 
        description="Cautious, detailed preliminary clinical synthesis of symptoms. No definitive diagnosis."
    )
    urgency_level: str = Field(
        ..., 
        description="Calculated urgency level: 'routine', 'priority', or 'urgent'."
    )
    general_advice: str = Field(
        ..., 
        description="General lifestyle recommendations and health education relevant to the symptoms."
    )
    interim_care: str = Field(
        ..., 
        description="Cautious interim advice or home-care guidelines while awaiting physical medical consult."
    )
    red_flags: list[str] = Field(
        default_factory=list,
        description="List of specific critical red flags detected (e.g. chest pain, severe dyspnea, confusion)."
    )

class ReportOutput(BaseModel):
    """Pydantic model representing the final structured medical report."""
    final_report: str = Field(
        ...,
        description="Structured final consultation report formatted in Markdown, incorporating all details and the mandatory legal disclaimer."
    )

class PhysicianSuggestionOutput(BaseModel):
    """Pydantic model representing automated suggestions to pre-fill the physician review."""
    suggested_treatment: str = Field(
        ...,
        description="Propositions de conduite a tenir, prescription symptomatique ou de confort indicative."
    )
    recommended_action: str = Field(
        ...,
        description="Orientation, surveillance clinique immediate ou examens paracliniques utiles."
    )
    clinical_notes: str = Field(
        ...,
        description="Synthese clinique interne explicative a destination du praticien validateur."
    )
    urgency_level: str = Field(
        ...,
        description="Niveau de risque suggere de maniere prudente : 'routine', 'priority' ou 'urgent'."
    )
    follow_up: str = Field(
        ...,
        description="Modalites recommandees de suivi, de reevaluation clinique et de surveillance."
    )

