"""
chatbot.py — NLP intent classification + LangChain-powered chat with streaming.
"""

import re
from typing import AsyncGenerator
from openai import AsyncOpenAI

client = AsyncOpenAI()  # reads OPENAI_API_KEY from env

INTENT_PATTERNS = {
    "deal_status": [
        r"\b(status|stage|where is|progress|update)\b",
        r"\b(deal|opportunity|account)\b",
    ],
    "deal_report": [
        r"\b(report|summary|overview|total|count|how many|pipeline)\b",
        r"\b(week|month|quarter|ytd|this year)\b",
    ],
    "deal_alert": [
        r"\b(alert|warn|overdue|stuck|stale|no activity|follow.?up)\b",
    ],
    "product_recommendation": [
        r"\b(recommend|suggest|upsell|cross.?sell|what else|similar)\b",
        r"\b(product|solution|service|offering)\b",
    ],
    "general": [],
}

ENTITY_PATTERNS = {
    "company": r"\b([A-Z][a-zA-Z]+ (?:Inc|Corp|LLC|Ltd|Co|Technologies|Solutions|Group|Health))\b",
    "owner": r"\b(?:owned by|assigned to|rep is|rep)\s+([A-Z][a-z]+ [A-Z][a-z]+)\b",
    "stage": r"\b(prospect|qualified|proposal|negotiation|closed won|closed lost)\b",
    "amount": r"\$[\d,]+(?:k|K|m|M)?",
    "time_range": r"\b(this week|last week|this month|last month|this quarter|ytd|this year)\b",
}

SYSTEM_PROMPT = """You are Devonic, an intelligent AI assistant for sales and business development teams.
You help users track deals, generate pipeline reports, flag stale opportunities, and recommend products.

You have access to a deal pipeline with fields: id, company, stage, amount, owner, last_activity, products.
When users ask about deals, provide structured, concise answers.
For reports, include counts and totals. For recommendations, explain why each product fits.
Always be professional, data-driven, and brief. Use bullet points for lists.
If you lack specific deal data, explain what filters you would apply."""


def classify_intent(text: str) -> dict:
    """
    Rule-based intent classifier. Returns intent, confidence, and extracted entities.
    In production, replace with a fine-tuned classifier or LLM call.
    """
    text_lower = text.lower()
    scores = {}

    for intent, patterns in INTENT_PATTERNS.items():
        if not patterns:
            scores[intent] = 0.1
            continue
        matched = sum(1 for p in patterns if re.search(p, text_lower))
        scores[intent] = matched / len(patterns)

    best_intent = max(scores, key=scores.get)
    confidence = min(scores[best_intent] + 0.3, 0.99) if scores[best_intent] > 0 else 0.5
    if best_intent == "general" or confidence < 0.35:
        best_intent = "general"
        confidence = 0.5

    entities = {}
    for entity, pattern in ENTITY_PATTERNS.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            entities[entity] = match.group(0)

    return {"intent": best_intent, "confidence": round(confidence, 2), "entities": entities}


async def chat_stream(
    message: str,
    history: list[dict],
    intent_data: dict,
) -> AsyncGenerator[str, None]:
    """Stream LLM response tokens via OpenAI."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    for turn in history[-10:]:  # keep last 10 turns for context
        messages.append(turn)

    context_note = f"\n[Detected intent: {intent_data['intent']} | entities: {intent_data['entities']}]"
    messages.append({"role": "user", "content": message + context_note})

    stream = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        stream=True,
        temperature=0.3,
        max_tokens=600,
    )

    async for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta
