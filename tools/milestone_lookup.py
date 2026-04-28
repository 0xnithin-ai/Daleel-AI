# tools/milestone_lookup.py

from langchain.tools import BaseTool
from pydantic import BaseModel, Field, field_validator
from typing import Optional, Any
import json
import re

MILESTONE_DATA = {
    "pregnancy": {
        "developmental_stage": "Pregnancy",
        "key_needs": ["nursery_prep", "nursing_prep", "maternity_wear", "baby_gear"],
        "product_categories": [
            "nursing pillows", "breast pumps", "bassinet", "crib",
            "swaddle blankets", "newborn diapers", "baby monitor",
            "baby skincare", "baby bath set", "stroller"
        ],
        "notes": "Focus on essentials. Prioritise sleep safety (flat firm surface), feeding setup, and first-week basics."
    },
    "newborn_0_3m": {
        "developmental_stage": "Newborn (0-3 months)",
        "key_needs": ["feeding", "sleep", "skin_care", "diapering"],
        "product_categories": [
            "nursing pillows", "breast pumps", "formula dispensers",
            "bassinet", "swaddle blankets", "newborn diapers",
            "baby skincare", "baby monitor"
        ],
        "notes": "Safety is paramount. All products should be age-appropriate for newborns."
    },
    "infant_4_6m": {
        "developmental_stage": "Infant (4-6 months)",
        "key_needs": ["tummy_time", "sensory_play", "feeding_transition"],
        "product_categories": [
            "play mat", "activity gym", "soft toys", "teethers",
            "high chair", "baby carrier", "door bouncer"
        ],
        "notes": "Starting solids typically begins around 6 months. Watch for readiness cues."
    },
    "infant_6_9m": {
        "developmental_stage": "Infant (6-9 months)",
        "key_needs": ["starting_solids", "sitting", "sensory_exploration"],
        "product_categories": [
            "high chair", "suction bowl set", "silicone spoons",
            "baby food processor", "stacking toys", "bath toys",
            "sippy cup", "soft blocks"
        ],
        "notes": "Starting solids is a major milestone. Products should be BPA-free."
    },
    "infant_9_12m": {
        "developmental_stage": "Older Infant (9-12 months)",
        "key_needs": ["crawling", "pulling_to_stand", "finger_foods", "safety"],
        "product_categories": [
            "baby gates", "corner guards", "outlet covers", "push walker",
            "finger food snacks", "straw cup", "shape sorter", "bath seat"
        ],
        "notes": "Baby-proofing becomes critical as mobility increases rapidly."
    },
    "toddler_12_24m": {
        "developmental_stage": "Young Toddler (12-24 months)",
        "key_needs": ["walking", "language", "independence", "outdoor_play"],
        "product_categories": [
            "ride-on toys", "outdoor sandbox", "art supplies", "board books",
            "toddler shoes", "potty training seat", "toddler backpack"
        ],
        "notes": "Potty training readiness varies widely. Don't push before signals."
    },
    "toddler_24_36m": {
        "developmental_stage": "Older Toddler (2-3 years)",
        "key_needs": ["pretend_play", "language_explosion", "potty_training", "social_play"],
        "product_categories": [
            "play kitchen", "dress-up costumes", "puzzles", "tricycle",
            "potty training kit", "story books", "crayons and colouring"
        ],
        "notes": "Language explosion phase — books and conversational toys are highly valuable."
    },
    "preschool_3_5y": {
        "developmental_stage": "Preschool (3-5 years)",
        "key_needs": ["school_readiness", "fine_motor", "social_skills", "physical_activity"],
        "product_categories": [
            "balance bike", "building blocks", "art and craft sets",
            "backpack", "lunch box", "educational games", "outdoor play equipment"
        ],
        "notes": "Focus on school readiness. UAE nurseries typically start at 2.5-3 years."
    },
    "school_age_5_8y": {
        "developmental_stage": "School Age (5-8 years)",
        "key_needs": ["reading", "sport", "independence", "creativity"],
        "product_categories": [
            "chapter books", "sports equipment", "STEM toys",
            "scooter", "art supplies", "school backpack"
        ],
        "notes": "Interests diverge rapidly. Ask about child's specific interests for best results."
    },
}

def _parse_age(v) -> int:
    """Robustly coerce any LLM age string to int."""
    if isinstance(v, int):
        return v
    s = str(v).strip()
    if "=" in s:
        s = s.split("=", 1)[-1].strip()
    match = re.search(r"-?\d+", s)
    if match:
        return int(match.group())
    raise ValueError(f"Cannot parse age from: {v!r}")


def get_stage_key(age_months) -> str:
    """Map age in months to a MILESTONE_DATA key."""
    age_months = _parse_age(age_months)  # defensive coercion
    if age_months < 0:
        return "pregnancy"
    if age_months < 4:
        return "newborn_0_3m"
    if age_months < 6:
        return "infant_4_6m"
    if age_months < 9:
        return "infant_6_9m"
    if age_months < 13:
        return "infant_9_12m"
    if age_months < 25:
        return "toddler_12_24m"
    if age_months < 37:
        return "toddler_24_36m"
    if age_months < 61:
        return "preschool_3_5y"
    if age_months <= 96:
        return "school_age_5_8y"
    return None


class MilestoneLookupInput(BaseModel):
    age_months: int = Field(
        description="Baby or child age in months. Use -1 for pregnancy."
    )
    context: Optional[str] = Field(
        default="",
        description="Additional context about the specific situation, e.g. 'going back to work', 'has reflux', 'twins'."
    )

    @field_validator("age_months", mode="before")
    @classmethod
    def coerce_age_months(cls, v: Any) -> int:
        """Handle LLM outputs like 'age_months = 6', '6 months', or plain '6'."""
        if isinstance(v, int):
            return v
        s = str(v).strip()
        # Strip assignment syntax: 'age_months = 6' -> '6'
        if "=" in s:
            s = s.split("=", 1)[-1].strip()
        # Extract first integer found (handles '6 months', '6.0', etc.)
        match = re.search(r"-?\d+", s)
        if match:
            return int(match.group())
        raise ValueError(f"Cannot parse age_months from: {v!r}")


class MilestoneLookupTool(BaseTool):
    name: str = "MilestoneLookupTool"
    description: str = (
        "Look up developmental milestones and recommended product categories "
        "for a baby or child at a given age in months. Call this FIRST before "
        "searching the catalog. Returns product categories to search for. "
        "Use age_months=-1 for pregnancy."
    )
    args_schema: type[BaseModel] = MilestoneLookupInput

    def _run(self, age_months, context: str = "") -> str:
        age_months = _parse_age(age_months)  # guard against raw string bypass
        stage_key = get_stage_key(age_months)
        if not stage_key:
            return json.dumps({
                "error": "Age out of Mumzworld scope (pregnancy to ~8 years)",
                "product_categories": []
            })
        data = MILESTONE_DATA[stage_key].copy()
        data["context_received"] = context
        return json.dumps(data, ensure_ascii=False)
