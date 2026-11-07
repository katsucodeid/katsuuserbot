"""Generate the standalone, command-complete Katsu Userbot documentation page.

The command inventory is extracted from the decorators in PyroUbot/modules so the
HTML reference remains tied to the source code rather than a hand-maintained list.
"""
from __future__ import annotations

import ast
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODULES = ROOT / "PyroUbot" / "modules"
OUTPUT = ROOT / "docs.html"
DECORATOR = re.compile(r'@PY\.(?:UBOT|CMD|INLINE)\(\s*[\"\']([^\"\']+)[\"\']')
TAG = re.compile(r"<[^>]+>")
SPACE = re.compile(r"\s+")


def literal_assignments(source: str) -> dict[str, str]:
    """Return literal string values assigned at module level, without importing it."""
    values: dict[str, str] = {}
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return values
    for node in tree.body:
        if not isinstance(node, ast.Assign) or not isinstance(node.value, ast.Constant):
            continue
        if not isinstance(node.value.value, str):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name):
                values[target.id] = node.value.value
    return values


def clean_help(value: str) -> str:
    value = value.replace("{0}", ".")
    value = TAG.sub(" ", value)
    value = html.unescape(value).replace("&nbsp;", " ")
    return SPACE.sub(" ", value).strip()


def commands(source: str) -> list[str]:
    found: set[str] = set()
    for raw in DECORATOR.findall(source):
        for command in raw.split("|"):
            command = command.strip()
            if command and not any(character.isspace() for character in command):
                found.add(command)
    return sorted(found, key=str.casefold)


def example(command: str) -> str:
    special = {
        "pmpermit": ".pmpermit on",
        "setpm": ".setpm text Halo {mention}",
        "ok": ".ok  (kirim di PM target)",
        "no": ".no  (kirim di PM target)",
        "terima": ".terima  (kirim di PM target)",
        "tolak": ".tolak  (kirim di PM target)",
    }
    return special.get(command, f".{command} [argumen]")


def module_card(path: Path) -> tuple[str, int]:
    source = path.read_text(encoding="utf-8", errors="replace")
    assignments = literal_assignments(source)
    title = assignments.get("__MODULE__", path.stem)
    help_text = clean_help(assignments.get("__HELP__", ""))
    cmds = commands(source)
    escaped_path = html.escape(path.relative_to(ROOT).as_posix())
    heading = html.escape(title)
    command_count = len(cmds)
    if cmds:
        rows = "".join(
            "<tr><td><code>.{command}</code></td><td><code>{usage}</code></td></tr>".format(
                command=html.escape(command), usage=html.escape(example(command))
            )
            for command in cmds
        )
        command_content = (
            f'<table><thead><tr><th>Perintah</th><th>Contoh aman / pola pakai</th></tr></thead>'
            f"<tbody>{rows}</tbody></table>"
        )
    else:
        command_content = (
            '<p class="muted">Tidak ada decorator command statis yang terdeteksi. '
            "Modul ini dapat berupa handler, data, atau dependensi fitur lain.</p>"
        )
    description = (
        f"<p>{html.escape(help_text)}</p>" if help_text else
        '<p class="muted">Deskripsi bantuan belum didefinisikan oleh modul. '
        "Baca sumber untuk perilaku dan prasyarat spesifik.</p>"
    )
    card = f'''<details class="module" data-search="{html.escape((path.name + ' ' + title + ' ' + ' '.join(cmds) + ' ' + help_text).lower())}">
<summary><span>{heading}</span><small><code>{escaped_path}</code> · {command_count} command</small></summary>
<div class="module-body"><p class="source">Implementasi: <code>{escaped_path}</code>.</p>{description}{command_content}</div>
</details>'''
    return card, command_count


def main() -> None:
    paths = sorted((path for path in MODULES.glob("*.py") if path.name != "__init__.py"), key=lambda path: path.name.casefold())
    cards: list[str] = []
    total_commands = 0
    for path in paths:
        card, count = module_card(path)
        cards.append(card)
        total_commands += count

    document = f'''<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Dokumentasi lengkap Katsu Userbot, seluruh modul dan perintah yang diekstrak dari kode sumber.">
  <title>Katsu Userbot — Dokumentasi Lengkap</title>
  <style>
    :root {{ color-scheme: dark; --bg:#09101f; --surface:#121d33; --surface-2:#0d1628; --line:#2c4168; --text:#edf3ff; --muted:#afbfdb; --accent:#72d5ff; --accent-2:#a6ecb7; --warning:#ffd78a; }}
    * {{ box-sizing:border-box }} html {{ scroll-behavior:smooth }} body {{ margin:0; font:16px/1.6 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; color:var(--text); background:radial-gradient(circle at 90% 0,#1e477a 0,transparent 28rem),var(--bg) }}
    header,main,footer {{ width:min(1180px,calc(100% - 32px)); margin:auto }} header {{ padding:54px 0 28px }} h1 {{ font-size:clamp(2.25rem,7vw,4.5rem); line-height:1.05; margin:.1em 0 }} h2 {{ color:var(--accent); margin-top:0 }} h3 {{ margin-bottom:.4rem }} .eyebrow,.muted,.source {{ color:var(--muted) }} .lead {{ font-size:1.12rem; max-width:75ch; color:#d4e0f5 }} nav {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:22px }} nav a {{ color:var(--text); border:1px solid var(--line); border-radius:999px; padding:6px 12px; text-decoration:none }} nav a:hover {{ border-color:var(--accent); color:var(--accent) }} section {{ background:color-mix(in srgb,var(--surface) 94%,transparent); border:1px solid var(--line); border-radius:16px; padding:24px; margin:16px 0 }} .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(235px,1fr)); gap:12px }} .panel {{ background:var(--surface-2); border:1px solid var(--line); border-radius:12px; padding:16px }} code,pre {{ font-family:ui-monospace,SFMono-Regular,Consolas,monospace }} code {{ color:#bcecff }} pre {{ white-space:pre-wrap; overflow-wrap:anywhere; background:#080e1a; border:1px solid var(--line); border-radius:10px; padding:14px }} .notice {{ border-left:4px solid var(--warning); padding:10px 14px; background:#2c2414; border-radius:0 8px 8px 0 }} .search {{ width:100%; padding:13px 15px; color:var(--text); background:#08101e; border:1px solid var(--line); border-radius:10px; font:inherit }} .search:focus {{ outline:2px solid var(--accent); outline-offset:2px }} .stats {{ color:var(--accent-2); font-weight:700 }} details.module {{ margin:9px 0; background:var(--surface-2); border:1px solid var(--line); border-radius:10px; overflow:hidden }} details.module[hidden] {{ display:none }} summary {{ cursor:pointer; padding:13px 15px; display:flex; align-items:center; justify-content:space-between; gap:18px; font-weight:700 }} summary:hover {{ color:var(--accent) }} summary small {{ color:var(--muted); font-weight:400; text-align:right }} .module-body {{ padding:0 15px 16px }} .module-body p {{ max-width:100ch }} table {{ width:100%; border-collapse:collapse; margin-top:12px }} th,td {{ border-top:1px solid var(--line); padding:9px; text-align:left; vertical-align:top }} th {{ color:var(--muted) }} footer {{ color:var(--muted); padding:20px 0 40px; text-align:center }} @media (max-width:600px) {{ section {{ padding:17px }} summary {{ align-items:flex-start; flex-direction:column; gap:2px }} summary small {{ text-align:left }} th,td {{ padding:7px 4px }} }}
  </style>
</head>
<body>
<header>
  <p class="eyebrow">Katsu Userbot · referensi pengguna dan pengembang</p>
  <h1>Dokumentasi lengkap</h1>
  <p class="lead">Halaman statis ini mendokumentasikan arsitektur, instalasi, konfigurasi, dan inventaris <strong>seluruh modul Python</strong>. Daftar perintah dibuat dari decorator di kode sumber agar dapat diaudit dan diperbarui secara konsisten.</p>
  <nav><a href="#mulai">Mulai</a><a href="#konfigurasi">Konfigurasi</a><a href="#penggunaan">Cara pakai</a><a href="#arsitektur">Kode</a><a href="#modul">Semua modul</a><a href="#keamanan">Keamanan</a></nav>
</header>
<main>
<section id="mulai"><h2>1. Tentang Katsu Userbot</h2><p>Katsu Userbot adalah userbot Telegram berbasis Python/Pyrogram dengan sistem plugin. Perintah dijalankan dari akun Telegram yang telah masuk sebagai userbot; prefix bawaan umumnya <code>.</code> dan dapat berubah sesuai pengaturan akun.</p><div class="grid"><div class="panel"><h3>Inventaris sumber</h3><p><span class="stats">{len(paths)} modul</span> dan <span class="stats">{total_commands} nama command</span> terdeteksi dari decorator <code>PY.UBOT</code>, <code>PY.CMD</code>, atau <code>PY.INLINE</code>.</p></div><div class="panel"><h3>Ruang lingkup</h3><p>Fitur mencakup pengelolaan akun/grup, media, pencarian, AI, utilitas, permainan, voice chat, dan alat owner. Ketersediaan dapat dipengaruhi paket, role, API, atau dependensi.</p></div><div class="panel"><h3>Prinsip dokumentasi</h3><p>Setiap kartu modul menyebut berkas implementasi, teks bantuan yang ditulis pengembang, semua alias command, dan pola contoh.</p></div></div></section>
<section id="konfigurasi"><h2>2. Instalasi dan konfigurasi</h2><pre>git clone https://github.com/katsucodeid/katsuuserbot.git
cd katsuuserbot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp sample.env .env
# isi nilai di .env, lalu
python3 -m PyroUbot</pre><p>Salin <code>sample.env</code> ke <code>.env</code>, lalu isi kredensial yang diperlukan. Jangan commit <code>.env</code>, session, cookies, token, atau password. Struktur variabel dan nilai yang wajib mengikuti <code>sample.env</code>.</p></section>
<section id="penggunaan"><h2>3. Konvensi perintah</h2><div class="grid"><div class="panel"><h3>Format</h3><p>Ketik <code>.nama [argumen]</code>. Ganti titik dengan prefix akun bila sudah diubah. Tanda <code>[argumen]</code> berarti input tambahan yang opsional atau tergantung command.</p></div><div class="panel"><h3>Reply media</h3><p>Perintah yang mengolah media sering mengharuskan Anda membalas pesan foto, video, audio, dokumen, atau teks target terlebih dahulu.</p></div><div class="panel"><h3>Akses</h3><p>Command owner, admin, seller, broadcast, pembayaran, atau manajemen userbot dapat dibatasi oleh role dan hanya aman digunakan pada akun yang Anda kelola.</p></div></div><p class="notice"><strong>Penting:</strong> Contoh pada katalog adalah pola pemanggilan, bukan jaminan bahwa setiap command menerima argumen yang sama. Buka bantuan Telegram command/kategori bila tersedia, kemudian cek teks bantuan dan sumber modul yang dicantumkan pada kartunya.</p></section>
<section id="arsitektur"><h2>4. Dokumentasi kode</h2><div class="grid"><div class="panel"><h3>Bootstrap</h3><p><code>PyroUbot/__main__.py</code> menjalankan aplikasi. <code>PyroUbot/core/function/plugins.py</code> memuat berkas plugin dari folder modul.</p></div><div class="panel"><h3>Handler</h3><p>Modul mendeklarasikan handler memakai decorator seperti <code>@PY.UBOT("ping")</code>. String dengan pemisah <code>|</code> adalah alias dan ditampilkan sebagai command terpisah di katalog.</p></div><div class="panel"><h3>Metadata &amp; bantuan</h3><p><code>__MODULE__</code> menyediakan judul modul dan <code>__HELP__</code> menyediakan petunjuk. Dokumentasi ini membacanya secara statis; modul tidak diimpor saat halaman dibuat.</p></div><div class="panel"><h3>Penyimpanan</h3><p>Lapisan database berada di <code>PyroUbot/core/database/</code>. Gunakan helper variabel database per akun, bukan kredensial hard-code di modul.</p></div></div></section>
<section id="modul"><h2>5. Katalog semua modul</h2><p>Gunakan pencarian untuk memfilter nama modul, path, command, atau kata dari teks bantuannya. Klik modul untuk melihat referensi command lengkap.</p><label for="filter" class="muted">Cari modul atau command</label><input id="filter" class="search" type="search" placeholder="Contoh: ping, musik, pmpermit, group" autocomplete="off"><p id="result" class="muted" aria-live="polite">Menampilkan {len(paths)} modul.</p><div id="module-list">{''.join(cards)}</div></section>
<section id="keamanan"><h2>6. Penggunaan bertanggung jawab</h2><ul><li>Gunakan hanya pada akun, grup, konten, dan layanan yang Anda miliki atau memiliki izin untuk dikelola.</li><li>Jangan gunakan fitur otomasi, scraping, pengiriman massal, atau jaringan untuk spam, pelecehan, perusakan layanan, pengambilan data pribadi, atau pelanggaran aturan Telegram/layanan lain.</li><li>Simpan API key, cookie, session, dan kredensial di environment/secret manager. Jika kredensial pernah terekspos, cabut dan ganti segera.</li><li>Uji command yang menghapus, memblokir, broadcast, atau mengubah grup pada chat uji terlebih dahulu.</li></ul></section>
</main>
<footer>Dokumentasi dibuat dari source tree saat ini · Jalankan <code>python scripts_generate_docs_html.py</code> setelah mengubah modul.</footer>
<script>
const filter = document.querySelector('#filter'); const cards = [...document.querySelectorAll('.module')]; const result = document.querySelector('#result');
filter.addEventListener('input', () => {{ const query = filter.value.trim().toLowerCase(); let visible = 0; cards.forEach(card => {{ const match = !query || card.dataset.search.includes(query); card.hidden = !match; if (match) visible++; }}); result.textContent = `Menampilkan ${{visible}} dari ${{cards.length}} modul.`; }});
</script>
</body>
</html>'''
    OUTPUT.write_text(document, encoding="utf-8")
    print(f"generated={OUTPUT.relative_to(ROOT)} modules={len(paths)} commands={total_commands}")


if __name__ == "__main__":
    main()
