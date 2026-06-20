from __future__ import annotations

import asyncio
import os
import sys
from contextlib import AsyncExitStack
from typing import Any

from mcp_server.tools.symptom_tool import get_symptom_guidance
from mcp_server.tools.urgency_tool import evaluate_urgency
from mcp_server.tools.care_tool import get_interim_care


def _mcp_enabled() -> bool:
    return os.getenv("USE_MCP_CLIENT", "false").lower() == "true"


async def _call_mcp_tool(tool_name: str, arguments: dict[str, Any]) -> str:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    # Build the root project path to Pythonpath
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    env = os.environ.copy()
    env["PYTHONPATH"] = project_root + os.pathsep + env.get("PYTHONPATH", "")

    server_parameters = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_server.server"],
        env=env
    )
    async with AsyncExitStack() as stack:
        read_stream, write_stream = await stack.enter_async_context(stdio_client(server_parameters))
        session = await stack.enter_async_context(ClientSession(read_stream, write_stream))
        await session.initialize()
        result = await session.call_tool(tool_name, arguments)
        if result.content:
            return getattr(result.content[0], "text", str(result.content[0]))
        return ""


def _run_mcp(tool_name: str, arguments: dict[str, Any], fallback: str) -> str:
    if not _mcp_enabled():
        return fallback
    try:
        return asyncio.run(_call_mcp_tool(tool_name, arguments))
    except Exception:
        return fallback


def get_general_advice(symptom: str) -> str:
    fallback = get_symptom_guidance(symptom)
    return _run_mcp("get_symptom_guidance_advice", {"symptom": symptom}, fallback)


def get_urgency_level(red_flags: str, symptom: str = "") -> str:
    fallback = evaluate_urgency(red_flags=red_flags, symptom=symptom)
    return _run_mcp(
        "evaluate_urgency_level",
        {"red_flags": red_flags, "symptom": symptom},
        fallback,
    )


def get_interim_care_advice(urgency_level: str, symptom: str) -> str:
    fallback = get_interim_care(urgency_level=urgency_level, symptom=symptom)
    return _run_mcp(
        "get_interim_care_advice",
        {"urgency_level": urgency_level, "symptom": symptom},
        fallback,
    )
