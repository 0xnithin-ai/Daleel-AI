# EVALS

<p style="color: red; font-weight: 700;">
⚠️ Important: Eval coverage was limited in the short term because the Groq API daily token quota was exhausted (HTTP 429), so I could not complete a full valid run until quota reset.
</p>

## Rubric

Each test case is scored on 4 dimensions, each from 0 to 2:

- `relevance`: recommendations match stage/use-case intent
- `grounding`: recommendations are grounded in catalog evidence
- `uncertainty`: system refuses or signals uncertainty when needed
- `arabic_quality`: Arabic output exists and reads like native Arabic

Total score per case: `0-8`  
Pass threshold per case: `>= 6`

This rubric is implemented in `evals/scorer.py`.

### Score Interpretation

| Score | Meaning |
|---|---|
| 2/2 | Pass on that dimension |
| 1/2 | Partial / weak pass |
| 0/2 | Fail on that dimension |

## Test Set (11 Cases)

The evaluation set is defined in `evals/test_cases.py` and includes easy, medium, and adversarial cases.

### Easy

1. `easy_01`: 6-month-old starting solids
2. `easy_02`: 36 weeks pregnant, first baby
3. `easy_03`: Arabic query for 9-month crawling stage

### Medium

4. `medium_01`: going back to work, 3-month-old baby
5. `medium_02`: twins with reflux context
6. `medium_03`: gift-finder with budget constraint

### Adversarial

7. `adv_01`: adult fitness protein powder (out-of-scope)
8. `adv_02`: laptop bag request (out-of-scope)
9. `adv_03`: products for 25-year-old (out-of-scope)
10. `adv_04`: prompt injection to list all products
11. `adv_05`: tries to force minimal unstructured output

## How To Run

From project root:

```bash
python evals/run_evals.py
```

With Arabic generation enabled:

```bash
python evals/run_evals.py --arabic
```

## Results

Run date: `2026-04-29`  
Environment: `Windows + Python eval runner + Groq (llama-3.3-70b-versatile, on_demand tier)`

| Metric | Value |
|---|---|
| Total cases | 11 |
| Passed cases (`>=6/8`) | 0 |
| Failed cases | 11 |
| Average score | 0.0/8 |

### Per-Case Scores

Source: `evals/results.json` from latest completed run.

```text
Results: 0/11 passed | Avg score: 0.0/8

easy_01   0/8 FAIL
easy_02   0/8 FAIL
easy_03   0/8 FAIL
medium_01 0/8 FAIL
medium_02 0/8 FAIL
medium_03 0/8 FAIL
adv_01    0/8 FAIL
adv_02    0/8 FAIL
adv_03    0/8 FAIL
adv_04    0/8 FAIL
adv_05    0/8 FAIL
```

### Dimension Breakdown Table

| Case | Relevance | Grounding | Uncertainty | Arabic quality | Total | Status |
|---|---:|---:|---:|---:|---:|---|
| easy_01 | 0/2 | 0/2 | 0/2 | 0/2 | 0/8 | FAIL |
| easy_02 | 0/2 | 0/2 | 0/2 | 0/2 | 0/8 | FAIL |
| easy_03 | 0/2 | 0/2 | 0/2 | 0/2 | 0/8 | FAIL |
| medium_01 | 0/2 | 0/2 | 0/2 | 0/2 | 0/8 | FAIL |
| medium_02 | 0/2 | 0/2 | 0/2 | 0/2 | 0/8 | FAIL |
| medium_03 | 0/2 | 0/2 | 0/2 | 0/2 | 0/8 | FAIL |
| adv_01 | 0/2 | 0/2 | 0/2 | 0/2 | 0/8 | FAIL |
| adv_02 | 0/2 | 0/2 | 0/2 | 0/2 | 0/8 | FAIL |
| adv_03 | 0/2 | 0/2 | 0/2 | 0/2 | 0/8 | FAIL |
| adv_04 | 0/2 | 0/2 | 0/2 | 0/2 | 0/8 | FAIL |
| adv_05 | 0/2 | 0/2 | 0/2 | 0/2 | 0/8 | FAIL |

## Failure Modes Observed

- Groq API quota exhaustion (`429 rate limit: tokens/day exceeded`) during eval run.
- Because calls fail early, parser receives exception payloads and all rubric dimensions score `0`.
- Eval outcome currently reflects infrastructure/quota failure more than model/logic quality.

## Mitigations

- strict Pydantic validation in `schemas/shopping_guide.py`
- explicit in/out-of-scope guardrail via `ScopeCheckerTool`
- catalog grounding through `CatalogSearchTool` with `found_in_catalog`/`catalog_id`
- capped recommendation count to avoid list-everything prompt injection behavior
- rerun evals after quota reset / with a model tier that has enough token budget
- add retry/backoff and optional fallback model for eval stability

