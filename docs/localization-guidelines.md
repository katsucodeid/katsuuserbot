# Katsu Userbot — Localization Guide

Katsu Userbot supports **Bahasa Indonesia** (`id`) and **English** (`en`). Indonesian is the default language. Language preferences are stored separately for each main-bot user and each userbot account.

## User commands

- Main bot: `/lang`, `/lang id`, `/lang en`
- Userbot: `.lang`, `.lang id`, `.lang en` (replace the dot with the configured prefix)

The language picker only displays the two languages currently supported.

## What is localized

The language catalogs contain the interface labels, start message, menu/help labels, module help descriptions, userbot setup and purchase flow, payment instructions, invoice messages, payment validation, and payment-management controls.

Feature commands, callback identifiers, database fields, API values, and code identifiers are intentionally not translated. This preserves compatibility and prevents localized text from breaking command syntax.

## Developer rules

1. Never add a user-facing sentence directly to a menu, button, notification, error, or reply if it can be a translation key.
2. Add every new key to **both** `bahasa/indonesia.yml` and `bahasa/english.yml`.
3. Use `translate_text(language, "key")` when the language code is already available.
4. Use `await tr(client, "key")` when the current client's user or userbot language should be resolved automatically.
5. Keep placeholders identical in both catalogs. For example, if a translation uses `{count}`, the other translation must also use `{count}`.
6. Keep command names, command arguments, callback data, URLs, and API identifiers unchanged. Translate only the visible label or explanatory text.
7. For module help, add `help_<module_file_name>` to both language catalogs. Preserve the `{0}` prefix placeholder and all command examples.

## Validation and auditing

Run the catalog and module-help checks:

```bash
python scripts_verify_i18n.py
```

Inventory likely hard-coded strings passed to Telegram message and button APIs:

```bash
python scripts_audit_user_strings.py
```

The string audit is intentionally a review aid, not an automatic translator. It uses Python syntax analysis to report likely user-facing literals without rewriting them, because command syntax, callback data, URLs, API payloads, and database identifiers must remain compatible. Review each candidate, move genuine user-facing text into both language catalogs, and call the translation helper with the correct user or userbot language.

The catalog verifier checks key parity, placeholder parity, and help translations for modules that define `__HELP__`. Neither script can prove that every runtime message is translated; full coverage requires migrating and testing each module.
