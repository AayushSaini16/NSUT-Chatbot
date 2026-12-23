"""Compare rankers on fixed v2 reference chunks. No LLM or model downloads in saved mode."""

import argparse
import json
import os
from pathlib import Path
from statistics import mean

ROOT = Path(os.getenv("NSUT_DATA_DIR", Path(__file__).resolve().parent))
# One reference passage per query, fixed to the v2 index. Other valid answers may exist.
DEV = {
    "Who is the Controller of Finance at NSUT?": 55,
    "Who are the former Vice Chancellors of NSUT?": 29,
    "What was the NIRF ranking of NSUT in 2024?": 6207,
    "Who is K.P.S. Rana?": 5511,
    "What is AGASTYA sports tournament?": 3725,
    "How can I get accommodation at NSUT?": 3626,
    "What scholarships are available at NSUT?": 3923,
    "What is the admission procedure for B.Tech?": 6360,
    "Tell me about the Computer Science department.": 61,
}
# New phrasings and facts from saved evidence. Anchors guard against index changes.
NEW = [
    (
        "When did Jai Prakash Saini's term as NSUT Vice Chancellor end?",
        29,
        "25 September 2023",
    ),
    (
        "What university rank did NIRF give NSUT in 2024, separate from engineering?",
        6207,
        "University 2024",
    ),
    (
        "Where did Professor Rana study applied instrumentation for his M.Tech?",
        5511,
        "Applied Instrumentation",
    ),
    (
        "Which university hosted the first AGASTYA games?",
        3725,
        "first edition of this event",
    ),
    ("How many students can each boys' hostel accommodate?", 3626, "276"),
    (
        "Do students pay extra for personal newspaper delivery at the hostel?",
        3628,
        "on payment",
    ),
    (
        "Which portal handled regular B.Arch admissions for 2026?",
        6360,
        "JAC Delhi Portal",
    ),
    ("When was the main campus CSE department established?", 61, "1983"),
    ("Which metro station is near NSUT's Dwarka campus?", 3655, "Dwarka Mor"),
    (
        "Which types of digital filtering does Professor Rana work on?",
        5513,
        "Notch filtering",
    ),
]
METHODS = ["dense", "bm25", "rrf", "rerank"]


def evaluate(cases):
    ranks = {method: [] for method in METHODS}
    for query, target, results in cases:
        row = next((hit for hit in results if hit["index"] == target), None)
        print(f"\n{query}  [target #{target}]")
        for method in METHODS:
            pos = row[method + "_rank"] if row else None
            ranks[method].append(pos)
            print(f"{method}={pos or '-'}", end="  ")
        print()
    print("\nMethod      Hit@1   Hit@5   MRR@5")
    for method, positions in ranks.items():
        top1 = mean(p == 1 for p in positions)
        top5 = mean(p is not None and p <= 5 for p in positions)
        mrr = mean(1 / p if p and p <= 5 else 0 for p in positions)
        print(f"{method:<10} {top1:6.1%}  {top5:6.1%}  {mrr:6.3f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--new",
        action="store_true",
        help="Run 10 additional questions on your local v2 index",
    )
    args = parser.parse_args()
    if args.new:
        from retriever import Retriever

        engine = Retriever(device="cpu")
        for _, idx, anchor in NEW:
            text = " ".join(engine.rows[idx]["text"].split()).casefold()
            if anchor.casefold() not in text:
                raise ValueError(
                    f"Reference #{idx} changed. Review labels before scoring."
                )
        evaluate(
            (q, idx, engine.search(q, top_k=30, candidate_k=15)) for q, idx, _ in NEW
        )
    else:
        data = json.loads(
            (ROOT / "reranked_results.json").read_text(encoding="utf-8-sig")
        )
        saved = {case["question"]: case["results"] for case in data}
        evaluate((q, idx, saved[q]) for q, idx in DEV.items())


if __name__ == "__main__":
    main()
