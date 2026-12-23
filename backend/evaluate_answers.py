"""Run beside evaluate_retrieval.py and rag_chat.py. Does not change the index."""

import json
import re
from pathlib import Path
from statistics import mean, median
from time import perf_counter

from evaluate_retrieval import NEW

# Simple evidence checks for the same ten questions. Review the complete text too.
FACTS = {
    29: (
        "25 September 2023",
        r"\b(25(?:th)? sep(?:t(?:ember)?)? 2023|sep(?:t(?:ember)?)? 25 2023|25 0?9 2023|2023 0?9 25)\b",
    ),
    6207: ("University rank 100, engineering rank 57", r"\b100(?:th)?\b"),
    5511: (
        "IIT Delhi",
        r"\b(iit|indian institute of technology(?: iit)?) (new )?delhi\b",
    ),
    3725: ("NSUT", r"\b(nsut|netaji subhas university of technology)\b"),
    3626: ("Up to 276 per boys' hostel", r"\b276\b"),
    3628: (
        "Yes, personal delivery costs extra",
        r"\b(yes|on payment|paid|for a fee|extra charge|additional cost|pay extra)\b",
    ),
    6360: ("JAC Delhi", r"\b(jac|joint admission counse[l]+ing(?: jac)?) delhi\b"),
    61: ("1983", r"\b1983\b"),
    3655: ("Dwarka Mor", r"\bdwarka mo[rd]e?\b"),
    5513: ("Notch and multi-notch filtering", r"\bmulti ?notch\b"),
}


def matches(idx, answer):
    text = re.sub(r"[^a-z0-9]+", " ", answer.lower()).strip()
    if idx == 3628 and re.search(r"\b(no|not|free|without)\b", text):
        return False
    if idx == 5513 and not re.search(r"\bnotch\b", re.sub(r"multi ?notch", "", text)):
        return False
    return bool(re.search(FACTS[idx][1], text))


def main():
    import rag_chat as bot

    start = perf_counter()
    bot.load_generator()  # Keep the tested Qwen-first loading order.
    engine = bot.load_retriever()
    print(f"Startup: {perf_counter()-start:.2f} s")
    cases = []
    for question, idx, anchor in NEW:
        row = engine.rows[idx]
        if anchor.casefold() not in " ".join(row["text"].split()).casefold():
            raise ValueError(f"Reference #{idx} has changed. Review before scoring.")
        cases.append((question, idx, row["source_url"]))
    output = []
    for question, idx, url in cases:
        start = perf_counter()
        answer, sources = bot.answer_question(question)
        seconds = perf_counter() - start
        fact, source = matches(idx, answer), url.strip() in [s.strip() for s in sources]
        output.append(
            dict(
                question=question,
                target=idx,
                expected=FACTS[idx][0],
                answer=answer,
                sources=sources,
                expected_url=url,
                fact_match=fact,
                source_present=source,
                seconds=round(seconds, 3),
            )
        )
        print(f"\n{question}\nExpected: {FACTS[idx][0]}\nActual: {answer}")
        print(f"Fact match: {fact} | Reference URL present: {source} | {seconds:.2f} s")
    n = len(output)
    print(f"\nExpected fact matched: {sum(x['fact_match'] for x in output)}/{n}")
    print(f"Reference URL present: {sum(x['source_present'] for x in output)}/{n}")
    times = [x["seconds"] for x in output]
    print(
        f"Mean: {mean(times):.2f} s | Median: {median(times):.2f} s (startup excluded)"
    )
    print(
        "Review all answers for omissions and contradictions. Matches are preliminary."
    )
    path = Path(__file__).with_name("answer_eval_results.json")
    path.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Saved", path.name)


if __name__ == "__main__":
    main()
