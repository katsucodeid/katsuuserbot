import os
from dotenv import load_dotenv

load_dotenv(".env")


def _get_int_env(name: str, default: int = 0) -> int:
    value = os.getenv(name)
    if value in (None, ""):
        return default
    return int(value)


def _get_int_list_env(name: str, default: str = "") -> list[int]:
    value = os.getenv(name, default).strip()
    if not value:
        return []
    return list(map(int, value.split()))


MAX_BOT = _get_int_env("MAX_BOT", 100)

DEVS = _get_int_list_env("DEVS")

API_ID = _get_int_env("API_ID")

API_HASH = os.getenv("API_HASH", "")

BOT_TOKEN = os.getenv("BOT_TOKEN", "")

OWNER_ID = _get_int_env("OWNER_ID")


def _get_owner_ids() -> tuple[int, ...]:
    configured = _get_int_list_env("OWNER_IDS")
    return tuple(dict.fromkeys(([OWNER_ID] if OWNER_ID else []) + configured))


OWNER_IDS = list(_get_owner_ids())


def is_owner(user_id: int | None) -> bool:
    if user_id is None:
        return False
    try:
        return int(user_id) in OWNER_IDS
    except (TypeError, ValueError):
        return False

BLACKLIST_CHAT = _get_int_list_env("BLACKLIST_CHAT")

RMBG_API = os.getenv("RMBG_API", "ISI_API_KEY_DI_SINI")

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")

LOGS_MAKER_UBOT = _get_int_env("LOGS_MAKER_UBOT")

PAKASIR_SLUG = os.getenv("PAKASIR_SLUG", "katsucode")

PAKASIR_API_KEY = os.getenv("PAKASIR_API_KEY", "")

PAKASIR_PAYMENT_METHOD = os.getenv("PAKASIR_PAYMENT_METHOD", "qris")

PAKASIR_POLL_INTERVAL = _get_int_env("PAKASIR_POLL_INTERVAL", 30)

REQUIRED_ENV_VARS = ("API_ID", "API_HASH", "BOT_TOKEN", "OWNER_ID", "MONGO_URL")


def get_missing_required_env() -> list[str]:
    return [name for name in REQUIRED_ENV_VARS if not os.getenv(name)]


def validate_config() -> None:
    missing = get_missing_required_env()
    if missing:
        joined = ", ".join(missing)
        raise RuntimeError(
            f"Konfigurasi belum lengkap. Isi variabel berikut di .env: {joined}"
        )
