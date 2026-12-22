#!/usr/bin/env python3
"""Write the devenv wallpaper: Ardósia background with two soft glows.

Usage: make-wallpaper.py OUT.png [WIDTH HEIGHT]   (default 3840x2400)
Needs Pillow. Drawn small and blurred, then scaled up, with a little noise
so the dark gradient doesn't band.
"""
import random, sys
from PIL import Image, ImageDraw, ImageFilter

out = sys.argv[1]
W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (3840, 2400)
w, h = W // 8, H // 8
base = Image.new("RGB", (w, h), (21, 21, 27))           # #15151b
glow = Image.new("RGB", (w, h), (0, 0, 0))
d = ImageDraw.Draw(glow)
d.ellipse([w * 0.55, h * 0.45, w * 1.35, h * 1.45], fill=(157, 140, 255))   # lavender, low right
d.ellipse([-w * 0.35, -h * 0.55, w * 0.40, h * 0.35], fill=(90, 96, 140))   # slate blue, top left
glow = glow.filter(ImageFilter.GaussianBlur(radius=w * 0.12))
img = Image.blend(base, glow, 0.16)
img = img.resize((W, H), Image.BICUBIC)
noise = Image.effect_noise((W, H), 6).convert("RGB")
img = Image.blend(img, noise, 0.012)
img.save(out)
print(f"wallpaper {W}x{H} -> {out}")
