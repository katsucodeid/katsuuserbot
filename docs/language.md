# Language Settings

Katsu Userbot supports two interface languages:

- `id` — Bahasa Indonesia (default)
- `en` — English

Language preferences are saved separately for each Telegram user on the main bot and for each userbot account.

## Main bot

Send `/lang` in the private chat with the main bot, then choose a language from the buttons. You can also use `/lang id` or `/lang en`.

## Userbot

Send `.lang` from the userbot account to open the language picker. You can also use `.lang id` or `.lang en`. Replace `.` with your configured command prefix if it is different.

## Localized areas

The language catalogs include the start message, main menu and help controls, module help descriptions, userbot creation and OTP verification, two-step verification, trial access, userbot status and expiration, purchase and payment instructions, Pakasir invoices, promo commands, payment approval, and related notifications.

The Indonesian and English catalogs currently contain 486 matching translation keys. Command names, callback identifiers, database fields, API values, and code identifiers remain unchanged for compatibility.

## Translation files

- `bahasa/indonesia.yml`
- `bahasa/english.yml`

When a translation key is missing in the selected language, Katsu Userbot falls back to the corresponding entry in the other supported language. If neither catalog contains the key, module help falls back to its bundled source text.

For development and validation rules, see [Localization Guidelines](localization-guidelines.md).
