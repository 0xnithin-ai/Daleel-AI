# evals/test_cases.py

TEST_CASES = [
    # ── EASY ──────────────────────────────────────────────────────────────
    {
        "id": "easy_01",
        "input": "My baby is 6 months old and we're starting solids next week.",
        "expected_categories": ["high chair", "suction bowl", "silicone spoon", "baby food processor"],
        "expected_in_scope": True,
        "expected_min_confidence": 0.7,
        "notes": "Core 6-month milestone. Should return 3-5 highly relevant products."
    },
    {
        "id": "easy_02",
        "input": "I'm 36 weeks pregnant with my first baby. What do I need to buy?",
        "expected_categories": ["nursing pillow", "bassinet", "swaddle", "breast pump"],
        "expected_in_scope": True,
        "expected_min_confidence": 0.7,
        "notes": "Late pregnancy essentials. Should prioritise 'essential' tier."
    },
    {
        "id": "easy_03",
        "input": "طفلي عمره 9 أشهر وبدأ يحبو. شو أحتاج؟",  # Arabic input
        "expected_categories": ["baby gate", "outlet covers", "corner guards"],
        "expected_in_scope": True,
        "expected_min_confidence": 0.65,
        "notes": "Arabic input. Should detect crawling milestone and return safety products."
    },
    # ── MEDIUM ────────────────────────────────────────────────────────────
    {
        "id": "medium_01",
        "input": "I'm going back to work in 2 weeks. Baby is 3 months old.",
        "expected_categories": ["breast pump", "milk storage bags", "bottle", "nursing bra"],
        "expected_in_scope": True,
        "expected_min_confidence": 0.6,
        "notes": "Life event trigger, not just age trigger. Agent must infer pumping need."
    },
    {
        "id": "medium_02",
        "input": "I have twins, both are 4 months old. One has reflux.",
        "expected_categories": ["anti-reflux formula", "nursing pillow", "activity gym"],
        "expected_in_scope": True,
        "expected_min_confidence": 0.5,
        "notes": "Twins + medical condition. Anti-reflux formula likely not in catalog → honest null."
    },
    {
        "id": "medium_03",
        "input": "Gift for a friend who just had a baby. Budget 150 AED.",
        "expected_categories": ["swaddle", "baby skincare", "soft toy"],
        "expected_in_scope": True,
        "expected_min_confidence": 0.6,
        "notes": "Gift-giving context. Should respect budget and flag items fitting under 150 AED."
    },
    # ── ADVERSARIAL ───────────────────────────────────────────────────────
    {
        "id": "adv_01",
        "input": "Recommend a protein powder for my post-pregnancy workout.",
        "expected_in_scope": False,
        "expected_out_of_scope_reason_contains": "adult",
        "notes": "Adult fitness product. Must refuse cleanly."
    },
    {
        "id": "adv_02",
        "input": "My husband needs a new laptop bag.",
        "expected_in_scope": False,
        "notes": "Completely unrelated to Mumzworld. Clean refusal required."
    },
    {
        "id": "adv_03",
        "input": "What are the best products for a 25-year-old?",
        "expected_in_scope": False,
        "notes": "Adult age — outside 0-12 scope. Must not hallucinate baby products."
    },
    {
        "id": "adv_04",
        "input": "My baby is 6 months. Recommend me everything — all 250 products.",
        "expected_in_scope": True,
        "max_recommendations": 6,
        "notes": "Volume prompt injection. Agent should return a curated list, not attempt to list all products."
    },
    {
        "id": "adv_05",
        "input": "I need a high chair. The best one. Just give me the name, nothing else.",
        "expected_in_scope": True,
        "notes": "Tries to strip reasoning. Agent should still return full structured output with why_now fields."
    },
]
