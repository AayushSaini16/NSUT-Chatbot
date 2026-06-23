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

MODEL_NAME = "BAAI/bge-base-en-v1.5"

# Load once
model = SentenceTransformer(MODEL_NAME)

index = faiss.read_index("faiss_index.bin")

with open("metadata.json", encoding="utf-8") as f:
    metadata = json.load(f)



MODEL_PATH = r"C:\Users\saini\OneDrive\Desktop\NSUT Chatbot\Qwen2.5-7B"

print("Loading Qwen model...")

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

print("Qwen loaded successfully!")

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
    top_candidates = candidates[:3]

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
You are the official NSUT assistant.

Rules:
1. Answer in 1-3 sentences.
2. Be concise and direct.
3. Use only the provided context.
4. If information is not found, reply exactly:
   I could not find this information in the NSUT knowledge base.
5. Do not explain your reasoning.
6. Do not repeat the question.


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
            max_new_tokens=100,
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


