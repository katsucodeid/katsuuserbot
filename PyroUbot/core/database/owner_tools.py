from datetime import datetime, timezone
from typing import Optional

from PyroUbot.core.database import mongodb

owner_audit = mongodb.owner_audit
owner_invoices = mongodb.owner_invoices
owner_roles = mongodb.owner_roles


async def load_dynamic_owners():
    """Load persisted additional owners into the shared runtime owner registry."""
    from PyroUbot.config import OWNER_ID, OWNER_IDS

    cursor = owner_roles.find({}, {"_id": 1})
    saved_ids = [int(row["_id"]) async for row in cursor]
    merged = list(dict.fromkeys(([OWNER_ID] if OWNER_ID else []) + list(OWNER_IDS) + saved_ids))
    OWNER_IDS[:] = merged
    return merged


async def add_owner_id(user_id: int, actor_id: int):
    """Persist an additional owner and make the role active immediately."""
    from PyroUbot.config import OWNER_IDS

    user_id = int(user_id)
    actor_id = int(actor_id)
    was_owner = user_id in OWNER_IDS
    await owner_roles.update_one(
        {"_id": user_id},
        {"$setOnInsert": {"added_by": actor_id, "created_at": datetime.now(timezone.utc)}},
        upsert=True,
    )
    if not was_owner:
        OWNER_IDS.append(user_id)
    return not was_owner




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
