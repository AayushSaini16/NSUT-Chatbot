import json
import uuid

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    chunks = []

    start = 0

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


def build_chunks(
    kb_path="knowledge_base.json",
    output_path="chunks.json"
):
    with open(kb_path, "r", encoding="utf-8") as f:
        docs = json.load(f)

    all_chunks = []

    for doc in docs:

        text_chunks = chunk_text(doc["text"])

        for idx, chunk in enumerate(text_chunks):

            all_chunks.append({
                "chunk_id": str(uuid.uuid4()),
                "document_id": doc["id"],
                "chunk_number": idx,
                "source_url": doc["source_url"],
                "source_type": doc["source_type"],
                "title": doc["title"],
                "text": chunk
            })

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            all_chunks,
            f,
            indent=2,
            ensure_ascii=False
        )

    print(f"Created {len(all_chunks)} chunks")


if __name__ == "__main__":
    build_chunks()