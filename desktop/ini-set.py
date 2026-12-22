#!/usr/bin/env python3
"""Set keys in an INI file the way Qt and GTK read them, keeping the rest.

Usage: ini-set.py FILE SECTION KEY VALUE [SECTION KEY VALUE ...]
Exit status: 0 if the file changed, 1 if every key already had its value
(like write_root in devenv-setup). Values are written as given.
"""
import sys
from pathlib import Path

path = Path(sys.argv[1]).expanduser()
args = sys.argv[2:]
if not args or len(args) % 3:
    sys.exit("usage: ini-set.py FILE SECTION KEY VALUE [SECTION KEY VALUE ...]")
lines = path.read_text().splitlines() if path.exists() else []
changed = False
for i in range(0, len(args), 3):
    section, key, value = args[i:i + 3]
    want = f"{key}={value}"
    start = next((n for n, l in enumerate(lines) if l.strip() == f"[{section}]"), None)
    if start is None:
        if lines and lines[-1].strip():
            lines.append("")
        lines += [f"[{section}]", want]
        changed = True
        continue
    end = next((n for n in range(start + 1, len(lines)) if lines[n].startswith("[")), len(lines))
    for n in range(start + 1, end):
        if lines[n].split("=", 1)[0].strip() == key:
            if lines[n] != want:
                lines[n] = want
                changed = True
            break
    else:
        at = end
        while at > start + 1 and not lines[at - 1].strip():
            at -= 1
        lines.insert(at, want)
        changed = True
if changed:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n")
sys.exit(0 if changed else 1)
