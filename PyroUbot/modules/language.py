from PyroUbot import *


__MODULE__ = "ʟᴀɴɢᴜᴀɢᴇ"
__HELP__ = """
<blockquote>Bantuan Bahasa

perintah : <code>{0}lang</code>
    membuka pilihan bahasa tampilan

perintah : <code>{0}lang id/en/ja/ko/es/ar</code>
    mengubah bahasa tampilan secara langsung

Catatan:
- Jika dijalankan di userbot, bahasa hanya berubah untuk userbot itu.
- Jika dijalankan di bot utama, bahasa hanya berubah untuk akun pengunjung/admin/owner/reseller yang memilihnya.</blockquote>
"""


def language_buttons(user_id, scope="ubot"):
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    language_label(code),
                    callback_data=f"set_bot_lang {scope} {int(user_id)} {code}",
                )
            ]
            for code in SUPPORTED_LANGUAGES
        ]
    )


async def apply_language(user_id, language, scope="ubot"):
    language = normalize_language(language)
    if language not in SUPPORTED_LANGUAGES:
        return None
    await set_lang(user_id, language, scope=scope)
    ubot.set_language_cache(user_id, language, scope=scope)
    return language


async def send_language_menu(client, target, user_id, prefix="/", scope="user"):
    language = await ubot.get_language(user_id, scope=scope)
    text = (
        f"<blockquote><b>{translate_text(language, 'choose_language')}</b>\n"
        f"{translate_text(language, 'bot_lang_help', prefix=prefix)}</blockquote>"
    )
    markup = language_buttons(user_id, scope=scope)
    if hasattr(target, "reply"):
        return await target.reply(text, reply_markup=markup, disable_web_page_preview=True)
    try:
        if getattr(target.message, "photo", None):
            return await target.message.edit_caption(text, reply_markup=markup)
        return await target.edit_message_text(text, reply_markup=markup, disable_web_page_preview=True)
    except Exception:
        return await target.message.reply_text(text, reply_markup=markup, disable_web_page_preview=True)


@PY.UBOT("lang|bahasa|setbotlang")
@PY.TOP_CMD
async def _(client, message):
    prefix = (await ubot.get_prefix(client.me.id))[0]
    if len(message.command) > 1:
        language = await apply_language(client.me.id, message.command[1], scope="ubot")
        if not language:
            return await message.reply(
                f"<blockquote><b>{await tr(client, 'language_not_supported')}</b></blockquote>"
            )
        return await message.reply(
            f"<blockquote><b>{await tr(client, 'language_changed', language=language_label(language))}</b></blockquote>"
        )

    try:
        result = await client.get_inline_bot_results(
            bot.me.username, f"bot_language ubot {client.me.id} {prefix}"
        )
        await message.reply_inline_bot_result(result.query_id, result.results[0].id)
    except Exception:
        await send_language_menu(client, message, client.me.id, prefix=prefix, scope="ubot")


@PY.BOT("lang|bahasa|setbotlang")
async def _(client, message):
    user_id = message.from_user.id
    command = getattr(message, "command", []) or []
    if len(command) > 1:
        language = await apply_language(user_id, command[1], scope="user")
        current = await ubot.get_language(user_id, scope="user")
        if not language:
            return await message.reply(
                f"<blockquote><b>{translate_text(current, 'language_not_supported')}</b></blockquote>"
            )
        return await message.reply(
            f"<blockquote><b>{translate_text(language, 'language_changed', language=language_label(language))}</b></blockquote>"
        )
    await send_language_menu(client, message, user_id, prefix="/", scope="user")


@PY.INLINE("^bot_language")
async def _(client, inline_query):
    data = inline_query.query.split(maxsplit=3)
    if len(data) >= 4 and data[1] in {"ubot", "user"}:
        scope = data[1]
        user_id = int(data[2])
        prefix = data[3]
    else:
        scope = "ubot"
        user_id = int(data[1])
        prefix = data[2] if len(data) > 2 else "."

    language = await ubot.get_language(user_id, scope=scope)
    text = (
        f"<blockquote><b>{translate_text(language, 'choose_language')}</b>\n"
        f"{translate_text(language, 'bot_lang_help', prefix=prefix)}</blockquote>"
    )
    await client.answer_inline_query(
        inline_query.id,
        cache_time=0,
        results=[
            InlineQueryResultArticle(
                title=translate_text(language, "language_menu_title"),
                reply_markup=language_buttons(user_id, scope=scope),
                input_message_content=InputTextMessageContent(text),
            )
        ],
    )


@PY.CALLBACK("^set_bot_lang")
async def _(client, callback_query):
    data = callback_query.data.split()
    if len(data) == 4:
        scope = data[1]
        user_id = int(data[2])
        language = normalize_language(data[3])
    else:
        scope = "ubot"
        user_id = int(data[1])
        language = normalize_language(data[2])

    current = await ubot.get_language(user_id, scope=scope)
    if callback_query.from_user.id != user_id:
        return await callback_query.answer(translate_text(current, "language_not_yours"), True)

    if language not in SUPPORTED_LANGUAGES:
        return await callback_query.answer(translate_text(current, "language_not_supported"), True)

    await apply_language(user_id, language, scope=scope)
    text = f"<blockquote><b>{translate_text(language, 'language_changed', language=language_label(language))}</b></blockquote>"
    try:
        if getattr(callback_query.message, "photo", None):
            return await callback_query.message.edit_caption(text)
        return await callback_query.edit_message_text(text)
    except Exception:
        return await callback_query.message.reply_text(text)


@PY.CALLBACK("^change_language")
async def _(client, callback_query):
    user_id = callback_query.from_user.id
    return await send_language_menu(client, callback_query, user_id, prefix="/", scope="user")
