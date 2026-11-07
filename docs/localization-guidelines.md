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

## Validation

Run the localization audit before committing changes:

```bash
python scripts_verify_i18n.py
```

The audit checks key parity, placeholder parity, and help translations for modules that define `__HELP__`. It does not automatically translate new hardcoded strings; developers must use the translation helpers and add both language values.
