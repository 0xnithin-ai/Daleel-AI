# TRADEOFFS

## Problem Selection

I chose a stage-aware shopping advisor because it is high-leverage for Mumzworld:

- maps directly to real parent shopping journeys
- requires multilingual output (English + Arabic)
- allows clear grounding and eval design
- is feasible to prototype end-to-end in ~5 hours

## Why This Architecture

The system uses a ReAct agent with 3 tools:

- `MilestoneLookupTool`: converts age/stage context into likely needs
- `CatalogSearchTool`: grounds recommendations in local catalog data
- `ScopeCheckerTool`: rejects out-of-scope queries safely

Then:

- output is parsed and validated against a strict Pydantic schema
- Arabic copy is generated in a second pass for fluency and separation of concerns

This was chosen over a single giant prompt because it improves control, traceability, and safety.

## Model Choices

- **Groq + `llama-3.3-70b-versatile`** for reasoning and Arabic pass
  - chosen for fast iteration and strong multilingual performance
- **`all-MiniLM-L6-v2` embeddings + FAISS**
  - chosen for simple local retrieval and fast setup

## Key Tradeoffs

- **Speed vs strictness**: added schema validation and guardrails (more complexity) for reliability
- **Native Arabic quality vs cost/latency**: added second Arabic pass to improve quality
- **Synthetic local catalog vs real production data**: easier prototyping, but limited realism
- **Tool-based grounding vs pure generation**: better factuality, but higher orchestration complexity

## Uncertainty Handling

Implemented as first-class behavior:

- out-of-scope inputs return `in_scope=false` with reason
- recommendations include confidence fields
- explicit `found_in_catalog` and `catalog_id` for grounding
- parser/validation errors are returned explicitly instead of silently hidden

## What I Cut (Scope)

To keep the prototype shippable in the assignment window, I intentionally did not add:

- human feedback loop / online learning
- personalized user profiles and long-term memory
- multi-turn clarifying question flow
- production monitoring dashboard and alerting
- retailer-scale catalog ingestion pipelines

## What I Would Build Next

If given another iteration:

1. stronger eval harness with regression gates in CI
2. budget-aware ranking and diversity constraints
3. richer out-of-scope taxonomy (medical/legal escalation classes)
4. better Arabic style control with localized personas and brand tone
5. analytics layer (query intents, refusal rates, conversion proxies)

## Tooling Transparency

Used AI-assisted coding workflows for implementation speed and iteration:

- Cursor/Codex agent workflow for code scaffolding, refactors, and debugging loops
- LLM-assisted prompt iteration for system prompts and formatting logic
- manual review and edits for architecture decisions, guardrails, and eval design

I overruled generated code when:

- it weakened schema strictness
- it reduced grounded behavior
- it added unclear complexity without measurable eval benefit

