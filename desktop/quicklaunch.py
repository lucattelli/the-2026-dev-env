#!/usr/bin/env python3
"""Set the LXQt panel's quick launch buttons, keeping the rest of panel.conf.

Usage: quicklaunch.py [--check] PANEL_CONF DEFAULT_CONF[:DEFAULT_CONF...] DESKTOP_FILE...

LXQt (2.x) keeps in the user's panel.conf only what differs from the system
defaults: the panel's plugin list and the default buttons may be only there.
DEFAULT_CONF lists them in order of priority, colon-separated (Debian:
/etc/xdg/lxqt/panel.conf before /usr/share/lxqt/panel.conf). So both are read: the quick launch plugin is the
first entry of panel1's plugin list whose type is quicklaunch, and its
buttons become exactly the given .desktop files, in that order, written to
PANEL_CONF (the section is created there if needed).

Exit status: 0 if the file changed, 1 if it already had these buttons, 2 if
the panel has no quick launch plugin. With --check nothing is written: 0 if
the buttons are already these, 1 if not.
"""
import re
import sys
from pathlib import Path


def parse(lines):
    """Sections as {name: (start line, end line, {key: value})}."""
    heads = [(n, l.strip()[1:-1]) for n, l in enumerate(lines)
             if re.fullmatch(r"\[.*\]", l.strip())]
    out = {}
    for i, (start, name) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else len(lines)
        keys = {}
        for l in lines[start + 1:end]:
            if "=" in l:
                k, v = l.split("=", 1)
                keys[k.strip()] = v.strip()
        out[name] = (start, end, keys)
    return out


def get(sections, fallback, section, key):
    for s in (sections, *fallback):
        if section in s and key in s[section][2]:
            return s[section][2][key]
    return None


def buttons(sections, fallback, section):
    """The section's buttons, from the user file if it has any, else the default."""
    for s in (sections, *fallback):
        if section in s:
            keys = s[section][2]
            if "apps\\size" in keys:
                n = int(keys["apps\\size"] or 0)
                return [keys.get(f"apps\\{i}\\desktop") for i in range(1, n + 1)]
    return []


args = sys.argv[1:]
check = args[:1] == ["--check"]
if check:
    args = args[1:]
path, apps = Path(args[0]).expanduser(), args[2:]
lines = path.read_text().splitlines() if path.exists() else []
user = parse(lines)
base = [parse(Path(d).read_text().splitlines()) for d in args[1].split(":") if d and Path(d).is_file()]

plugins = get(user, base, "panel1", "plugins") or ""
plugins = [p.strip().strip('"') for p in plugins.split(",") if p.strip()]
ql = next((p for p in plugins if get(user, base, p, "type") == "quicklaunch"), None)
if ql is None:
    sys.exit(1 if check else 2)

same = buttons(user, base, ql) == apps
if check:
    sys.exit(0 if same else 1)
if same and ql in user and "apps\\size" in user[ql][2]:
    sys.exit(1)

want = [f"apps\\{i}\\desktop={a}" for i, a in enumerate(apps, 1)] + [f"apps\\size={len(apps)}"]
if ql in user:
    start, end, _ = user[ql]
    rest = [l for l in lines[start + 1:end] if l.strip() and not l.startswith("apps\\")]
    if not any(l.startswith("type=") for l in rest):
        rest.append("type=quicklaunch")
    lines[start + 1:end] = want + rest + ([""] if end < len(lines) else [])
else:
    if lines and lines[-1].strip():
        lines.append("")
    lines += [f"[{ql}]"] + want + ["type=quicklaunch"]
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text("\n".join(lines) + "\n")
