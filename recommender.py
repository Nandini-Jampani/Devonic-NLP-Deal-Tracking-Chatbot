"""
recommender.py — Rule-based product recommendation engine.
In production, replace scoring with a trained collaborative-filtering model.
"""

PRODUCT_CATALOG = [
    {
        "id": "crm-pro",
        "name": "CRM Pro",
        "description": "Full-featured CRM with pipeline automation and reporting.",
        "best_for": ["Prospect", "Qualified"],
        "tags": ["sales", "automation", "pipeline"],
        "price_usd": 99,
    },
    {
        "id": "analytics-suite",
        "name": "Analytics Suite",
        "description": "Real-time dashboards and KPI tracking for revenue teams.",
        "best_for": ["Negotiation", "Closed Won"],
        "tags": ["analytics", "reporting", "dashboard"],
        "price_usd": 149,
    },
    {
        "id": "data-connector",
        "name": "Data Connector",
        "description": "ETL pipelines to sync CRM data with your data warehouse.",
        "best_for": ["Qualified", "Proposal"],
        "tags": ["integration", "etl", "data"],
        "price_usd": 79,
    },
    {
        "id": "ai-insights",
        "name": "AI Insights",
        "description": "LLM-powered deal scoring, churn prediction, and next-best-action.",
        "best_for": ["Proposal", "Negotiation"],
        "tags": ["ai", "ml", "predictions", "scoring"],
        "price_usd": 199,
    },
    {
        "id": "mobile-sdk",
        "name": "Mobile SDK",
        "description": "Native iOS/Android SDK for field sales reps.",
        "best_for": ["Prospect", "Qualified", "Proposal"],
        "tags": ["mobile", "field-sales"],
        "price_usd": 59,
    },
]


def recommend_products(entities: dict, top_n: int = 3) -> list[dict]:
    """
    Score products based on deal stage, tags, and entity context.
    Returns top_n recommended products with explanation.
    """
    stage = entities.get("stage", "").title()
    query_tags = _extract_tags(entities)

    scored = []
    for product in PRODUCT_CATALOG:
        score = 0
        reasons = []

        if stage and stage in product["best_for"]:
            score += 3
            reasons.append(f"ideal for {stage} stage deals")

        tag_overlap = set(query_tags) & set(product["tags"])
        if tag_overlap:
            score += len(tag_overlap)
            reasons.append(f"matches: {', '.join(tag_overlap)}")

        scored.append({
            **product,
            "score": score,
            "reason": "; ".join(reasons) if reasons else "popular with similar accounts",
        })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return [
        {k: v for k, v in p.items() if k != "score"}
        for p in scored[:top_n]
    ]


def _extract_tags(entities: dict) -> list[str]:
    tag_map = {
        "report": ["reporting", "analytics"],
        "data": ["data", "integration"],
        "ai": ["ai", "ml", "predictions"],
        "mobile": ["mobile"],
        "automat": ["automation"],
    }
    tags = []
    text = " ".join(str(v) for v in entities.values()).lower()
    for keyword, mapped in tag_map.items():
        if keyword in text:
            tags.extend(mapped)
    return tags
