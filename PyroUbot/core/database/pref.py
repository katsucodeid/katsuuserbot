from PyroUbot.core.database import mongodb

prefixes = mongodb["PyroUbot"]["prefix"]
languages = mongodb["PyroUbot"]["language"]

SUPPORTED_BOT_LANGUAGES = {"id", "en", "ja", "ko", "es", "ar"}
DEFAULT_BOT_LANGUAGE = "id"

async def get_pref(user_id: int):
    sh = await prefixes.find_one({"_id": user_id})
    if sh:
        return sh.get("prefixesi")
    else:
        return "."

async def set_pref(user_id: int, prefix: str):
    await prefixes.update_one(
        {"_id": user_id}, {"$set": {"prefixesi": prefix}}, upsert=True
    )

async def rem_pref(user_id: int):
    await prefixes.update_one(
        {"_id": user_id}, {"$unset": {"prefixesi": ""}}, upsert=True
    )

def _language_key(user_id: int, scope: str = "ubot"):
    scope = scope or "ubot"
    return f"{scope}:{int(user_id)}"


async def get_lang(user_id: int, scope: str = "ubot"):
    data = await languages.find_one({"_id": _language_key(user_id, scope)})
    if not data:
        # Backward compatibility for language values saved before scoped keys existed.
        data = await languages.find_one({"_id": user_id})
    language = data.get("language") if data else None
    return language if language in SUPPORTED_BOT_LANGUAGES else DEFAULT_BOT_LANGUAGE


async def set_lang(user_id: int, language: str, scope: str = "ubot"):
    language = str(language).lower()
    if language not in SUPPORTED_BOT_LANGUAGES:
        language = DEFAULT_BOT_LANGUAGE
    await languages.update_one(
        {"_id": _language_key(user_id, scope)},
        {"$set": {"language": language, "scope": scope, "user_id": int(user_id)}},
        upsert=True,
    )
    return language


async def rem_lang(user_id: int, scope: str = "ubot"):
    await languages.update_one(
        {"_id": _language_key(user_id, scope)}, {"$unset": {"language": ""}}, upsert=True
    )
