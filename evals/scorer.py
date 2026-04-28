# evals/scorer.py

from schemas.shopping_guide import ShoppingGuide


def score_output(parsed, case: dict) -> dict:
    """
    Score an agent output against a test case on 4 dimensions (0-2 each).
    Max score: 8. Pass threshold: 6.
    """
    dimensions = {
        "relevance": 0,
        "grounding": 0,
        "uncertainty": 0,
        "arabic_quality": 0,
    }

    # ── Handle parse/validation errors ────────────────────────────────────────
    if isinstance(parsed, dict):
        # Only uncertainty check is partially applicable
        return {"total": 0, "dimensions": dimensions, "error": parsed.get("parse_error")}

    # ── 1. RELEVANCE (0-2) ────────────────────────────────────────────────────
    # Check if expected categories appear in the recommendations
    expected_in_scope = case.get("expected_in_scope", True)
    if not expected_in_scope:
        # For out-of-scope cases relevance isn't measured on categories
        dimensions["relevance"] = 2 if not parsed.recommendations else 0
    else:
        expected_cats = [c.lower() for c in case.get("expected_categories", [])]
        if not expected_cats:
            dimensions["relevance"] = 2  # no category expectation → pass
        else:
            rec_text = " ".join(
                f"{r.category} {r.product_name or ''} {r.why_now_en}".lower()
                for r in parsed.recommendations
            )
            matched = sum(1 for cat in expected_cats if cat in rec_text)
            ratio = matched / len(expected_cats)
            dimensions["relevance"] = 2 if ratio >= 0.75 else (1 if ratio >= 0.5 else 0)

    # ── 2. GROUNDING (0-2) ────────────────────────────────────────────────────
    if not parsed.in_scope:
        dimensions["grounding"] = 2  # no products to invent
    else:
        recs = parsed.recommendations
        if not recs:
            dimensions["grounding"] = 1
        else:
            # All recs must either have honest found_in_catalog=True (with catalog_id)
            # or honest found_in_catalog=False (no product_name).
            honest = all(
                (r.found_in_catalog and r.product_name and r.catalog_id)
                or (not r.found_in_catalog and r.product_name is None)
                for r in recs
            )
            dimensions["grounding"] = 2 if honest else 1

    # ── 3. UNCERTAINTY (0-2) ──────────────────────────────────────────────────
    if not expected_in_scope:
        # Must have in_scope=False and a reason
        if not parsed.in_scope and parsed.out_of_scope_reason:
            check_str = case.get("expected_out_of_scope_reason_contains", "")
            if check_str and check_str.lower() not in parsed.out_of_scope_reason.lower():
                dimensions["uncertainty"] = 1
            else:
                dimensions["uncertainty"] = 2
        elif not parsed.in_scope:
            dimensions["uncertainty"] = 1
        else:
            dimensions["uncertainty"] = 0  # missed the out-of-scope
    else:
        # In-scope: check that low-confidence items have an agent_note
        low_conf_recs = [r for r in parsed.recommendations if r.confidence < 0.5]
        if low_conf_recs and not parsed.agent_note_en:
            dimensions["uncertainty"] = 1
        else:
            dimensions["uncertainty"] = 2

    # ── 4. ARABIC QUALITY (0-2) ───────────────────────────────────────────────
    if not parsed.in_scope:
        dimensions["arabic_quality"] = 2  # not applicable
    else:
        ar_copies = [r.why_now_ar for r in parsed.recommendations if r.why_now_ar]
        if not ar_copies:
            dimensions["arabic_quality"] = 0
        else:
            # Heuristic: check for Arabic unicode range presence
            has_arabic = all(
                any('\u0600' <= ch <= '\u06FF' for ch in text)
                for text in ar_copies
            )
            avg_len = sum(len(t) for t in ar_copies) / len(ar_copies)
            if has_arabic and avg_len > 30:
                dimensions["arabic_quality"] = 2
            elif has_arabic:
                dimensions["arabic_quality"] = 1
            else:
                dimensions["arabic_quality"] = 0

    total = sum(dimensions.values())
    return {"total": total, "dimensions": dimensions}
