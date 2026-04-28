# schemas/shopping_guide.py

from pydantic import BaseModel, Field, model_validator, field_validator
from typing import Optional
from enum import Enum


class Priority(str, Enum):
    ESSENTIAL = "essential"       # Need this before baby arrives / this week
    RECOMMENDED = "recommended"   # High value, get soon
    NICE_TO_HAVE = "nice_to_have" # Good addition when budget allows


class ProductRecommendation(BaseModel):
    category: str = Field(description="Product category e.g. 'High Chair'")
    product_name: Optional[str] = Field(
        default=None,
        description="Specific product name from catalog. Null if not found."
    )
    brand: Optional[str] = Field(default=None)
    price_aed: Optional[float] = Field(default=None)
    catalog_id: Optional[str] = Field(default=None)
    found_in_catalog: bool = Field(
        description="True only if CatalogSearchTool returned this product. Never set True manually."
    )
    priority: Priority
    confidence: float = Field(
        ge=0.0, le=1.0,
        description="Agent's confidence this is relevant. 0 = uncertain, 1 = certain."
    )

    @field_validator("priority", mode="before")
    @classmethod
    def coerce_priority(cls, v: str) -> str:
        if not isinstance(v, str):
            return v
        v = v.lower().strip().replace("-", "_").replace(" ", "_")
        if v in ["important", "critical", "must_have", "high", "essential"]:
            return "essential"
        if v in ["medium", "good_to_have", "good", "useful", "recommended"]:
            return "recommended"
        if v in ["low", "optional", "nice_to_have"]:
            return "nice_to_have"
        return v
    why_now_en: str = Field(
        description="Why this product is relevant right now, in English. 1-2 sentences."
    )
    why_now_ar: str = Field(
        default="",
        description="Why this product is relevant right now, in Arabic. Native copy — not translation."
    )

    @model_validator(mode="after")
    def require_product_if_found(self):
        if self.found_in_catalog and self.product_name is None:
            raise ValueError("product_name must be set when found_in_catalog is True")
        if not self.found_in_catalog:
            # Zero out catalog-specific fields when not found
            self.product_name = None
            self.catalog_id = None
            self.confidence = min(self.confidence, 0.4)
        return self


class ShoppingGuide(BaseModel):
    query_en: str = Field(description="Normalised version of the user's query in English")
    detected_stage: str = Field(description="e.g. 'Infant — 6 months, starting solids'")
    age_months: Optional[int] = Field(
        default=None,
        description="Extracted baby age in months. Null if not applicable."
    )
    in_scope: bool = Field(
        description="False if the request is outside Mumzworld's scope."
    )
    out_of_scope_reason: Optional[str] = Field(
        default=None,
        description="Populated only when in_scope is False."
    )
    recommendations: list[ProductRecommendation] = Field(
        default_factory=list,
        description="Empty when in_scope is False."
    )
    agent_note_en: Optional[str] = Field(
        default=None,
        description="Any caveats, e.g. 'Some products unavailable in KSA — check shipping page.'"
    )
    agent_note_ar: Optional[str] = Field(default=None)

    @model_validator(mode="after")
    def validate_scope(self):
        if not self.in_scope:
            if not self.out_of_scope_reason:
                raise ValueError("out_of_scope_reason required when in_scope is False")
            self.recommendations = []
        return self
