# agent/output_parser.py

import json
import re
from schemas.shopping_guide import ShoppingGuide
from pydantic import ValidationError


def parse_agent_output(raw_output: str) -> ShoppingGuide | dict:
    """
    Extract JSON from agent's Final Answer and validate against ShoppingGuide schema.
    Returns a ShoppingGuide or an explicit error dict. Never raises silently.
    """
    # Strip markdown code fences if present
    cleaned = re.sub(r"```(?:json)?\n?", "", raw_output).strip()

    # Find the first JSON object in the output
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        return {
            "parse_error": "No JSON object found in agent output",
            "raw": raw_output[:500]
        }

    try:
        data = json.loads(match.group())
        return ShoppingGuide(**data)
    except json.JSONDecodeError as e:
        return {"parse_error": f"Invalid JSON: {e}", "raw": match.group()[:500]}
    except ValidationError as e:
        return {"parse_error": f"Schema validation failed: {e}", "raw": data}
