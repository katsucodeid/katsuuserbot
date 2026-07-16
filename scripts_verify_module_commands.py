from pathlib import Path
import re

modules = Path('PyroUbot/modules')
usage = Path('docs/modules-usage.md').read_text(encoding='utf-8', errors='ignore')
pat = re.compile(r"@PY\.(?:UBOT|CMD|INLINE)\(\s*['\"]([^'\"]+)['\"]")
missing=[]
count=0
for f in sorted(modules.glob('*.py')):
    txt=f.read_text(encoding='utf-8', errors='ignore')
    cmds=sorted({alias.strip() for raw in pat.findall(txt) for alias in raw.split('|') if alias.strip() and ' ' not in alias})
    for c in cmds:
        count+=1
        if f"**{c}**" not in usage:
            missing.append((f.name,c))

print(f"total_commands={count}")
if missing:
    print('missing_examples=')
    for m,c in missing[:30]:
        print(m,c)
    raise SystemExit(1)
print('all_commands_have_examples=true')
