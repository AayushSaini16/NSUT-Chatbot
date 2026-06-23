from fastapi import FastAPI
from pydantic import BaseModel

from rag_chat import answer_question

app = FastAPI()

class Query(BaseModel):
    question: str

@app.post("/chat")
def chat(query: Query):

    answer, sources = answer_question(
        query.question
    )

    return {
        "answer": answer,
        "sources": sources
    }