# tools/scope_checker.py

from langchain.tools import BaseTool
from pydantic import BaseModel, Field
import json

OUT_OF_SCOPE_SIGNALS = [
    "adult", "husband", "grown up", "teenager", "teen",
    "weight loss", "diet pill", "alcohol", "weapon",
    "laptop", "phone", "car", "cryptocurrency", "betting",
    "protein powder", "gym supplement", "adult fitness",
]


class ScopeCheckerInput(BaseModel):
    input_text: str = Field(description="The raw user input to check")


class ScopeCheckerTool(BaseTool):
    name: str = "ScopeCheckerTool"
    description: str = (
        "Check if the user's request is within Mumzworld's scope: "
        "products for mothers, babies, and children aged 0-12. "
        "Call this when you're unsure if the request is in scope."
    )
    args_schema: type[BaseModel] = ScopeCheckerInput

    def _run(self, input_text: str) -> str:
        text_lower = input_text.lower()
        for signal in OUT_OF_SCOPE_SIGNALS:
            if signal in text_lower:
                return json.dumps({
                    "in_scope": False,
                    "reason": (
                        f"Request appears to be for '{signal}', which is outside "
                        f"Mumzworld's product range (mothers, babies, children 0-12)."
                    )
                })
        return json.dumps({"in_scope": True})
