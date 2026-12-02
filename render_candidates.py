#!/usr/bin/env python3
"""Render 3 original kitten candidates for the Cutest Kitten Picture Showdown.

All art is drawn from scratch with PIL vector shapes. No external images,
no kit assets, no reference copying. Rendered at 2x and downscaled for
smooth edges. Output: 1024x1024 PNGs in candidates/.
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "candidates")
os.makedirs(OUT, exist_ok=True)
S = 2048  # supersample size; final 1024

# ---- palette ----
CREAM = (255, 244, 224)
ORANGE = (244, 164, 96)
ORANGE_D = (222, 138, 66)
ORANGE_L = (252, 196, 138)
GINGER = (235, 150, 80)
TABBY = (198, 118, 52)
PINK = (244, 158, 168)
PINK_D = (230, 120, 135)
DARK = (74, 52, 40)
AMBER = (214, 138, 34)
GREEN = (122, 158, 88)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, top, bottom):
    img = Image.new("RGB", (size, size))
    d = ImageDraw.Draw(img)
    for y in range(size):
        d.line([(0, y), (size, y)], fill=lerp(top, bottom, y / size))
    return img


def soft_shadow(img, box, blur=40, color=(0, 0, 0, 90)):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box, fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def rrect(d, box, r, **kw):
    d.rounded_rectangle(box, radius=r, **kw)


def poly(d, pts, **kw):
    d.polygon(pts, **kw)


def fur_strokes(d, cx, cy, rx, ry, n, col, length=26, width=7):
    """Short strokes hugging an ellipse edge for a fluffy outline."""
    rnd = random.Random(7)
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        x = cx + rx * math.cos(a)
        y = cy + ry * math.sin(a)
        ang = a + math.pi / 2 + rnd.uniform(-0.35, 0.35)
        dx = math.cos(ang) * length
        dy = math.sin(ang) * length
        d.line([(x, y), (x + dx, y + dy)], fill=col, width=width)


def eye(d, cx, cy, r, iris=AMBER, happy=False):
    """Big glossy kitten eye. happy=True draws a closed smiling eye."""
    if happy:
        d.arc([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7],
              start=15, end=165, fill=DARK, width=16)
        return
    ellipse(d, cx, cy, r, r * 1.12, fill=(255, 255, 255))
    ellipse(d, cx, cy, r * 0.78, r * 0.88, fill=iris)
    ellipse(d, cx, cy + r * 0.05, r * 0.48, r * 0.58, fill=(38, 26, 18))
    ellipse(d, cx - r * 0.28, cy - r * 0.34, r * 0.22, r * 0.26,
            fill=(255, 255, 255))
    ellipse(d, cx + r * 0.30, cy + r * 0.30, r * 0.10, r * 0.12,
            fill=(255, 255, 255))
    # upper lid line
    d.arc([cx - r, cy - r * 1.12, cx + r, cy + r * 1.12],
          start=200, end=340, fill=DARK, width=10)


def ear(d, cx, cy, s, flip, inner=PINK):
    """Pointed kitten ear, s = size scale."""
    tip = (cx + (-s * 0.55 if flip else s * 0.55), cy - s * 1.05)
    base_l = (cx - s * 0.95, cy + s * 0.25)
    base_r = (cx + s * 0.95, cy + s * 0.25)
    poly(d, [tip, base_l, base_r], fill=ORANGE)
    poly(d, [(cx + (-s * 0.28 if flip else s * 0.28), cy - s * 0.62),
             (cx - s * 0.55, cy + s * 0.05),
             (cx + s * 0.55, cy + s * 0.05)], fill=inner)


def nose_mouth(d, cx, cy, s):
    poly(d, [(cx - s * 0.42, cy - s * 0.18), (cx + s * 0.42, cy - s * 0.18),
             (cx, cy + s * 0.38)], fill=PINK_D)
    d.arc([cx - s * 0.42, cy + s * 0.18, cx, cy + s * 0.85],
          start=0, end=180, fill=DARK, width=9)
    d.arc([cx, cy + s * 0.18, cx + s * 0.42, cy + s * 0.85],
          start=0, end=180, fill=DARK, width=9)


def whiskers(d, cx, cy, s, flip=1):
    for k, dy in enumerate((-0.28, 0.0, 0.28)):
        y0 = cy + s * dy
        d.line([(cx, y0), (cx + flip * s * 1.5, y0 + s * (0.22 - 0.14 * k))],
               fill=(255, 255, 255), width=7)


def forehead_stripes(d, cx, cy, s):
    for dx in (-0.42, 0.0, 0.42):
        d.line([(cx + s * dx, cy - s * 0.18), (cx + s * dx * 1.15, cy + s * 0.30)],
               fill=TABBY, width=13)


def blush(d, cx, cy, s):
    ellipse(d, cx, cy, s, s * 0.62, fill=(244, 158, 150, 110))


def yarn_ball(d, cx, cy, r):
    ellipse(d, cx, cy, r, r, fill=(214, 72, 84))
    for k in range(-2, 3):
        d.arc([cx - r, cy - r + k * r * 0.55, cx + r, cy + r + k * r * 0.55],
              start=200, end=340, fill=(178, 48, 60), width=8)
    # loose strand
    pts = []
    for t in range(0, 101):
        x = cx + r + t * 2.4
        y = cy + r * 0.75 + math.sin(t / 12.0) * 26 + t * 0.35
        pts.append((x, y))
    d.line(pts, fill=(214, 72, 84), width=9)


def dust_motes(d, rnd, n, w, h, col=(255, 240, 200)):
    for _ in range(n):
        x = rnd.uniform(0, w)
        y = rnd.uniform(0, h)
        r = rnd.uniform(3, 10)
        ellipse(d, x, y, r, r, fill=col + (rnd.randint(60, 140),)
                if len(col) == 3 else col)


# ============================================================
# Candidate A — "Sunbeam Nap": kitten curled asleep in a sunbeam
# ============================================================
def render_a():
    img = vgrad(S, (255, 214, 150), (238, 164, 104)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # sunbeam diagonal band
    beam = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon([(S * 0.05, S), (S * 0.55, 0), (S * 0.95, 0), (S * 0.45, S)],
               fill=(255, 238, 180, 70))
    beam = beam.filter(ImageFilter.GaussianBlur(60))
    img.alpha_composite(beam)
    d = ImageDraw.Draw(img)
    # rug
    soft_shadow(img, [S * 0.16, S * 0.70, S * 0.84, S * 0.90], blur=50)
    ellipse(d, S * 0.5, S * 0.80, S * 0.34, S * 0.115,
            fill=(196, 110, 88, 255), outline=(150, 74, 58), width=8)
    ellipse(d, S * 0.5, S * 0.80, S * 0.28, S * 0.085,
            fill=(222, 138, 104, 255))
    rnd = random.Random(11)
    dust_motes(d, rnd, 26, S, S)
    # curled body: big fluffy ball
    cx, cy = S * 0.5, S * 0.665
    soft_shadow(img, [cx - S * 0.26, cy + S * 0.10, cx + S * 0.26, cy + S * 0.20],
                blur=40)
    ellipse(d, cx, cy, S * 0.265, S * 0.175, fill=ORANGE)
    fur_strokes(d, cx, cy, S * 0.265, S * 0.175, 60, ORANGE_D)
    # tail wrapped around the front
    d.arc([cx - S * 0.30, cy - S * 0.16, cx + S * 0.30, cy + S * 0.20],
          start=200, end=345, fill=ORANGE, width=90)
    for a in (225, 255, 285, 315):
        x = cx + S * 0.285 * math.cos(math.radians(a))
        y = cy + S * 0.175 * math.sin(math.radians(a)) + S * 0.02
        d.line([(x, y - 40), (x, y + 40)], fill=TABBY, width=12)
    # head resting on paws, tilted
    hx, hy = cx - S * 0.02, cy - S * 0.115
    ear(d, hx - S * 0.115, hy - S * 0.075, S * 0.055, flip=True)
    ear(d, hx + S * 0.115, hy - S * 0.075, S * 0.055, flip=False)
    ellipse(d, hx, hy, S * 0.155, S * 0.125, fill=ORANGE)
    fur_strokes(d, hx, hy, S * 0.155, S * 0.125, 40, ORANGE_D)
    forehead_stripes(d, hx, hy - S * 0.085, S * 0.075)
    # closed happy eyes + sleepy face
    eye(d, hx - S * 0.062, hy - S * 0.01, S * 0.042, happy=True)
    eye(d, hx + S * 0.062, hy - S * 0.01, S * 0.042, happy=True)
    nose_mouth(d, hx, hy + S * 0.045, S * 0.045)
    blush(d, hx - S * 0.105, hy + S * 0.055, S * 0.032)
    blush(d, hx + S * 0.105, hy + S * 0.055, S * 0.032)
    # front paws tucked under chin
    ellipse(d, hx - S * 0.075, hy + S * 0.115, S * 0.055, S * 0.032,
            fill=ORANGE_L)
    ellipse(d, hx + S * 0.075, hy + S * 0.115, S * 0.055, S * 0.032,
            fill=ORANGE_L)
    # yarn ball beside the rug (kept fully inside the frame)
    yarn_ball(d, S * 0.815, S * 0.845, S * 0.045)
    return img


# ============================================================
# Candidate B — "Box Peek": kitten peeking out of a cardboard box
# ============================================================
def render_b():
    img = vgrad(S, (186, 224, 238), (240, 226, 198)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # soft wall + floor
    d.rectangle([0, S * 0.72, S, S], fill=(238, 214, 176, 255))
    d.line([(0, S * 0.72), (S, S * 0.72)], fill=(214, 182, 140), width=10)
    # bunting flags top corner
    for i, col in enumerate([(244, 120, 120), (250, 200, 90), (140, 200, 150),
                             (130, 170, 240), (244, 120, 120)]):
        x = S * (0.06 + i * 0.075)
        poly(d, [(x, S * 0.03), (x + S * 0.055, S * 0.03),
                 (x + S * 0.027, S * 0.085)], fill=col)
    d.line([(S * 0.03, S * 0.02), (S * 0.47, S * 0.02)],
           fill=(120, 90, 70), width=6)
    # kitten: big head + body rising from box
    cx = S * 0.5
    # tail peeking out right side
    d.arc([cx + S * 0.10, S * 0.60, cx + S * 0.42, S * 0.86],
          start=270, end=90, fill=ORANGE, width=80)
    d.line([(cx + S * 0.36, S * 0.66), (cx + S * 0.40, S * 0.72)],
           fill=TABBY, width=12)
    # body
    soft_shadow(img, [cx - S * 0.24, S * 0.80, cx + S * 0.24, S * 0.88],
                blur=40)
    ellipse(d, cx, S * 0.70, S * 0.185, S * 0.16, fill=ORANGE)
    ellipse(d, cx, S * 0.735, S * 0.115, S * 0.115, fill=CREAM)
    fur_strokes(d, cx, S * 0.70, S * 0.185, S * 0.16, 44, ORANGE_D)
    # head
    hx, hy = cx, S * 0.475
    ear(d, hx - S * 0.13, hy - S * 0.10, S * 0.075, flip=True)
    ear(d, hx + S * 0.13, hy - S * 0.10, S * 0.075, flip=False)
    ellipse(d, hx, hy, S * 0.175, S * 0.155, fill=ORANGE)
    fur_strokes(d, hx, hy, S * 0.175, S * 0.155, 46, ORANGE_D)
    forehead_stripes(d, hx, hy - S * 0.105, S * 0.09)
    # huge eyes looking up at the viewer
    eye(d, hx - S * 0.068, hy - S * 0.01, S * 0.052, iris=GREEN)
    eye(d, hx + S * 0.068, hy - S * 0.01, S * 0.052, iris=GREEN)
    nose_mouth(d, hx, hy + S * 0.055, S * 0.05)
    blush(d, hx - S * 0.118, hy + S * 0.06, S * 0.034)
    blush(d, hx + S * 0.118, hy + S * 0.06, S * 0.034)
    whiskers(d, hx - S * 0.15, hy + S * 0.05, S * 0.05, flip=-1)
    whiskers(d, hx + S * 0.15, hy + S * 0.05, S * 0.05, flip=1)
    # cardboard box in front
    box_top, box_bot = S * 0.74, S * 0.94
    soft_shadow(img, [cx - S * 0.30, S * 0.90, cx + S * 0.30, S * 0.965],
                blur=36)
    rrect(d, [cx - S * 0.29, box_top, cx + S * 0.29, box_bot], S * 0.02,
          fill=(198, 148, 96), outline=(150, 104, 60), width=8)
    # box flaps
    poly(d, [(cx - S * 0.29, box_top), (cx - S * 0.20, box_top - S * 0.055),
             (cx - S * 0.02, box_top), ], fill=(214, 168, 114))
    poly(d, [(cx + S * 0.29, box_top), (cx + S * 0.20, box_top - S * 0.055),
             (cx + S * 0.02, box_top)], fill=(214, 168, 114))
    # "fragile: cute" label — short, correct, small
    rrect(d, [cx - S * 0.115, S * 0.815, cx + S * 0.115, S * 0.875],
          S * 0.012, fill=(255, 250, 238), outline=(150, 104, 60), width=5)
    from PIL import ImageFont
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            int(S * 0.030))
    except OSError:
        font = ImageFont.load_default()
    d.text((cx, S * 0.845), "CUTE INSIDE", font=font, fill=(120, 80, 50),
           anchor="mm")
    # paws draped over the box edge
    ellipse(d, hx - S * 0.085, box_top + S * 0.012, S * 0.055, S * 0.030,
            fill=ORANGE_L)
    ellipse(d, hx + S * 0.085, box_top + S * 0.012, S * 0.055, S * 0.030,
            fill=ORANGE_L)
    # yarn ball on the floor, clear of the box edge
    yarn_ball(d, S * 0.135, S * 0.88, S * 0.05)
    return img


# ============================================================
# Candidate C — "Rainy Window": kitten at a rainy window, paw on glass
# ============================================================
def render_c():
    img = vgrad(S, (58, 74, 110), (28, 38, 66)).convert("RGBA")
    d = ImageDraw.Draw(img)
    # night sky + moon + rain outside
    rnd = random.Random(23)
    for _ in range(40):
        x = rnd.uniform(0, S)
        y = rnd.uniform(0, S * 0.55)
        r = rnd.uniform(2, 5)
        ellipse(d, x, y, r, r, fill=(255, 255, 220, 200))
    ellipse(d, S * 0.82, S * 0.13, S * 0.075, S * 0.075,
            fill=(250, 240, 200, 255))
    ellipse(d, S * 0.795, S * 0.115, S * 0.06, S * 0.06,
            fill=(58, 74, 110, 255))
    for _ in range(90):  # rain streaks
        x = rnd.uniform(0, S)
        y = rnd.uniform(0, S * 0.62)
        ln = rnd.uniform(30, 70)
        d.line([(x, y), (x - 12, y + ln)], fill=(170, 200, 235, 130), width=5)
    # window frame
    frame = (S * 0.06, S * 0.06, S * 0.94, S * 0.72)
    rrect(d, frame, S * 0.015, outline=(232, 214, 180), width=26)
    d.line([(S * 0.5, S * 0.06), (S * 0.5, S * 0.72)],
           fill=(232, 214, 180), width=18)
    d.line([(S * 0.06, S * 0.39), (S * 0.94, S * 0.39)],
           fill=(232, 214, 180), width=18)
    # raindrops on the glass
    for _ in range(46):
        x = rnd.uniform(S * 0.10, S * 0.90)
        y = rnd.uniform(S * 0.10, S * 0.66)
        r = rnd.uniform(6, 16)
        ellipse(d, x, y, r, r * 1.25, fill=(200, 220, 245, 90),
                outline=(230, 240, 255, 160), width=3)
    # warm lamp glow bottom-left inside
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([S * 0.02, S * 0.55, S * 0.55, S * 1.05],
               fill=(255, 190, 110, 60))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)
    # windowsill
    rrect(d, [S * 0.04, S * 0.72, S * 0.96, S * 0.78], S * 0.012,
          fill=(222, 196, 158), outline=(180, 150, 110), width=6)
    # kitten sitting on the sill, facing viewer, one paw on the glass
    cx, cy = S * 0.52, S * 0.60
    soft_shadow(img, [cx - S * 0.20, S * 0.70, cx + S * 0.20, S * 0.74],
                blur=30)
    # body
    ellipse(d, cx, cy, S * 0.155, S * 0.13, fill=ORANGE)
    ellipse(d, cx, cy + S * 0.035, S * 0.095, S * 0.095, fill=CREAM)
    fur_strokes(d, cx, cy, S * 0.155, S * 0.13, 40, ORANGE_D)
    # tail curled around base
    d.arc([cx - S * 0.22, cy - S * 0.02, cx + S * 0.22, cy + S * 0.16],
          start=180, end=360, fill=ORANGE, width=64)
    # head
    hx, hy = cx, cy - S * 0.175
    ear(d, hx - S * 0.105, hy - S * 0.08, S * 0.06, flip=True)
    ear(d, hx + S * 0.105, hy - S * 0.08, S * 0.06, flip=False)
    ellipse(d, hx, hy, S * 0.14, S * 0.125, fill=ORANGE)
    fur_strokes(d, hx, hy, S * 0.14, S * 0.125, 38, ORANGE_D)
    forehead_stripes(d, hx, hy - S * 0.085, S * 0.07)
    eye(d, hx - S * 0.055, hy - S * 0.005, S * 0.042, iris=AMBER)
    eye(d, hx + S * 0.055, hy - S * 0.005, S * 0.042, iris=AMBER)
    nose_mouth(d, hx, hy + S * 0.045, S * 0.04)
    blush(d, hx - S * 0.095, hy + S * 0.05, S * 0.026)
    blush(d, hx + S * 0.095, hy + S * 0.05, S * 0.026)
    whiskers(d, hx - S * 0.12, hy + S * 0.04, S * 0.04, flip=-1)
    whiskers(d, hx + S * 0.12, hy + S * 0.04, S * 0.04, flip=1)
    # raised paw pressed to the glass (upper left of kitten)
    px, py = hx - S * 0.145, hy - S * 0.02
    ellipse(d, px, py, S * 0.045, S * 0.038, fill=ORANGE_L,
            outline=ORANGE_D, width=5)
    for k in range(3):
        d.line([(px - S * 0.02 + k * S * 0.02, py - S * 0.01),
                (px - S * 0.02 + k * S * 0.02, py + S * 0.02)],
               fill=TABBY, width=4)
    # tiny potted plant on the sill, right side
    rrect(d, [S * 0.80, S * 0.665, S * 0.875, S * 0.72], S * 0.008,
          fill=(196, 110, 88))
    for ang in (-40, -15, 10, 35):
        x2 = S * 0.8375 + math.sin(math.radians(ang)) * S * 0.05
        y2 = S * 0.665 - math.cos(math.radians(ang)) * S * 0.055
        d.line([(S * 0.8375, S * 0.665), (x2, y2)], fill=GREEN, width=12)
    return img


def main():
    for name, fn in (("cand-a", render_a), ("cand-b", render_b),
                     ("cand-c", render_c)):
        img = fn().convert("RGB").resize((1024, 1024), Image.LANCZOS)
        path = os.path.join(OUT, f"{name}.png")
        img.save(path, optimize=True)
        print(name, path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
