import asyncio
from io import BytesIO

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from PyroUbot import *


__MODULE__ = "ᴇᴘʜᴏᴛᴏ"
__HELP__ = """
<blockquote><b>Poster teks lokal — tanpa API</b>
• <code>{0}television [teks]</code>
• <code>{0}glasse [teks]</code>
• <code>{0}blackpink [teks]</code>
• <code>{0}blackpink2 [teks]</code>
• <code>{0}coverpubg [teks]</code>
• <code>{0}hororr [teks]</code>

Poster dibuat langsung di server menggunakan Pillow. Ini pengganti lokal untuk efek teks, bukan template ePhoto eksternal.
</blockquote>
"""

STYLES = {
    "television": ((8, 15, 34), (20, 70, 110), (80, 225, 255), "ON AIR"),
    "glasse": ((12, 45, 68), (80, 150, 175), (190, 245, 255), "GLASS"),
    "blackpink": ((12, 8, 18), (82, 12, 56), (255, 80, 180), "BLACKPINK"),
    "blackpink2": ((30, 4, 30), (150, 15, 95), (255, 160, 225), "PINK NEON"),
    "coverpubg": ((25, 10, 8), (125, 45, 12), (255, 190, 75), "BATTLE MODE"),
    "hororr": ((3, 3, 5), (65, 4, 12), (255, 45, 65), "NIGHTMARE"),
    "sd": ((8, 10, 28), (48, 35, 110), (160, 170, 255), "CREATIVE PROMPT"),
    "stabilityai": ((9, 18, 25), (10, 85, 95), (100, 255, 220), "STABILITY STYLE"),
}


def _font(size, bold=True):
    candidates = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    )
    for path in candidates:
        try:
            return ImageFont.truetype(path, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def _wrap(draw, text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and draw.textbbox((0, 0), candidate, font=font)[2] > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines or ["KATSU"]


def render_poster(text, style="blackpink"):
    text = (text or "").strip()[:260]
    if not text:
        raise ValueError("Teks poster tidak boleh kosong.")

    top, bottom, accent, label = STYLES.get(style, STYLES["blackpink"])
    width, height = 1280, 720
    image = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(image)

    for y in range(height):
        ratio = y / max(1, height - 1)
        color = tuple(
            int(top[i] * (1 - ratio) + bottom[i] * ratio) for i in range(3)
        )
        draw.line((0, y, width, y), fill=color)

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse((850, -250, 1500, 400), outline=(*accent, 90), width=8)
    od.ellipse((-280, 420, 380, 1080), outline=(*accent, 75), width=7)
    od.rounded_rectangle((55, 55, width - 55, height - 55), radius=34,
                         outline=(*accent, 125), width=3)
    for x in range(90, width - 80, 90):
        od.line((x, 80, x + 110, 80), fill=(*accent, 35), width=1)
    image = Image.alpha_composite(image.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(image)

    label_font = _font(28)
    draw.text((width // 2, 125), f"KATSU  /  {label}", font=label_font,
              fill=(*accent, 255), anchor="mm")

    font_size = 92
    lines = []
    while font_size >= 38:
        font = _font(font_size)
        lines = _wrap(draw, text, font, width - 220)
        if len(lines) <= 5:
            line_height = font_size * 1.35
            if len(lines) * line_height <= 430:
                break
        font_size -= 4
    if len(lines) > 5:
        lines = lines[:5]
        lines[-1] = lines[-1][:max(1, len(lines[-1]) - 3)] + "..."

    font = _font(max(font_size, 34))
    line_height = int(font_size * 1.35)
    start_y = (height - len(lines) * line_height) // 2 + 20

    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for index, line in enumerate(lines):
        gd.text((width // 2, start_y + index * line_height), line,
                font=font, fill=(*accent, 170), anchor="mm",
                stroke_width=5, stroke_fill=(*accent, 140))
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    image = Image.alpha_composite(image, glow)
    draw = ImageDraw.Draw(image)
    for index, line in enumerate(lines):
        draw.text((width // 2 + 3, start_y + index * line_height + 4), line,
                  font=font, fill=(0, 0, 0, 180), anchor="mm")
        draw.text((width // 2, start_y + index * line_height), line,
                  font=font, fill=(255, 255, 255, 255), anchor="mm",
                  stroke_width=2, stroke_fill=(*accent, 255))

    footer = _font(20, bold=False)
    draw.text((width // 2, height - 105), "MADE LOCALLY  •  KATSU USERBOT",
              font=footer, fill=(220, 230, 240, 210), anchor="mm")

    output = BytesIO()
    image.convert("RGB").save(output, format="JPEG", quality=92, optimize=True)
    output.name = "katsu_poster.jpg"
    output.seek(0)
    return output


@PY.UBOT("television|glasse|blackpink|blackpink2|coverpubg|hororr")
@PY.TOP_CMD
async def ephoto_local(client, message):
    if len(message.command) < 2:
        return await message.reply_text(
            "Tambahkan teks. Contoh: <code>.blackpink KatsuCode</code>"
        )

    style = message.command[0].lower()
    text = " ".join(message.command[1:]).strip()
    status = await message.reply_text("🎨 Sedang membuat poster lokal...")
    try:
        poster = await asyncio.to_thread(render_poster, text, style)
        await client.send_photo(
            message.chat.id,
            poster,
            caption=f"✨ <b>Katsu Poster — {style}</b>\n<i>Dibuat lokal, tanpa API eksternal.</i>",
            reply_to_message_id=message.id,
        )
        await status.delete()
    except Exception as error:
        await status.edit_text(f"❌ Gagal membuat poster: <code>{str(error)[:250]}</code>")
