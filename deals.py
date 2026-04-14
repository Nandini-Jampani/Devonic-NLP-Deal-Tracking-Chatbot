"""
deals.py — Deal pipeline CRUD with in-memory store (swap for PostgreSQL in prod).
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta
import random

router = APIRouter()

# ── Seed data ────────────────────────────────────────────────────────────────
_COMPANIES = ["Acme Corp", "Globex Inc", "Initech LLC", "Umbrella Technologies",
               "Stark Solutions", "Wayne Enterprises", "Oscorp Group", "Hooli Inc"]
_OWNERS = ["Sarah Chen", "Marcus Webb", "Priya Patel", "Jordan Kim", "Alex Rivera"]
_STAGES = ["Prospect", "Qualified", "Proposal", "Negotiation", "Closed Won", "Closed Lost"]
_PRODUCTS = ["CRM Pro", "Analytics Suite", "Data Connector", "AI Insights", "Mobile SDK"]

def _seed_deals(n: int = 25) -> list[dict]:
    deals = []
    for i in range(1, n + 1):
        days_ago = random.randint(0, 60)
        deals.append({
            "id": f"DEAL-{i:03d}",
            "company": random.choice(_COMPANIES),
            "stage": random.choice(_STAGES),
            "amount": round(random.uniform(5000, 250000), -2),
            "owner": random.choice(_OWNERS),
            "last_activity": (datetime.now() - timedelta(days=days_ago)).isoformat(),
            "products": random.sample(_PRODUCTS, k=random.randint(1, 3)),
            "notes": "",
        })
    return deals

_DB: list[dict] = _seed_deals()


# ── Schemas ──────────────────────────────────────────────────────────────────
class Deal(BaseModel):
    company: str
    stage: str
    amount: float
    owner: str
    products: list[str] = []
    notes: str = ""


class DealUpdate(BaseModel):
    stage: Optional[str] = None
    amount: Optional[float] = None
    owner: Optional[str] = None
    products: Optional[list[str]] = None
    notes: Optional[str] = None


# ── Routes ───────────────────────────────────────────────────────────────────
@router.get("/")
def list_deals(stage: Optional[str] = None, owner: Optional[str] = None):
    results = _DB
    if stage:
        results = [d for d in results if d["stage"].lower() == stage.lower()]
    if owner:
        results = [d for d in results if owner.lower() in d["owner"].lower()]
    return {"total": len(results), "deals": results}


@router.get("/report")
def pipeline_report():
    """Aggregate pipeline metrics for the dashboard."""
    total_value = sum(d["amount"] for d in _DB)
    by_stage = {}
    for d in _DB:
        s = d["stage"]
        by_stage.setdefault(s, {"count": 0, "value": 0})
        by_stage[s]["count"] += 1
        by_stage[s]["value"] += d["amount"]

    stale_threshold = (datetime.now() - timedelta(days=14)).isoformat()
    stale = [d for d in _DB if d["last_activity"] < stale_threshold and
             d["stage"] not in ("Closed Won", "Closed Lost")]

    return {
        "total_deals": len(_DB),
        "total_pipeline_value": round(total_value, 2),
        "by_stage": by_stage,
        "stale_deals": len(stale),
        "stale_deal_ids": [d["id"] for d in stale],
    }


@router.get("/alerts")
def get_alerts():
    """Return deals with no activity in 14+ days (excluding closed)."""
    threshold = (datetime.now() - timedelta(days=14)).isoformat()
    stale = [d for d in _DB if d["last_activity"] < threshold and
             d["stage"] not in ("Closed Won", "Closed Lost")]
    return {"alert_count": len(stale), "alerts": stale}


@router.get("/{deal_id}")
def get_deal(deal_id: str):
    deal = next((d for d in _DB if d["id"] == deal_id), None)
    if not deal:
        raise HTTPException(status_code=404, detail=f"Deal {deal_id} not found")
    return deal


@router.post("/", status_code=201)
def create_deal(deal: Deal):
    new_id = f"DEAL-{len(_DB) + 1:03d}"
    record = {
        "id": new_id,
        **deal.model_dump(),
        "last_activity": datetime.now().isoformat(),
    }
    _DB.append(record)
    return record


@router.patch("/{deal_id}")
def update_deal(deal_id: str, updates: DealUpdate):
    deal = next((d for d in _DB if d["id"] == deal_id), None)
    if not deal:
        raise HTTPException(status_code=404, detail=f"Deal {deal_id} not found")
    for field, value in updates.model_dump(exclude_none=True).items():
        deal[field] = value
    deal["last_activity"] = datetime.now().isoformat()
    return deal


@router.delete("/{deal_id}", status_code=204)
def delete_deal(deal_id: str):
    global _DB
    before = len(_DB)
    _DB = [d for d in _DB if d["id"] != deal_id]
    if len(_DB) == before:
        raise HTTPException(status_code=404, detail=f"Deal {deal_id} not found")
