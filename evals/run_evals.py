# evals/run_evals.py

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv()

from agent.core import run_agent
from evals.test_cases import TEST_CASES
from evals.scorer import score_output


def run_all(add_arabic: bool = False) -> list[dict]:
    """
    Run all test cases and collect results.
    add_arabic=False skips the Arabic formatter to keep evals fast.
    """
    results = []

    for case in TEST_CASES:
        print("\n" + "-"*60)
        print(f">> {case['id']}: {case['input'][:70]}...")
        print(f"   Notes: {case['notes']}")

        try:
            output = run_agent(case["input"], add_arabic=add_arabic)
            parsed = output["result"]
        except Exception as e:
            parsed = {"parse_error": f"Agent raised exception: {e}"}

        score = score_output(parsed, case)
        passed = score["total"] >= 6

        status = "[PASS]" if passed else "[FAIL]"
        print(f"   Score: {score['total']}/8  {status}")
        for dim, val in score["dimensions"].items():
            print(f"     {dim:20s}: {val}/2")

        results.append({
            "id": case["id"],
            "input": case["input"],
            "score": score["total"],
            "max": 8,
            "dimensions": score["dimensions"],
            "passed": passed,
            "output_summary": (
                str(parsed.model_dump())[:300]
                if hasattr(parsed, "model_dump")
                else str(parsed)[:300]
            ),
        })

    # ── Summary ───────────────────────────────────────────────────────────────
    passed_count = sum(1 for r in results if r["passed"])
    total = len(results)
    avg_score = sum(r["score"] for r in results) / total if total else 0

    print("\n" + "="*60)
    print(f"  Results: {passed_count}/{total} passed  |  Avg score: {avg_score:.1f}/8")
    print("="*60 + "\n")

    # Save results
    out_path = Path(__file__).resolve().parent / "results.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"Results saved -> {out_path}")

    return results


if __name__ == "__main__":
    run_all(add_arabic="--arabic" in sys.argv)
