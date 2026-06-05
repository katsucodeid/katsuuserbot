from datetime import datetime, timezone
from typing import Optional

from PyroUbot.core.database import mongodb

pakasir_orders = mongodb.pakasir_orders


async def create_pakasir_order(
    order_id: str,
    user_id: int,
    tier: str,
    months: int,
    amount: int,
    payment_url: str,
    payment_method: str = "qris",
    payment_number: Optional[str] = None,
    total_payment: Optional[int] = None,
    expired_at: Optional[str] = None,
    original_amount: Optional[int] = None,
    discount_amount: int = 0,
    promo: Optional[dict] = None,
    extra_days: int = 0,
):
    payload = {
        "_id": order_id,
        "order_id": order_id,
        "user_id": user_id,
        "tier": tier,
        "months": months,
        "amount": amount,
        "original_amount": original_amount or amount,
        "discount_amount": discount_amount,
        "promo": promo or {},
        "extra_days": extra_days,
        "payment_url": payment_url,
        "payment_method": payment_method,
        "payment_number": payment_number,
        "total_payment": total_payment or amount,
        "expired_at": expired_at,
        "status": "pending",
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    }
    await pakasir_orders.update_one({"_id": order_id}, {"$set": payload}, upsert=True)
    return payload


async def get_pakasir_order(order_id: str):
    return await pakasir_orders.find_one({"_id": order_id})


async def get_pending_pakasir_orders(limit: int = 25):
    cursor = pakasir_orders.find({"status": "pending"}).sort("created_at", 1).limit(limit)
    return [order async for order in cursor]


async def mark_pakasir_order_paid(order_id: str, detail: Optional[dict] = None):
    update = {
        "status": "paid",
        "paid_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
        "detail": detail or {},
    }
    return await pakasir_orders.update_one({"_id": order_id}, {"$set": update})


async def mark_pakasir_order_failed(order_id: str, status: str, detail: Optional[dict] = None):
    update = {
        "status": status,
        "updated_at": datetime.now(timezone.utc),
        "detail": detail or {},
    }
    return await pakasir_orders.update_one({"_id": order_id}, {"$set": update})
