# Language Settings

Katsu Userbot currently supports two interface languages:

- `id` — Bahasa Indonesia (default)
- `en` — English

## Main bot

Send `/lang` in the private chat with the main bot, then choose a language from the buttons. You can also use `/lang id` or `/lang en`.

This preference is saved per Telegram user and applies to the main bot interface, including its start menu, help panel, button labels, and translated feature descriptions.

## Userbot

Send `.lang` from the userbot account to open the language picker. You can also use `.lang id` or `.lang en`. Replace `.` with your configured command prefix if it is different.

The userbot language is saved separately for each userbot account.

## Translation files

- `bahasa/indonesia.yml`
- `bahasa/english.yml`

Feature help text is loaded from these files. When a feature does not yet have a translation entry, its original module help text is used as a fallback. Command names and command syntax remain unchanged so existing commands continue to work.
