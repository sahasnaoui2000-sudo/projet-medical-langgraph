from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from backend.app.mcp.medical_logic import (
    general_medical_advice,
    interim_recommendations,
    urgency_level,
)

mcp = FastMCP("academic-medical-mcp")


@mcp.tool()
def medical_general_advice(symptom: str) -> str:
    """Return general educational medical advice."""
    return general_medical_advice(symptom)


@mcp.tool()
def medical_urgency_level(red_flags: str, symptom: str = "") -> str:
    """Classify a cautious urgency level: routine, priority or urgent."""
    return urgency_level(red_flags=red_flags, symptom=symptom)


@mcp.tool()
def medical_interim_recommendations(urgency_level_value: str, symptom: str) -> str:
    """Return cautious interim recommendations."""
    return interim_recommendations(urgency_level_value=urgency_level_value, symptom=symptom)


if __name__ == "__main__":
    mcp.run()
