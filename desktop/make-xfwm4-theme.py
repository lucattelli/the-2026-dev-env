#!/usr/bin/env python3
"""Write the devenv xfwm4 theme (window title bars and borders) at a scale.

Usage: make-xfwm4-theme.py SCALE OUTDIR   e.g. 1.5 ~/.local/share/themes/devenv/xfwm4

xfwm4 doesn't scale themes with the screen DPI, so devenv-setup runs this
with the scale from the host profile (SCREEN_DPI / 96). Needs Pillow.
Ardósia palette: surface #1e1e27, line #2b2b37, text #e7e6ef, accent #9d8cff.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

scale = float(sys.argv[1].replace(",", "."))  # tolerate a pt_BR decimal comma
out = Path(sys.argv[2]).expanduser()
out.mkdir(parents=True, exist_ok=True)

def px(v):
    return max(1, round(v * scale))

H = px(30)          # title bar height
B = px(3)           # side and bottom border
R = px(8)           # top corner radius
D = px(12)          # button dot diameter
BTN = px(26)        # button cell width
SS = 4              # supersampling for antialiased shapes

THEME = {
    "active":   {"bg": "#1e1e27", "line": "#2b2b37"},
    "inactive": {"bg": "#191920", "line": "#22222c"},
}
BUTTONS = {
    # state: (dot, glyph or None)
    "close": {"active": ("#9d8cff", None), "prelight": ("#b4a8ff", "#15151b"),
              "pressed": ("#8a78f0", "#15151b"), "inactive": ("#3b3b4a", None)},
    "other": {"active": ("#3b3b4a", None), "prelight": ("#55556a", "#e7e6ef"),
              "pressed": ("#4a4a5c", "#e7e6ef"), "inactive": ("#2f2f3b", None)},
}

def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def write_xpm(img, path):
    """RGBA image -> XPM; pixels with alpha < 128 become None (shaped frame)."""
    img = img.convert("RGBA")
    w, h = img.size
    pix = img.load()
    colors, rows = {}, []
    for y in range(h):
        row = []
        for x in range(w):
            r, g, b, a = pix[x, y]
            key = None if a < 128 else "#%02x%02x%02x" % (r, g, b)
            colors.setdefault(key, None)
            row.append(key)
        rows.append(row)
    chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&*+-./:;<=>?@[]^_`{|}~"
    keys = list(colors)
    cpp = 1 if len(keys) <= len(chars) else 2
    def code(i):
        return chars[i] if cpp == 1 else chars[i // len(chars)] + chars[i % len(chars)]
    codes = {k: code(i) for i, k in enumerate(keys)}
    lines = ["/* XPM */", "static char *img[] = {", f'"{w} {h} {len(keys)} {cpp}",']
    for k in keys:
        lines.append(f'"{codes[k]} c {"None" if k is None else k}",')
    for i, row in enumerate(rows):
        lines.append('"' + "".join(codes[k] for k in row) + '"' + ("," if i < h - 1 else ""))
    lines.append("};")
    path.write_text("\n".join(lines) + "\n")

def solid(w, h, state, outline_sides=""):
    t = THEME[state]
    img = Image.new("RGBA", (w, h), rgb(t["bg"]) + (255,))
    d = ImageDraw.Draw(img)
    line = rgb(t["line"]) + (255,)
    if "t" in outline_sides: d.line([(0, 0), (w - 1, 0)], fill=line)
    if "b" in outline_sides: d.line([(0, h - 1), (w - 1, h - 1)], fill=line)
    if "l" in outline_sides: d.line([(0, 0), (0, h - 1)], fill=line)
    if "r" in outline_sides: d.line([(w - 1, 0), (w - 1, h - 1)], fill=line)
    return img

def corner(state, side):
    """Top corner of the title bar, rounded, with the outline on the curve."""
    t = THEME[state]
    w, h = R, H
    big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    box = [0, 0, 2 * R * SS, 2 * R * SS + h * SS] if side == "left" else [-R * SS, 0, R * SS, 2 * R * SS + h * SS]
    d.rounded_rectangle(box, radius=R * SS, fill=rgb(t["line"]) + (255,))
    inner = [SS, SS, box[2] - SS, box[3]] if side == "left" else [box[0] + SS, SS, R * SS - SS, box[3]]
    d.rounded_rectangle(inner, radius=R * SS - SS, fill=rgb(t["bg"]) + (255,))
    img = big.resize((w, h), Image.LANCZOS)
    # flatten partial alpha over the background so the XPM stays crisp
    flat = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    src = img.load(); dst = flat.load(); bg = rgb(t["bg"])
    for y in range(h):
        for x in range(w):
            r, g, b, a = src[x, y]
            if a >= 96:
                k = a / 255
                dst[x, y] = (round(r * k + bg[0] * (1 - k)), round(g * k + bg[1] * (1 - k)), round(b * k + bg[2] * (1 - k)), 255)
    # keep the side outline straight below the curve
    d = ImageDraw.Draw(flat)
    x = 0 if side == "left" else w - 1
    d.line([(x, R), (x, h - 1)], fill=rgb(t["line"]) + (255,))
    return flat

def glyph(d, name, cx, cy, r, color):
    lw = max(SS, round(1.4 * scale * SS))
    a = r * 0.45
    if name == "close":
        d.line([(cx - a, cy - a), (cx + a, cy + a)], fill=color, width=lw)
        d.line([(cx - a, cy + a), (cx + a, cy - a)], fill=color, width=lw)
    elif name in ("hide",):
        d.line([(cx - a, cy), (cx + a, cy)], fill=color, width=lw)
    elif name in ("maximize", "maximize-toggled"):
        if name == "maximize":
            d.rectangle([cx - a, cy - a, cx + a, cy + a], outline=color, width=lw)
        else:
            s = a * 0.8
            d.rectangle([cx - s + lw, cy - s - lw, cx + s + lw, cy + s - lw], outline=color, width=lw)
            d.rectangle([cx - s - lw, cy - s + lw, cx + s - lw, cy + s + lw], outline=color, width=lw)
    else:  # menu, shade, stick
        d.ellipse([cx - lw, cy - lw, cx + lw, cy + lw], fill=color)

def button(name, state):
    kind = "close" if name == "close" else "other"
    title_state = "inactive" if state == "inactive" else "active"
    dot, gl = BUTTONS[kind][state]
    w, h = BTN, H
    big = Image.new("RGBA", (w * SS, h * SS), rgb(THEME[title_state]["bg"]) + (255,))
    d = ImageDraw.Draw(big)
    cx, cy, r = w * SS / 2, h * SS / 2, D * SS / 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb(dot))
    if gl:
        glyph(d, name, cx, cy, r, rgb(gl))
    img = big.resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(img).line([(0, 0), (w - 1, 0)], fill=rgb(THEME[title_state]["line"]) + (255,))
    return img

for state in ("active", "inactive"):
    for i in range(1, 6):
        write_xpm(solid(1, H, state, "t"), out / f"title-{i}-{state}.xpm")
    write_xpm(corner(state, "left"), out / f"top-left-{state}.xpm")
    write_xpm(corner(state, "right"), out / f"top-right-{state}.xpm")
    write_xpm(solid(B, 1, state, "l"), out / f"left-{state}.xpm")
    write_xpm(solid(B, 1, state, "r"), out / f"right-{state}.xpm")
    write_xpm(solid(1, B, state, "b"), out / f"bottom-{state}.xpm")
    write_xpm(solid(B, B, state, "lb"), out / f"bottom-left-{state}.xpm")
    write_xpm(solid(B, B, state, "rb"), out / f"bottom-right-{state}.xpm")

for name in ("close", "hide", "maximize", "maximize-toggled", "menu", "shade", "shade-toggled", "stick", "stick-toggled"):
    for state in ("active", "inactive", "prelight", "pressed"):
        write_xpm(button(name, state), out / f"{name}-{state}.xpm")

(out / "themerc").write_text(f"""# devenv xfwm4 theme, scale {scale:g} (written by make-xfwm4-theme.py)
active_text_color=#e7e6ef
inactive_text_color=#6e6c80
button_offset={px(6)}
button_spacing={px(2)}
full_width_title=true
title_shadow_active=false
title_shadow_inactive=false
title_vertical_offset_active=0
title_vertical_offset_inactive=0
""")
print(f"xfwm4 theme at scale {scale:g}: title {H}px, borders {B}px -> {out}")
