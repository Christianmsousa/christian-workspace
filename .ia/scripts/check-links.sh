#!/usr/bin/env bash
# Fails when AGENTS.md or .ia/ reference a file that does not exist.
# Fenced code blocks are ignored (templates). Checks (1) relative markdown links, (2) backticked repo paths starting with .ia/, docs/ or .spec/.
set -euo pipefail
cd "$(dirname "$0")/../.."
python3 - <<'PY'
import os, re, sys
files = ["AGENTS.md"]
for root, _, names in os.walk(".ia"):
    if "/memory/active" in root:
        continue
    files += [os.path.join(root, n) for n in names if n.endswith((".md", ".mdc"))]
link = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
tick = re.compile(r"`((?:\.ia|docs|\.spec)/[A-Za-z0-9_./*{}<>-]+)`")
bad = []
for f in files:
    text = re.sub(r"```.*?```", "", open(f, encoding="utf-8").read(), flags=re.S)
    base = os.path.dirname(f)
    for m in link.finditer(re.sub(r"`[^`\n]*`", "", text)):
        t = m.group(1)
        if t.startswith(("http://", "https://", "mailto:")):
            continue
        if not os.path.exists(os.path.normpath(os.path.join(base, t))):
            bad.append((f, t))
    for m in tick.finditer(text):
        t = m.group(1).rstrip("/")
        if any(c in t for c in "*{}<>"):
            continue
        if not os.path.exists(t):
            bad.append((f, t))
for f, t in bad:
    print(f"UNRESOLVED {t}  (in {f})")
print(f"{len(files)} files checked, {len(bad)} unresolved")
sys.exit(1 if bad else 0)
PY
