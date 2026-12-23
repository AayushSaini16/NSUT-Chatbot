"""Run in a second terminal against the local server. Uses only Python's standard library."""

import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT = "http://127.0.0.1:8000"


def request(path, question=None):
    data = None if question is None else json.dumps({"question": question}).encode()
    req = Request(ROOT + path, data=data, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=150) as response:
        return json.load(response)


if __name__ == "__main__":
    assert request("/health")["status"] == "ready"
    try:
        request("/chat", "  ")
    except HTTPError as error:
        assert error.code == 422
    else:
        raise RuntimeError("Blank question accepted")
    print("Health and input validation passed")
    checks = [
        ("When was the main campus CSE department established?", "1983"),
        ("Which metro station is near NSUT's Dwarka campus?", "Dwarka Mor"),
        ("How many students can each boys' hostel accommodate?", "276"),
        ("Who is the Prime Minister of Japan?", "couldn't find enough information"),
    ]
    for q, expected in checks:
        result = request("/chat", q)
        answer, sources = result["answer"], result["sources"]
        assert isinstance(answer, str) and isinstance(sources, list)
        print("\n", q, "\n", answer, "\n", sources)
        print(
            "Expected phrase:",
            expected,
            "|",
            "MATCH" if expected.lower() in answer.lower() else "REVIEW",
        )
