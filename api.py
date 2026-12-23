from fastapi import FastAPI
from pydantic import BaseModel
from app import index_folder, answer_question

app = FastAPI(title="Nairobi County SBP RAG Assistant")


class QueryRequest(BaseModel):
    question: str
    top_k: int = 3


@app.on_event("startup")
def startup_event():
    index_folder()


@app.post("/ask")
def ask_sbp(req: QueryRequest):
    return {
        "question": req.question,
        "answer": answer_question(req.question, top_k=req.top_k),
    }
