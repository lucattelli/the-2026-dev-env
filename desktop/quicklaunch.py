#!/usr/bin/env python3
"""Set the LXQt panel's quick launch buttons, keeping the rest of panel.conf.

Usage: quicklaunch.py [--check] PANEL_CONF DEFAULT_CONF DESKTOP_FILE...
Finds the panel plugin section with type=quicklaunch and makes its buttons
exactly the given .desktop files, in that order. If PANEL_CONF doesn't exist
yet (LXQt not started yet), starts from DEFAULT_CONF.
Exit status: 0 if the file changed, 1 if it already had these buttons, 2 if
there is no quick launch plugin in the panel. With --check nothing is
written: exit 0 if the buttons are already these, 1 if not.
"""
import re
import sys
from pathlib import Path

args = sys.argv[1:]
check = args[:1] == ["--check"]
if check:
    args = args[1:]
path = Path(args[0]).expanduser()
default = Path(args[1])
apps = args[2:]
if check and not path.exists():
    sys.exit(1)
if path.exists():
    lines = path.read_text().splitlines()
elif default.exists():
    lines = default.read_text().splitlines()
else:
    sys.exit(2)

# Sections, as (name, first line, end line).
heads = [(n, l.strip()[1:-1]) for n, l in enumerate(lines) if re.fullmatch(r"\[.*\]", l.strip())]
sections = [(name, start, heads[i + 1][0] if i + 1 < len(heads) else len(lines))
            for i, (start, name) in enumerate(heads)]
ql = next(((s, e) for _, s, e in sections
           if any(lines[n].strip() == "type=quicklaunch" for n in range(s + 1, e))), None)
if ql is None:
    sys.exit(1 if check else 2)
start, end = ql
body = lines[start + 1:end]
others = [l for l in body if not l.startswith("apps\\")]
want = [f"apps\\{i}\\desktop={a}" for i, a in enumerate(apps, 1)] + [f"apps\\size={len(apps)}"]
same = [l for l in body if l.startswith("apps\\")] == want
if check:
    sys.exit(0 if same else 1)
if same and path.exists():
    sys.exit(1)
# Keep the other keys (alignment, type…), buttons first, trailing blank kept.
others_keys = [l for l in others if l.strip()]
new_body = want + others_keys + ([""] if end < len(lines) else [])
lines[start + 1:end] = new_body
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text("\n".join(lines) + "\n")
sys.exit(0)
