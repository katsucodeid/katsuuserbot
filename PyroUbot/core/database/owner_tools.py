from datetime import datetime, timezone
from typing import Optional

from PyroUbot.core.database import mongodb

owner_audit = mongodb.owner_audit
owner_invoices = mongodb.owner_invoices


async def add_owner_audit(
    actor_id: int,
    action: str,
    target_id: Optional[int] = None,
    detail: Optional[dict] = None,
):
    payload = {
        "actor_id": actor_id,
        "action": action,
        "target_id": target_id,
        "detail": detail or {},
        "created_at": datetime.now(timezone.utc),
    }
    return await owner_audit.insert_one(payload)


async def get_recent_owner_audits(limit: int = 10):
    cursor = owner_audit.find().sort("created_at", -1).limit(limit)
    return [audit async for audit in cursor]


async def create_owner_invoice(
    user_id: int,
    tier: str,
    months: int,
    amount: int,
    actor_id: int,
    status: str = "pending",
):
    payload = {
        "user_id": user_id,
        "tier": tier,
        "months": months,
        "amount": amount,
        "actor_id": actor_id,
        "status": status,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    }
    result = await owner_invoices.insert_one(payload)
    return str(result.inserted_id)


async def update_owner_invoice_status(invoice_id, status: str, actor_id: Optional[int] = None):
    update = {
        "status": status,
        "updated_at": datetime.now(timezone.utc),
    }
    if actor_id is not None:
        update["updated_by"] = actor_id
    return await owner_invoices.update_one({"_id": invoice_id}, {"$set": update})


async def get_invoice_summary():
    pipeline = [
        {
            "$group": {
                "_id": "$status",
                "count": {"$sum": 1},
                "amount": {"$sum": "$amount"},
            }
        }
    ]
    result = {}
    async for row in owner_invoices.aggregate(pipeline):
        result[row["_id"]] = {"count": row["count"], "amount": row["amount"]}
    return result
