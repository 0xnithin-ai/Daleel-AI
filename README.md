# Daleel Stage-Aware Shopping Agent

A Python + LangChain ReAct agent that converts a parent's free-text situation into a structured shopping guide for mothers, babies, and children.

It is designed to:
- infer the developmental stage from the prompt,
- fetch grounded products from a synthetic Daleel catalog (FAISS search),
- return validated JSON output using Pydantic,
- optionally generate native-style Arabic recommendation text.

---

## What This Project Is

This repository implements an AI shopping advisor prototype for Daleel use cases.  
Input can be English or Arabic (for example: "My baby is 6 months and starting solids").  
Output is a schema-validated shopping guide with prioritized product recommendations.

The agent is "stage-aware": it first identifies likely child/mother stage needs, then searches matching catalog products instead of inventing items.

---

## Tech Stack

- Python
- LangChain (`create_react_agent` + `AgentExecutor`)
- Groq LLM (`llama-3.3-70b-versatile`) for reasoning + Arabic pass
- HuggingFace sentence transformer embeddings (`all-MiniLM-L6-v2`)
- FAISS local vector index
- Pydantic v2 for strict output schema validation
- Streamlit for local UI

---

## Project Structure

```text
Daleel/
├── README.md
├── requirements.txt
├── Makefile
├── .env.example
│
├── agent/
│   ├── core.py              # Main agent pipeline + CLI entry
│   ├── output_parser.py     # Extracts/validates JSON into schema
│   └── arabic_formatter.py  # Arabic copy generation pass
│
├── tools/
│   ├── milestone_lookup.py  # Stage-to-needs/category mapping
│   ├── catalog_search.py    # FAISS similarity search over catalog
│   └── scope_checker.py     # In/out-of-scope guardrail
│
├── schemas/
│   └── shopping_guide.py    # Pydantic models for final response
│
├── data/
│   ├── generate_catalog.py  # Generates synthetic catalog.json
│   ├── build_index.py       # Builds local FAISS index
│   ├── catalog.json         # Generated synthetic catalog
│   └── faiss_index/         # Generated vector index files
│
├── evals/
│   ├── test_cases.py        # Evaluation scenarios
│   ├── scorer.py            # Scoring rubric implementation
│   ├── run_evals.py         # Eval runner
│   └── results.json         # Latest eval output
│
└── app/
    └── streamlit_app.py     # Optional web UI
```

---

## Architecture

```mermaid
flowchart TD
    A[User Query EN/AR] --> B[LangChain ReAct Agent in agent/core.py]

    B --> C[MilestoneLookupTool]
    B --> D[CatalogSearchTool]
    B --> E[ScopeCheckerTool]

    C --> B
    D --> B
    E --> B

    D --> F[(FAISS Index in data/faiss_index)]
    F --> G[data/catalog.json metadata]

    B --> H[Raw JSON-like Final Answer]
    H --> I[output_parser.py]
    I --> J[Pydantic Schema Validation ShoppingGuide]
    J --> K{add_arabic = true?}
    K -->|Yes| L[arabic_formatter.py via Groq]
    K -->|No| M[Return structured result]
    L --> M
    M --> N[CLI output / Streamlit UI / Evals]
```

---

## Prerequisites

- Python 3.10+ recommended
- `pip`
- Internet connection for:
  - Groq model calls
  - first-time HuggingFace model download (`all-MiniLM-L6-v2`)

## Video Walkthrough
- Loom: https://www.loom.com/share/d341d94f3abd45628fc953c53da6cdfd

---

## Track A Submission Artifacts

- `EVALS.md`: rubric, test set, scoring method, and eval summary
- `TRADEOFFS.md`: problem choice, architecture decisions, tradeoffs, and next steps
- Loom walkthrough: https://www.loom.com/share/d341d94f3abd45628fc953c53da6cdfd

---

## Local Setup

### 1) Clone and enter project

```bash
git clone <your-repo-url>
cd Daleel
```

### 2) Create and activate virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python -m venv .venv
source .venv/bin/activate
```

### 3) Install dependencies

```bash
pip install -r requirements.txt
```

### 4) Configure environment variables

Copy `.env.example` to `.env` and set your key:

```env
Groq_api_key=your_real_groq_api_key
```

> Note: current code uses `ChatGroq`, so Groq credentials are required.

### 5) Build local catalog + FAISS index

```bash
python data/generate_catalog.py
python data/build_index.py
```

(Equivalent Make target: `make setup`)

---

## How To Run

### Run from CLI

```bash
python -m agent.core "My baby is 6 months old and we are starting solids."
```

### Run Streamlit UI

```bash
streamlit run app/streamlit_app.py
```

### Run evaluations

Fast eval (no Arabic generation):
```bash
python evals/run_evals.py
```

Eval including Arabic pass:
```bash
python evals/run_evals.py --arabic
```

---

## Expected Output Format

The agent returns a `ShoppingGuide` structure with fields like:
- `query_en`
- `detected_stage`
- `age_months`
- `in_scope` / `out_of_scope_reason`
- `recommendations[]` with grounded catalog metadata and confidence

Validation is strict via `schemas/shopping_guide.py`; malformed outputs are surfaced as parse/validation errors.

---

## Common Issues

- **"Catalog not loaded"**  
  Run:
  ```bash
  python data/generate_catalog.py
  python data/build_index.py
  ```

- **Groq auth/model errors**  
  Verify `.env` key and ensure network access.

- **Slow first run**  
  First embedding/model downloads can take longer; subsequent runs are faster.

---

## Makefile Commands (Optional)

- `make install` -> install deps
- `make setup` -> generate catalog + build index
- `make run QUERY="..."` -> run CLI query
- `make ui` -> launch Streamlit
- `make eval` -> run evals
- `make eval-arabic` -> run evals with Arabic generation

---

## Notes

- The repository currently includes a `venv` directory in workspace files; this is not required for normal usage when you create your own `.venv`.
- If you want reproducible fresh setup, always rebuild the index locally using the setup steps above.

---

## Tooling Transparency

This project was built with AI-assisted workflows:

- Cursor/Codex agent workflow for implementation and refactors
- LLM-assisted prompt iteration and output-shape tuning
- manual code review for grounding, schema strictness, and uncertainty behavior

AI was used to accelerate development, but architecture and acceptance decisions were manually verified through eval design and code review.

## AI Usage Note

- Built using Cursor/Codex for implementation and refactors, with manual architecture and review decisions.
- Used Groq (`llama-3.3-70b-versatile`) for core reasoning and Arabic copy generation.
- Used AI assistance for prompt iteration, schema-shape tuning, and debugging loops.
- Overruled generated code when it reduced grounding, schema strictness, or uncertainty handling.
- All final behavior and deliverables were manually validated and documented.

## Time Log

- Discovery + scope selection: 50m
- Core agent + tools integration: 1h 45m
- Schema validation + Arabic pass: 55m
- Eval setup + test case design + runs: 1h 15m
- Docs (`README.md`, `EVALS.md`, `TRADEOFFS.md`) + packaging: 45m

Planned effort was ~5 hours. Actual effort was ~9-10 hours due to debugging and API quota/rerun constraints.
