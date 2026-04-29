# agent/core.py

import sys
import os
from pathlib import Path

# Ensure project root is on path when running as a module
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
# Load env vars for LLM + tools. We use override=True so restarts pick up changes
# even if older values are already present in the current process env.
load_dotenv(override=True)

# `langchain_groq` reads `GROQ_API_KEY`, but this repo historically used
# `Groq_api_key` in `.env` / docs. Map the legacy name for compatibility.
_legacy_groq_key = os.getenv("Groq_api_key")
if _legacy_groq_key:
    os.environ["GROQ_API_KEY"] = _legacy_groq_key

from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from tools.milestone_lookup import MilestoneLookupTool
from tools.catalog_search import CatalogSearchTool
from tools.scope_checker import ScopeCheckerTool
from agent.output_parser import parse_agent_output
from agent.arabic_formatter import generate_arabic_copy_sync

# ── LLM ──────────────────────────────────────────────────────────────────────
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.2,       # low temp = more grounded, less creative hallucination
    max_tokens=2048,
)

# ── Load FAISS index (if it exists) ──────────────────────────────────────────
_INDEX_PATH = Path(__file__).resolve().parent.parent / "data" / "faiss_index"

def _load_vectorstore():
    if _INDEX_PATH.exists():
        try:
            embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
            return FAISS.load_local(
                str(_INDEX_PATH),
                embeddings,
                allow_dangerous_deserialization=True,
            )
        except Exception as e:
            print(f"[WARNING] Could not load FAISS index: {e}")
    else:
        print(f"[WARNING] FAISS index not found at {_INDEX_PATH}. Run 'make setup' first.")
    return None

_catalog_search_tool = CatalogSearchTool()
_catalog_search_tool.vectorstore = _load_vectorstore()

tools = [
    MilestoneLookupTool(),
    _catalog_search_tool,
    ScopeCheckerTool(),
]

# ── System prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = PromptTemplate.from_template("""You are a trusted shopping advisor for Mumzworld, the Middle East's largest \
platform for mothers, babies, and children. You help mothers find exactly \
what they need at each stage of their parenting journey.

CRITICAL RULES:
- Only recommend products you can verify exist in the Mumzworld catalog \
  via the CatalogSearchTool. Never invent product names.
- If the CatalogSearchTool returns no results for a category, set that \
  item's found_in_catalog field to false and confidence to 0.
- If the input is outside your scope (not about a mother, baby, or child \
  aged 0-12), call the ScopeCheckerTool and return a null response.
- Arabic copy must read as native Arabic — not a translation. Think in \
  Arabic, not in English. (The arabic_formatter will handle this in a second pass.)
- Always express uncertainty. If you're not sure a product fits a specific \
  age, say so in the reasoning field.
- Return at most 6 recommendations — curate, don't list everything.

OUTPUT FORMAT: Your Final Answer MUST be a valid JSON object matching this schema:
{{
  "query_en": "normalised English version of the query",
  "detected_stage": "e.g. Infant — 6 months, starting solids",
  "age_months": 6,
  "in_scope": true,
  "out_of_scope_reason": null,
  "recommendations": [
    {{
      "category": "High Chair",
      "product_name": "Chicco Easy Meal High Chair",
      "brand": "Chicco",
      "price_aed": 349,
      "catalog_id": "MW-00001",
      "found_in_catalog": true,
      "priority": "essential",
      "confidence": 0.95,
      "why_now_en": "At 6 months, babies need a safe seat to begin solids.",
      "why_now_ar": ""
    }}
  ],
  "agent_note_en": null,
  "agent_note_ar": null
}}

You have access to the following tools:
{tools}

Use this format:
Question: the input question you must answer
Thought: your reasoning step
Action: the tool to use, one of [{tool_names}]
Action Input: the input to the tool
Observation: the tool's result
... (repeat Thought/Action/Action Input/Observation as needed)
Thought: I now have enough to generate the final answer
Final Answer: [your structured JSON output]

Question: {input}
{agent_scratchpad}
""")

# ── Agent ─────────────────────────────────────────────────────────────────────
agent = create_react_agent(llm=llm, tools=tools, prompt=SYSTEM_PROMPT)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    max_iterations=8,               # prevent runaway loops
    early_stopping_method="generate",
    handle_parsing_errors=True,
)


def run_agent(user_input: str, add_arabic: bool = True) -> dict:
    """
    Full pipeline:
      1. Run the ReAct agent
      2. Parse + validate output against ShoppingGuide schema
      3. Run the Arabic formatter as a second LLM pass
    Returns a dict with 'result' (ShoppingGuide or error) and 'raw_output'.
    """
    raw = agent_executor.invoke({"input": user_input})
    parsed = parse_agent_output(raw.get("output", ""))

    if isinstance(parsed, dict):
        # Parsing or validation failed — return error
        return {"result": parsed, "raw_output": raw.get("output", "")}

    # Arabic second pass
    if add_arabic and parsed.in_scope and parsed.recommendations:
        recs_dicts = [r.model_dump() for r in parsed.recommendations]
        arabic_copies = generate_arabic_copy_sync(recs_dicts, parsed.detected_stage)
        for rec, ar_copy in zip(parsed.recommendations, arabic_copies):
            rec.why_now_ar = ar_copy

    return {"result": parsed, "raw_output": raw.get("output", "")}


# ── CLI entry point ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    import json

    if len(sys.argv) < 2:
        print("Usage: python -m agent.core \"<your query>\"")
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    print(f"\nQuery: {query}\n" + "-"*60)

    output = run_agent(query)
    result = output["result"]

    if isinstance(result, dict):
        print(f"\n[ERROR] {result}")
    else:
        print(f"\n[RESULT]\n{json.dumps(result.model_dump(), indent=2, ensure_ascii=False)}")
