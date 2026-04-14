"""
Devonic — NLP Deal-Tracking Chatbot
FastAPI backend: chat endpoint, deal CRUD, recommendation engine.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
import json

from chatbot import chat_stream, classify_intent
from deals import router as deals_router
from recommender import recommend_products

app = FastAPI(title="Devonic NLP Chatbot", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(deals_router, prefix="/deals", tags=["deals"])


class ChatRequest(BaseModel):
    message: str
    conversation_history: list[dict] = []
    user_id: Optional[str] = "default"


class IntentResponse(BaseModel):
    intent: str
    confidence: float
    entities: dict


@app.get("/health")
def health():
    return {"status": "ok", "service": "devonic-chatbot"}


@app.post("/chat")
async def chat(req: ChatRequest):
    """Stream chat response with intent classification."""
    intent_data = classify_intent(req.message)

    async def event_stream():
        yield f"data: {json.dumps({'type': 'intent', 'data': intent_data})}\n\n"
        async for chunk in chat_stream(req.message, req.conversation_history, intent_data):
            yield f"data: {json.dumps({'type': 'text', 'data': chunk})}\n\n"
        if intent_data["intent"] == "product_recommendation":
            recs = recommend_products(intent_data.get("entities", {}))
            yield f"data: {json.dumps({'type': 'recommendations', 'data': recs})}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.post("/intent")
def get_intent(req: ChatRequest) -> IntentResponse:
    """Classify user intent without running full chat."""
    result = classify_intent(req.message)
    return IntentResponse(**result)
