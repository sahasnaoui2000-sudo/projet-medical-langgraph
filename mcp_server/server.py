from __future__ import annotations
import os
import sys

# Ensure d:\projet_agentic is in path to allow absolute imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mcp.server.fastmcp import FastMCP
from mcp_server.tools.urgency_tool import evaluate_urgency
from mcp_server.tools.care_tool import get_interim_care
from mcp_server.tools.symptom_tool import get_symptom_guidance

mcp = FastMCP("clinical-academic-mcp")

@mcp.tool(name="evaluate_urgency_level")
def evaluate_urgency_level(red_flags: str, symptom: str = "") -> str:
    """Classify the patient's urgency level as routine, priority, or urgent based on symptoms and red flags."""
    return evaluate_urgency(red_flags=red_flags, symptom=symptom)

@mcp.tool(name="get_interim_care_advice")
def get_interim_care_advice(urgency_level: str, symptom: str = "") -> str:
    """Provide cautious, non-diagnostic interim care advice depending on the urgency level."""
    return get_interim_care(urgency_level=urgency_level, symptom=symptom)

@mcp.tool(name="get_symptom_guidance_advice")
def get_symptom_guidance_advice(symptom: str) -> str:
    """Return general educational guidance and lifestyle recommendations for standard symptoms."""
    return get_symptom_guidance(symptom=symptom)

if __name__ == "__main__":
    mcp.run()
