"""NSUT retrieval. Place next to metadata_v2.json and faiss_index_v2.bin.
Run python retriever.py --check to compare with reranked_results.json.
Run python retriever.py for interactive search. No generation model required.
"""

import argparse
import os
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

ROOT = Path(os.getenv("NSUT_DATA_DIR", Path(__file__).resolve().parent))
EMBEDDER = "BAAI/bge-m3"
RERANKER = "cross-encoder/ms-marco-MiniLM-L-6-v2"
STOP = set(
    "a an the is are was who what how at of in for to and i can get tell me about nsut".split()
)


def tokenize(text):
    text = text.casefold()
    # Keep initials and degree names consistent across punctuation styles.
    text = re.sub(r"(?<=\w)\.(?=\w)", "", text)
    terms = re.findall(r"[^\W_]+", text)
    aliases = {
        "scholarships": "scholarship",
        "hostels": "hostel",
        "admissions": "admission",
        "chancellors": "chancellor",
    }
    return [aliases.get(t, t) for t in terms if t not in STOP]


class BM25Search:
    def __init__(self, rows, k1=1.5, b=0.75):
        self.rows = rows
        self.k1 = k1
        self.postings = defaultdict(list)
        lengths = []
        for idx, row in enumerate(rows):
            tokens = tokenize(row["embedding_text"])
            lengths.append(len(tokens))
            for term, count in Counter(tokens).items():
                self.postings[term].append((idx, count))
        n = len(rows)
        avg = sum(lengths) / max(n, 1) or 1
        self.norm = [k1 * (1 - b + b * length / avg) for length in lengths]
        self.idf = {
            term: math.log1p((n - len(hits) + 0.5) / (len(hits) + 0.5))
            for term, hits in self.postings.items()
        }

    def search(self, query, k=5):
        scores = defaultdict(float)
        for term in dict.fromkeys(tokenize(query)):
            for idx, count in self.postings.get(term, ()):
                scores[idx] += (
                    self.idf[term] * count * (self.k1 + 1) / (count + self.norm[idx])
                )
        ranked = sorted(scores, key=lambda i: (-scores[i], i))
        results = []
        for idx in ranked[: max(0, k)]:
            row = self.rows[idx]
            results.append(
                dict(
                    index=idx,
                    score=scores[idx],
                    title=row["title"],
                    url=row["source_url"],
                    source_type=row["source_type"],
                    chunk_number=row["chunk_number"],
                    text=row["text"],
                )
            )
        return results


def fuse(dense, bm25, constant=60):
    # Use chunk IDs, since several passages can share the same URL.
    merged = {}
    for method, hits in (("dense", dense), ("bm25", bm25)):
        for rank, hit in enumerate(hits, 1):
            idx = hit["index"]
            if idx not in merged:
                merged[idx] = {k: v for k, v in hit.items() if k != "score"}
                merged[idx].update(score=0.0, dense_rank=None, bm25_rank=None)
            item = merged[idx]
            if (item["text"], item["url"]) != (hit["text"], hit["url"]):
                raise ValueError(
                    "Mismatched metadata. Re-run both searches on the same index."
                )
            if item[method + "_rank"] is not None:
                raise ValueError("Repeated chunk index in one ranking")
            item[method + "_rank"] = rank
            item[method + "_score"] = hit["score"]
            item["score"] += 1 / (constant + rank)
    # Stable sort gives semantic search priority on exact ties.
    return sorted(merged.values(), key=lambda hit: -hit["score"])


def passage(hit, question):
    title, body = hit["title"].strip(), hit["text"].strip()
    text = body if body.casefold().startswith(title.casefold()) else title + "\n" + body

    # Expand campus shorthand only for VC queries. Keep the source untouched.
    if re.search(r"\b(?:vice[- ]chancellors?|vcs?)\b", question, re.I):
        text = re.sub(r"\bVC(?:['’]s|s)\b", "Vice Chancellors (VCs)", text)
        text = re.sub(r"\bVC\b", "Vice Chancellor (VC)", text)
    return text


def rank_candidates(query, candidates, predict):
    """Score the whole union. Keep RRF order for equal cross-encoder scores."""
    if not candidates:
        return []
    pairs = [(query, passage(hit, query)) for hit in candidates]
    scores = [float(s) for s in predict(pairs)]
    if len(scores) != len(candidates) or not all(map(math.isfinite, scores)):
        raise ValueError("Expected a finite score for each candidate")
    ranked = []
    for rank, (hit, score) in enumerate(zip(candidates, scores), 1):
        row = dict(hit, rrf_rank=rank, rerank_score=score)
        row["rrf_score"] = row.pop("score")
        ranked.append(row)
    ranked.sort(key=lambda hit: -hit["rerank_score"])
    for rank, hit in enumerate(ranked, 1):
        hit["rerank_rank"] = rank
    return ranked


class Retriever:
    """Instantiate once and reuse across questions."""

    def __init__(self, directory=ROOT, device=None):
        import faiss
        from sentence_transformers import CrossEncoder, SentenceTransformer

        directory = Path(directory)
        self.rows = json.loads(
            (directory / "metadata_v2.json").read_text(encoding="utf-8-sig")
        )
        self.index = faiss.read_index(str(directory / "faiss_index_v2.bin"))
        if not self.rows or self.index.ntotal != len(self.rows):
            raise ValueError("Use the matching nonempty v2 index and metadata.")
        if self.index.metric_type != faiss.METRIC_INNER_PRODUCT:
            raise ValueError("Expected an inner-product FAISS index.")
        self.encoder = SentenceTransformer(EMBEDDER, device=device)
        if self.encoder.get_embedding_dimension() != self.index.d:
            raise ValueError("BGE-M3 dimension differs from the index.")
        self.keyword = BM25Search(self.rows)
        self.reranker = CrossEncoder(RERANKER, device=device)

    def dense_search(self, query, k):
        import numpy as np

        vector = self.encoder.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        scores, ids = self.index.search(
            np.ascontiguousarray(vector, dtype=np.float32), min(k, len(self.rows))
        )
        hits = []
        for idx, score in zip(ids[0], scores[0]):
            if not 0 <= idx < len(self.rows) or not math.isfinite(score):
                continue
            row = self.rows[int(idx)]
            hits.append(
                dict(
                    index=int(idx),
                    score=float(score),
                    title=row["title"],
                    url=row["source_url"],
                    source_type=row["source_type"],
                    chunk_number=row["chunk_number"],
                    text=row["text"],
                )
            )
        return hits

    def search(self, question, top_k=5, candidate_k=15):
        """Return ranked evidence. Relevance alone cannot establish freshness or answerability."""
        query = question.strip()
        if not query or top_k <= 0 or candidate_k <= 0:
            return []
        dense = self.dense_search(query, candidate_k)
        sparse = self.keyword.search(query, candidate_k)
        candidates = fuse(dense, sparse)

        def predict(pairs):
            return self.reranker.predict(pairs, batch_size=16, show_progress_bar=False)

        return rank_candidates(query, candidates, predict)[:top_k]

    def retrieve(self, question, top_k=5):
        """Return (context, sources) for the existing chat interface."""
        blocks, urls, seen = [], [], set()
        for hit in self.search(question, top_k):
            key = " ".join(hit["text"].split())
            if not key or key in seen:
                continue
            seen.add(key)
            blocks.append(f"{hit['title']}\n{hit['text']}")
            if hit["url"] and hit["url"] not in urls:
                urls.append(hit["url"])
        return "\n\n".join(blocks), urls


def check(engine):
    cases = json.loads((ROOT / "reranked_results.json").read_text(encoding="utf-8-sig"))
    if not cases:
        raise ValueError("No saved cases to compare.")
    passed = 0
    for case in cases:
        expected = [r["index"] for r in case["results"][:5]]
        actual = [r["index"] for r in engine.search(case["question"])]
        passed += actual == expected
        print("PASS" if actual == expected else "DIFF", case["question"], actual)
        if actual != expected:
            print("  Saved order:", expected)
    print(
        f"Same top-five order: {passed}/{len(cases)}. This checks reproducibility only."
    )
    return passed == len(cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    engine = Retriever()
    if args.check:
        raise SystemExit(0 if check(engine) else 1)
    while True:
        question = input("\nQuestion (exit to quit): ").strip()
        if question.lower() == "exit":
            break
        if not question:
            continue
        start = perf_counter()
        results = engine.search(question)
        print(f"Retrieval: {(perf_counter() - start) * 1000:.1f} ms")
        for hit in results:
            print(
                f"{hit['rerank_rank']}. #{hit['index']} {hit['title']} "
                f"(RRF rank {hit['rrf_rank']}, score {hit['rerank_score']:.4f})"
            )
            print(hit["text"][:200], hit["url"], sep="\n")
