"""
JARVIS GOAT — Intent Parser
Parses Ollama responses to extract actions vs. conversations.
"""

import json
import re
from dataclasses import dataclass, field
from typing import Optional

from utils.logger import logger


@dataclass
class ParsedIntent:
    """Structured representation of a parsed user intent."""
    action: str = "conversation"            # Action type
    params: dict = field(default_factory=dict)  # Action parameters
    response: str = ""                      # What JARVIS should say
    raw: str = ""                           # Raw LLM output


def _extract_json_objects(text: str) -> list[str]:
    """Extract all top-level JSON objects from text, handling nested braces."""
    results = []
    i = 0
    while i < len(text):
        if text[i] == '{':
            depth = 0
            start = i
            while i < len(text):
                if text[i] == '{':
                    depth += 1
                elif text[i] == '}':
                    depth -= 1
                    if depth == 0:
                        results.append(text[start:i + 1])
                        break
                i += 1
        i += 1
    return results


def parse_llm_response(raw_response: str) -> ParsedIntent:
    """
    Parse an Ollama response into a structured intent.

    The LLM is prompted to respond with JSON for actions,
    and plain text for conversation. This parser handles both.
    """
    raw = raw_response.strip()

    # ── Try to extract JSON action blocks (handles nested braces) ──
    json_candidates = _extract_json_objects(raw)
    for candidate in json_candidates:
        try:
            data = json.loads(candidate)
            if isinstance(data, dict) and "action" in data:
                action = data.get("action", "conversation")
                params = data.get("params", {})
                response = data.get("response", "")

                if action and action != "conversation":
                    logger.info(f"🎯 Parsed action: {action} | params: {params}")
                    return ParsedIntent(
                        action=action,
                        params=params,
                        response=response,
                        raw=raw,
                    )
        except (json.JSONDecodeError, ValueError):
            continue

    # ── Also try finding JSON in a code block ──────────────
    code_block = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', raw, re.DOTALL)
    if code_block:
        try:
            data = json.loads(code_block.group(1))
            action = data.get("action", "conversation")
            params = data.get("params", {})
            response = data.get("response", "")

            if action and action != "conversation":
                logger.info(f"🎯 Parsed action (from code block): {action} | params: {params}")
                return ParsedIntent(
                    action=action,
                    params=params,
                    response=response,
                    raw=raw,
                )
        except (json.JSONDecodeError, ValueError):
            pass

    # ── Fallback: treat entire response as conversation ────
    # Clean up any stray formatting from the LLM
    clean = raw
    # Remove markdown artifacts the LLM might have included
    clean = re.sub(r'\*+', '', clean)      # bold/italic markers
    clean = re.sub(r'#{1,6}\s*', '', clean)  # headers
    clean = clean.strip()

    return ParsedIntent(
        action="conversation",
        params={},
        response=clean if clean else raw,
        raw=raw,
    )


# ── Destructive Action Detection ──────────────────────────────
DESTRUCTIVE_ACTIONS = {
    "system": {"shutdown", "restart", "format"},
    "file": {"delete"},
}


def is_destructive(intent: ParsedIntent) -> bool:
    """Check if an intent requires user confirmation."""
    action = intent.action
    if action in DESTRUCTIVE_ACTIONS:
        sub_actions = DESTRUCTIVE_ACTIONS[action]
        # Check params for destructive sub-commands
        command = intent.params.get("command", "")
        operation = intent.params.get("operation", "")
        return command in sub_actions or operation in sub_actions
    return False
