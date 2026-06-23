import json
import faiss
import numpy as np
import time

from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-base-en-v1.5"

# Startup timing
t0 = time.time()
model = SentenceTransformer(MODEL_NAME)
print("Model Load:", time.time() - t0)

t1 = time.time()
index = faiss.read_index("faiss_index.bin")
print("FAISS Load:", time.time() - t1)

t2 = time.time()
with open("metadata.json", encoding="utf-8") as f:
    metadata = json.load(f)
print("Metadata Load:", time.time() - t2)


def search(query, k=5):

    t1 = time.time()

    print("Starting embedding...")

    t = time.time()

    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    )

    print("Embedding completed in", time.time() - t, "seconds")

    print("Query Embedding:", time.time() - t1)

    t2 = time.time()

    scores, indices = index.search(
        np.array(query_embedding),
        k
    )

    print("FAISS Search:", time.time() - t2)

    results = []

    MIN_SCORE = 0.35

    for score, idx in zip(scores[0], indices[0]):

        if score < MIN_SCORE:
         continue

        results.append({
            "score": float(score),
            "url": metadata[idx]["source_url"],
            "text": metadata[idx]["text"][:1500]
        })

    return results


query = input("Query: ")

results = search(query)

for r in results:
    print("\n" + "=" * 80)
    print("Score:", r["score"])
    print("URL:", r["url"])
    print()
    print(r["text"])