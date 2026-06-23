import json
import faiss
import numpy as np

from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-base-en-v1.5"


def load_chunks(path="chunks.json"):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def create_embeddings(chunks):

    model = SentenceTransformer(MODEL_NAME)

    texts = [c["text"] for c in chunks]

    embeddings = model.encode(
        texts,
        batch_size=128,          # larger batch
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embeddings


def build_faiss_index(embeddings):

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    return index


def save_metadata(chunks, path="metadata.json"):

    with open(path, "w", encoding="utf-8") as f:
        json.dump(
            chunks,
            f,
            ensure_ascii=False,
            indent=2
        )


def main():

    print("Loading chunks...")
    chunks = load_chunks()

    print(f"Loaded {len(chunks)} chunks")

    print("Generating embeddings...")
    embeddings = create_embeddings(chunks)

    print("Building FAISS index...")
    index = build_faiss_index(embeddings)

    print("Saving index...")
    faiss.write_index(index, "faiss_index.bin")

    print("Saving metadata...")
    save_metadata(chunks)

    print()
    print("Done!")
    print(f"Indexed {len(chunks)} chunks")


if __name__ == "__main__":
    main()


