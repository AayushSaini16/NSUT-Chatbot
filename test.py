from sentence_transformers import SentenceTransformer
import time

model = SentenceTransformer("all-MiniLM-L6-v2")

t = time.time()

embedding = model.encode("hello world")

print("Done:", time.time() - t)
print(embedding.shape)