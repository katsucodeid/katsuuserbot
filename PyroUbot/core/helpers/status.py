from PyroUbot.config import OWNER_ID, is_owner
from PyroUbot.core.database import get_expired_date, get_list_from_vars, is_unlimited_expired


async def get_user_access_status(bot_id: int, user_id: int) -> str:
    """Return the highest access label for a userbot owner."""
    admin_users = await get_list_from_vars(bot_id, "ADMIN_USERS") or []
    reseller_users = await get_list_from_vars(bot_id, "SELER_USERS") or []
    ultra_users = await get_list_from_vars(bot_id, "ULTRA_PREM") or []
    premium_users = await get_list_from_vars(bot_id, "PREM_USERS") or []

    if is_owner(user_id):
        return "owner"
    if user_id in admin_users:
        return "admin"
    if user_id in reseller_users:
        return "reseller"
    if user_id in ultra_users:
        return "super ultra"
    if user_id in premium_users:
        return "premium"
    return "user"


async def get_user_access_expiry(bot_id: int, user_id: int) -> str:
    """Return formatted access expiry, including unlimited paid subscriptions."""
    admin_users = await get_list_from_vars(bot_id, "ADMIN_USERS") or []
    if is_owner(user_id) or user_id in admin_users or await is_unlimited_expired(user_id):
        return "∞"

    get_exp = await get_expired_date(user_id)
    return get_exp.strftime("%d-%m-%Y") if get_exp else "None"
