"""Local stateless API. Start from backend with python -m uvicorn app:app --port 8000."""

from contextlib import asynccontextmanager
import logging
from threading import BoundedSemaphore

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, StrictStr
import rag_chat as bot

log = logging.getLogger("uvicorn.error")
slot = BoundedSemaphore(1)


@asynccontextmanager
async def lifespan(app):
    # Load once, Qwen first, before accepting traffic.
    bot.load_generator()
    bot.load_retriever()
    yield


app = FastAPI(title="NSUT Chatbot", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class Query(BaseModel):
    question: StrictStr


class Reply(BaseModel):
    answer: str
    sources: list[str]


@app.get("/health")
def health():
    return {"status": "ready"}


@app.post("/chat", response_model=Reply)
def chat(query: Query):
    question = query.question.strip()
    if not 1 <= len(question) <= 1000:
        raise HTTPException(422, "Please enter a question of 1 to 1,000 characters.")
    if not slot.acquire(blocking=False):
        raise HTTPException(503, "The chatbot is busy. Please retry in a few seconds.")
    try:
        answer, sources = bot.answer_question(question)
        return Reply(answer=answer, sources=list(dict.fromkeys(sources)))
    except Exception as exc:
        log.exception("Chat generation failed")
        raise HTTPException(
            500, "Unable to answer. Check the backend terminal."
        ) from exc
    finally:
        slot.release()
