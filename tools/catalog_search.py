# tools/catalog_search.py

from langchain.tools import BaseTool
from langchain_community.vectorstores import FAISS
from pydantic import BaseModel, Field
import json


class CatalogSearchInput(BaseModel):
    query: str = Field(
        description="Product search query, e.g. 'high chair for 6 month old'"
    )
    max_results: int = Field(
        default=3,
        description="Maximum products to return"
    )


class CatalogSearchTool(BaseTool):
    name: str = "CatalogSearchTool"
    description: str = (
        "Search the Mumzworld product catalog for specific products. "
        "Returns matching products with name, price (AED), brand, and category. "
        "If no results are found, returns an empty list — do NOT invent products. "
        "Call this once per product category you need to recommend."
    )
    args_schema: type[BaseModel] = CatalogSearchInput
    vectorstore: FAISS = None  # injected at startup

    class Config:
        arbitrary_types_allowed = True

    def _run(self, query: str, max_results: int = 3) -> str:
        if self.vectorstore is None:
            return json.dumps({"error": "Catalog not loaded", "products": []})

        docs = self.vectorstore.similarity_search(query, k=max_results)
        products = []
        for doc in docs:
            meta = doc.metadata
            products.append({
                "name": meta.get("name"),
                "brand": meta.get("brand"),
                "price_aed": meta.get("price_aed"),
                "category": meta.get("category"),
                "age_range": meta.get("age_range"),
                "catalog_id": meta.get("id"),
                "rating": meta.get("rating"),
                "in_stock": meta.get("in_stock"),
            })

        if not products:
            return json.dumps({
                "found": False,
                "message": "No products found in catalog for this query",
                "products": []
            })

        return json.dumps({"found": True, "products": products}, ensure_ascii=False)
