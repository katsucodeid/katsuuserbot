from __future__ import annotations
import re
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
REPO = ROOT
MODULES = REPO / 'PyroUbot' / 'modules'
OUT = REPO / 'docs' / 'modules-usage.md'

DECORATOR_PATTERNS = [
    re.compile(r"@PY\.(?:UBOT|CMD)\(\s*['\"]([^'\"]+)['\"]"),
    re.compile(r"@PY\.INLINE\(\s*['\"]([^'\"]+)['\"]"),
]

def extract_commands(text: str) -> list[str]:
    cmds = []
    for pat in DECORATOR_PATTERNS:
        cmds.extend(pat.findall(text))
    cleaned = []
    for c in cmds:
        c = c.strip()
        if not c or any(ch in c for ch in [" ", "\\n", "\\t"]):
            continue
        cleaned.append(c)
    return sorted(set(cleaned))


def build_example(cmd: str) -> str:
    if cmd in {"pmpermit"}:
        return f"`.<prefix>{cmd} on`"
    if cmd in {"setpm"}:
        return "`.<prefix>setpm limit 5`"
    if cmd in {"ok", "no"}:
        return f"`.<prefix>{cmd}` (balas/chat target)"
    return f"`.<prefix>{cmd}`"


def main() -> None:
    module_rows = []
    all_cmds = defaultdict(list)

    for file in sorted(MODULES.glob('*.py')):
        text = file.read_text(encoding='utf-8', errors='ignore')
        commands = extract_commands(text)
        if not commands:
            continue
        module_rows.append((file.name, commands))
        for c in commands:
            all_cmds[c].append(file.name)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('w', encoding='utf-8') as f:
        f.write('# Referensi Command Semua Module\n\n')
        f.write('Dokumen ini dibuat otomatis dari decorator command di folder `PyroUbot/modules`.\n\n')
        f.write('## Format Umum\n')
        f.write('- Prefix default: `.` (bisa berubah lewat fitur prefix).\n')
        f.write('- Ganti `<prefix>` dengan prefix Anda sendiri.\n\n')
        f.write('## Contoh Khusus PM Permit\n')
        f.write('- Bantuan untuk PM Permit: `.<prefix>help pmpermit`\n')
        f.write('- `.<prefix>pmpermit on` / `.<prefix>pmpermit off`\n')
        f.write('- `.<prefix>ok` untuk izinkan PM\n')
        f.write('- `.<prefix>no` untuk tolak PM\n')
        f.write('- `.<prefix>setpm limit 5` untuk warning limit\n')
        f.write('- `.<prefix>setpm text Halo {mention} | warning {warn}`\n')
        f.write('- `.<prefix>setpm pic https://contoh-link-gambar.jpg`\n\n')

        f.write('## Daftar Module + Contoh Penggunaan\n\n')
        for mod, cmds in module_rows:
            f.write(f'### `{mod}`\n')
            for c in cmds:
                f.write(f'- **{c}** → contoh: {build_example(c)}\n')
            f.write('\n')

        f.write('## Verifikasi\n')
        f.write('- Dokumen ini tervalidasi dengan skrip pemeriksaan command.\n')
        f.write('- Jalankan: `python scripts_verify_module_commands.py`\n')

if __name__ == '__main__':
    main()
