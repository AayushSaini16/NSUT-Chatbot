import json
import faiss
import numpy as np
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from sentence_transformers import SentenceTransformer

from sentence_transformers import CrossEncoder

reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

MODEL_NAME = "BAAI/bge-m3"

# Load once
model = SentenceTransformer(MODEL_NAME)

index = faiss.read_index("faiss_index.bin")

with open("metadata.json", encoding="utf-8") as f:
    metadata = json.load(f)



MODEL_PATH = r"C:\Users\saini\OneDrive\Desktop\NSUT Chatbot\Qwen2.5-7B"

print("Loading  model...")

print("CUDA Available:", torch.cuda.is_available())

if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
else:
    print("Running on CPU")

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_PATH,
    trust_remote_code=True
)

llm = AutoModelForCausalLM.from_pretrained(
    MODEL_PATH,
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    device_map="auto",
    trust_remote_code=True
)

print("Model loaded successfully!")

def retrieve(query, k=15):

    query_embedding = model.encode(
        [query],
        normalize_embeddings=True
    )

    scores, indices = index.search(
        np.array(query_embedding),
        k
    )

    candidates = []

    for score, idx in zip(scores[0], indices[0]):

        if score < 0.25:
            continue

        candidates.append({
            "score": float(score),
            "idx": int(idx),
            "text": metadata[idx]["text"],
            "url": metadata[idx]["source_url"]
        })

    if not candidates:
        return "", []

    # Cross-encoder reranking
    pairs = [
        (query, c["text"][:1000])
        for c in candidates
    ]

    rerank_scores = reranker.predict(pairs)

    for c, rscore in zip(candidates, rerank_scores):
        c["rerank_score"] = float(rscore)

    candidates.sort(
        key=lambda x: x["rerank_score"],
        reverse=True
    )

    # Keep top 3 after reranking
    top_candidates = candidates[:5]

    context = "\n\n".join(
        c["text"] for c in top_candidates
    )

    sources = [
        c["url"] for c in top_candidates
    ]

    return context, sources


def answer_question(query):

    context, sources = retrieve(query)

    prompt = f"""
    You are the official NSUT Question-Answering Assistant.

    Answer the question using only the provided context.

        Rules:
    1. Use only the provided context.
    2. Prioritize the most relevant information.
    3. Give a direct, accurate, and complete answer.
    4. Combine relevant facts from multiple context passages when necessary.
    5. Use bullet points for lists.
    6. Do not make assumptions or invent information.
    7. Do not explain your reasoning.
    8. Do not mention the context, documents, sources, or retrieval process.
    9. Avoid repeating information.
    10. If only part of the answer is available, provide the available information.
    11. If the answer is not present in the context, reply exactly:
        "I could not find this information in the NSUT knowledge base."

    Context:
    {context}

    Question:
    {query}

    Answer:
    """

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=4096
    )

    inputs = {k: v.to(llm.device) for k, v in inputs.items()}

    with torch.inference_mode():
        outputs = llm.generate(
            **inputs,
            max_new_tokens=200,
            temperature=0.1,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id
        )


    generated_tokens = outputs[0][inputs["input_ids"].shape[1]:]

    answer = tokenizer.decode(
        generated_tokens,
        skip_special_tokens=True
    )

    return answer.strip(), sources

if __name__ == "__main__":
    while True:

        query = input("\nQuestion: ")

        if query.lower() == "exit":
            break

        answer, sources = answer_question(query)

        print("\nAnswer:")
        print(answer)

        print("\nSources:")
        for url in sources:
            print(url)


