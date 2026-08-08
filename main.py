"""
main.py

Exposes the router as a REST API.

Run with:
    uvicorn main:app --reload

Then POST to http://127.0.0.1:8000/ask
    { "query": "What is the capital of France?" }
"""

from fastapi import FastAPI
from pydantic import BaseModel
from router import route_query

app = FastAPI(title="Smart LLM Router")


class AskRequest(BaseModel):
    query: str


class AskResponse(BaseModel):
    query: str
    classification: str
    model_used: str
    answer: str
    input_tokens: int
    output_tokens: int
    estimated_cost_usd: float
    latency_seconds: float


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    result = route_query(request.query)
    return AskResponse(**result.to_dict())


@app.get("/health")
def health():
    return {"status": "ok"}
