from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODULES = ROOT / "PyroUbot" / "modules"
LANGUAGE_FILES = {
    "id": ROOT / "bahasa" / "indonesia.yml",
    "en": ROOT / "bahasa" / "english.yml",
}


def read_catalog(path: Path) -> dict[str, str]:
    catalog: dict[str, str] = {}
    in_translations = False
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped == "translations:":
            in_translations = True
            continue
        if not in_translations or not line.startswith("  ") or ":" not in line:
            continue
        key, value = line.strip().split(":", 1)
        catalog[key.strip()] = value.strip()
    return catalog


def placeholders(value: str) -> set[str]:
    return set(re.findall(r"\{([A-Za-z_][A-Za-z0-9_]*|[0-9]+)\}", value))


def normalize_module_name(name: str) -> str:
    return re.sub(r"[^a-z0-9_]+", "_", name.lower()).strip("_")


def main() -> None:
    catalogs = {code: read_catalog(path) for code, path in LANGUAGE_FILES.items()}
    id_keys = set(catalogs["id"])
    en_keys = set(catalogs["en"])

    missing_en = sorted(id_keys - en_keys)
    missing_id = sorted(en_keys - id_keys)
    if missing_en or missing_id:
        print("Catalog key mismatch:")
        if missing_en:
            print("  Missing in English:", ", ".join(missing_en))
        if missing_id:
            print("  Missing in Indonesian:", ", ".join(missing_id))
        raise SystemExit(1)

    placeholder_errors = []
    for key in sorted(id_keys):
        id_placeholders = placeholders(catalogs["id"][key])
        en_placeholders = placeholders(catalogs["en"][key])
        if id_placeholders != en_placeholders:
            placeholder_errors.append((key, id_placeholders, en_placeholders))
    if placeholder_errors:
        print("Placeholder mismatch:")
        for key, id_values, en_values in placeholder_errors:
            print(f"  {key}: id={sorted(id_values)} en={sorted(en_values)}")
        raise SystemExit(1)

    missing_help = []
    help_modules = 0
    for path in sorted(MODULES.glob("*.py")):
        source = path.read_text(encoding="utf-8", errors="ignore")
        if not re.search(r"^__HELP__\s*=", source, flags=re.MULTILINE):
            continue
        help_modules += 1
        key = "help_" + normalize_module_name(path.stem)
        if key not in id_keys:
            missing_help.append((path.name, key))

    if missing_help:
        print("Missing module help translations:")
        for filename, key in missing_help:
            print(f"  {filename}: {key}")
        raise SystemExit(1)

    print(f"translation_keys={len(id_keys)}")
    print(f"module_help_catalogs={help_modules}")
    print("indonesian_english_key_parity=true")
    print("placeholder_parity=true")
    print("module_help_coverage=true")


if __name__ == "__main__":
    main()
