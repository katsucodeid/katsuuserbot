from html import escape

from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from PyroUbot import OWNER_ID, bot, ubot, get_expired_date
from PyroUbot.core.helpers.i18n import translate_text

_OWNER_LINK_CACHE = None


async def get_owner_link():
    global _OWNER_LINK_CACHE
    if _OWNER_LINK_CACHE:
        return _OWNER_LINK_CACHE

    display_name = f"Owner {OWNER_ID}"
    try:
        owner = await bot.get_users(OWNER_ID)
        display_name = f"@{owner.username}" if owner.username else owner.first_name or str(OWNER_ID)
    except Exception:
        pass

    _OWNER_LINK_CACHE = f'<a href=tg://openmessage?user_id={OWNER_ID}>{escape(display_name)}</a>'
    return _OWNER_LINK_CACHE


class MSG:     
    def EXP_MSG_UBOT(X, language="id"):
        return f"""
<blockquote><b>{translate_text(language, "userbot_expired_title")}</b>
<b>├ {translate_text(language, "userbot_account_label")}</b> <a href=tg://user?id={X.me.id}>{X.me.first_name} {X.me.last_name or ''}</a>
<b>├ {translate_text(language, "userbot_id_label")}</b> <code>{X.me.id}</code>
<b>╰ {translate_text(language, "userbot_expired_message")}</b></blockquote>
"""

    async def START(message):
        owner_link = await get_owner_link()
        language = await ubot.get_language(message.from_user.id, scope="user")
        mention = f"<a href=tg://user?id={message.from_user.id}>{escape(message.from_user.first_name or '')} {escape(message.from_user.last_name or '')}</a>"
        return f"""
<blockquote><b>{translate_text(language, 'start_title', mention=mention)}</b>

<b>📚💎 {translate_text(language, 'start_intro', bot_username=bot.me.username)}</b>

<b>{translate_text(language, 'start_benefits_title')}</b>
• {translate_text(language, 'start_benefit_1')}
• {translate_text(language, 'start_benefit_2')}
• {translate_text(language, 'start_benefit_3')}

<b>{translate_text(language, 'start_features_title')}</b>
• {translate_text(language, 'start_feature_1')}
• {translate_text(language, 'start_feature_2')}
• {translate_text(language, 'start_feature_3')}

<b>{translate_text(language, 'start_packages_title')}</b>
• <b>{translate_text(language, 'start_premium')}</b>
• <b>{translate_text(language, 'start_ultra')}</b>

<b>🪙 KATSUCOINID (KCI)</b>
• Nilai acuan: <b>1 KCI = Rp100</b>
• Userbot/Premium 1 bulan: <b>150 KCI (Rp15.000)</b>
• Ultra Premium 1 bulan: <b>250 KCI (Rp25.000)</b>
• Bonus awal: <b>5 KCI</b> · Daily: <b>2 KCI</b>
• Referral berhasil: <b>+10 KCI</b> untuk setiap pengguna baru yang bergabung melalui link kamu.
<i>KCI adalah kredit internal KatsuCode dan tidak dapat dicairkan menjadi Rupiah.</i>

🚀 {translate_text(language, 'start_developer', owner_link=owner_link)}

{translate_text(language, 'start_total_userbot', total=len(ubot._ubot))}
{translate_text(language, 'start_owner', owner_link=owner_link)}

<u>{translate_text(language, 'start_instruction')}</u></blockquote>
"""

    async def TEXT_PAYMENT(harga, total, bulan, user_id=None):
        owner_link = await get_owner_link()
        language = await ubot.get_language(user_id, scope="user") if user_id else "id"
        harga_amount = int(harga) if int(harga) >= 1000 else int(harga) * 1000
        total_amount = int(total) if int(total) >= 1000 else int(total) * 1000
        harga_text = f"Rp{harga_amount:,}".replace(",", ".")
        total_text = f"Rp{total_amount:,}".replace(",", ".")
        return f"""
<blockquote><b>💬 {translate_text(language, "payment_title")}</b>

<b>🎟️ {translate_text(language, "payment_monthly_price", price=harga_text)}</b>

<b>💳 {translate_text(language, "payment_methods")}:</b>
 <b>├ QRIS :<a href=https://katsucode.pages.dev/qris>{translate_text(language, "payment_qris_link")}</a></b>
 <b>├ GOPAY: <code> 081398871823 </code> </b>
 <b>└ DANA: <code> 081398871823 </code> </b>
 
<b>🔖 {translate_text(language, "payment_total_price", price=total_text)}</b>
<b>🗓️ {translate_text(language, "payment_total_months", months=bulan)}</b> 

OWNER BOT : {owner_link}

<b>🛍 {translate_text(language, "payment_confirm")}</b></blockquote>
"""

    async def UBOT(count, language="id"):
        userbot = ubot._ubot[int(count)]
        return f"""
<blockquote><b>╭〢 {translate_text(language, "userbot_list_title", current=int(count) + 1, total=len(ubot._ubot))}</b>
<b>├ {translate_text(language, "userbot_account_label")}</b> <a href=tg://user?id={userbot.me.id}>{userbot.me.first_name} {userbot.me.last_name or ''}</a>
<b>╰ {translate_text(language, "userbot_user_id_label")}</b> <code>{userbot.me.id}</code></blockquote>
"""

    async def POLICY(user_id=None):
        owner_link = await get_owner_link()
        language = await ubot.get_language(user_id, scope="user") if user_id else "id"
        return f"""<blockquote><b>{translate_text(language, "policy_contact_owner", owner_link=owner_link)}</b></blockquote>"""
