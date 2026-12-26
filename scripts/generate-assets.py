"""Generate Islamic-green placeholder images for the invitation.

Run:  python3 scripts/generate-assets.py
All output is original/generated placeholder content (no third-party photos):
emerald gradients + gold mihrab arch + eight-point star (girih) motif + crescent.
Replace files in assets/images/ with real photos when ready (keep file names).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), "..")
IMG_DIR = os.path.join(ROOT, "assets", "images")
os.makedirs(IMG_DIR, exist_ok=True)

GOLD = (201, 168, 106)
GOLD_LIGHT = (240, 220, 174)
CREAM = (244, 249, 238)


def font(size):
    candidates = [
        "/System/Library/Fonts/Supplemental/Georgia.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default(size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(w, h, top, bottom):
    """Smooth diagonal gradient via a small tile upscaled with bicubic resize."""
    s = 160
    small = Image.new("RGB", (s, s))
    px = small.load()
    for y in range(s):
        for x in range(s):
            t = min(1.0, y / (s - 1) * 0.85 + x / (s - 1) * 0.35)
            px[x, y] = lerp(top, bottom, t)
    return small.resize((w, h), Image.BICUBIC)


def star_points(cx, cy, r_outer, r_inner, rot=0.0):
    pts = []
    for i in range(16):
        r = r_outer if i % 2 == 0 else r_inner
        a = rot + i * math.pi / 8
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def eight_point_star(draw, cx, cy, r, color, width=3):
    """Two overlapping squares -> classic Islamic eight-point star outline."""
    for rot in (0.0, math.pi / 4):
        pts = []
        for k in range(4):
            a = rot + math.pi / 4 + k * math.pi / 2
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        draw.polygon(pts, outline=color, width=width)
    draw.ellipse([cx - r * 0.16, cy - r * 0.16, cx + r * 0.16, cy + r * 0.16], fill=color)


def star_pattern(draw, w, h, rng):
    """Sparse girih star pattern across the background."""
    step = 150
    for gy in range(-step // 2, h + step, step):
        for gx in range(-step // 2, w + step, step):
            jx, jy = gx + rng.randint(-16, 16), gy + rng.randint(-16, 16)
            s = rng.randint(26, 44)
            alpha_col = (240, 220, 174, rng.randint(16, 42))
            eight_point_star(draw, jx, jy, s, alpha_col, width=2)


def crescent(img, cx, cy, r, color):
    tile = Image.new("RGBA", (r * 2, r * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.ellipse([0, 0, r * 2, r * 2], fill=color + (235,))
    d.ellipse([int(r * 0.72), int(r * -0.18), int(r * 2.32), int(r * 1.42)], fill=(0, 0, 0, 0))
    img.paste(tile, (int(cx - r), int(cy - r)), tile)


def arch(draw, w, h):
    """Double gold mihrab arch outline centred on the canvas."""
    cx = w // 2
    aw = int(min(w, h) * 0.36)
    top = int(h * 0.10)
    bottom = int(h * 0.92)
    for inset, col, wd in [(0, GOLD + (220,), 5), (26, GOLD_LIGHT + (170,), 2)]:
        x0, x1 = cx - aw + inset, cx + aw - inset
        ry = int((aw - inset) * 1.05)
        spring_y = top + inset + ry
        # round arch: parametric half-ellipse from left springing point to right
        arc_pts = [
            (
                cx + (aw - inset) * math.cos(math.radians(a)),
                spring_y + ry * math.sin(math.radians(a)),
            )
            for a in range(180, 361, 3)
        ]
        draw.line(arc_pts, fill=col, width=wd, joint="curve")
        draw.line([(x0, spring_y), (x0, bottom)], fill=col, width=wd)
        draw.line([(x1, spring_y), (x1, bottom)], fill=col, width=wd)
        draw.line([(x0, bottom), (x1, bottom)], fill=col, width=wd)


def bokeh(draw, w, h, rng, n=16):
    for _ in range(n):
        r = rng.randint(6, 40)
        x, y = rng.randint(-20, w), rng.randint(-20, h)
        shade = rng.randint(210, 250)
        draw.ellipse([x - r, y - r, x + r, y + r], outline=(shade, shade, 205, rng.randint(28, 65)), width=2)


def leaves(draw, w, h, rng, n=22):
    for _ in range(n):
        x, y = rng.randint(0, w), rng.choice([rng.randint(0, 80), rng.randint(h - 80, h)])
        lw, lh = rng.randint(28, 76), rng.randint(10, 20)
        col = rng.choice([(46, 102, 78), (125, 155, 118), (201, 168, 106)])
        draw.ellipse([x, y, x + lw, y + lh], fill=col + (90,))


def poster(filename, w, h, top, bottom, initials, seed):
    rng = random.Random(seed)
    img = gradient(w, h, top, bottom).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")

    star_pattern(d, w, h, rng)
    arch(d, w, h)
    bokeh(d, w, h, rng)
    leaves(d, w, h, rng)

    cx, cy = w // 2, int(h * 0.42)
    crescent(img, cx, int(h * 0.21), int(min(w, h) * 0.055), GOLD)
    d = ImageDraw.Draw(img, "RGBA")
    eight_point_star(d, cx, cy - int(min(w, h) * 0.155), int(min(w, h) * 0.045), GOLD + (235,), width=4)

    f_big = font(int(min(w, h) * 0.22))
    f_small = font(int(min(w, h) * 0.05))
    tw = d.textlength(initials, font=f_big)
    d.text(((w - tw) / 2, cy - int(min(w, h) * 0.10)), initials, font=f_big, fill=CREAM + (255,))
    label = "A  &  L"
    tw2 = d.textlength(label, font=f_small)
    d.text(((w - tw2) / 2, cy + int(min(w, h) * 0.16)), label, font=f_small, fill=GOLD_LIGHT + (255,))

    img.convert("RGB").save(os.path.join(IMG_DIR, filename), quality=88)
    print("image:", filename)


# Emerald palettes matching the Islamic-green theme
poster("cover.jpg", 1080, 1350, (28, 92, 70), (10, 46, 34), "A&L", 11)
poster("hero.jpg", 1080, 1350, (44, 112, 84), (15, 61, 46), "A&L", 12)
poster("groom.jpg", 900, 1200, (58, 110, 88), (20, 64, 48), "A", 13)
poster("bride.jpg", 900, 1200, (66, 124, 96), (24, 72, 54), "L", 14)
poster("closing.jpg", 1080, 1350, (38, 100, 76), (12, 52, 39), "A&L", 15)

palettes = [
    ((52, 118, 90), (16, 60, 46)),
    ((92, 140, 108), (30, 76, 56)),
    ((40, 104, 80), (12, 52, 39)),
    ((74, 128, 98), (22, 68, 50)),
    ((104, 152, 116), (36, 84, 62)),
    ((48, 112, 86), (14, 56, 43)),
    ((84, 136, 104), (26, 72, 54)),
    ((44, 108, 82), (12, 50, 37)),
]
for i, (t, b) in enumerate(palettes, 1):
    w, h = (900, 1150) if i % 3 else (1150, 900)
    poster(f"gallery-0{i}.jpg", w, h, t, b, "A&L", 20 + i)

print("Done. QRIS placeholder & music are reused from ../Simple-brown (replace with real assets).")
