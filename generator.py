#!/usr/bin/env python3
"""Render the Friday 4 December 2026 world-news front page.

Dense newspaper front page, 1024x1024, drawn from
stories-2026-12-04.json (54 verified stories, all first reported
Friday 4 December 2026). Deterministic: no randomness, no timestamps,
no network. Output is entry.png next to this script.
"""
import json
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "..", "news-image-generator",
                         "stories-2026-12-04.json")
OUT_PATH = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (247, 242, 231)
PAPER_DARK = (238, 231, 214)
INK = (26, 26, 26)
RED = (178, 32, 42)
BLUE = (31, 68, 120)
GOLD = (176, 132, 30)
GREY = (96, 92, 84)
RULE = (60, 58, 52)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
COND = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf"
COND_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def fit_text(draw, text, fnt, max_w, max_lines):
    """Wrap text, truncating with an ellipsis to max_lines."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + "...", font=fnt) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip() + "..."
    return lines


def hline(draw, x0, x1, y, fill=RULE, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def section_head(draw, x, y, w, text, size=13):
    fnt = font(SANS_B, size)
    draw.text((x, y), text, font=fnt, fill=RED)
    hline(draw, x, x + w, y + size + 4, fill=RED, width=2)
    return y + size + 8

# ---------------------------------------------------------------------------
# Illustrations: detailed flat-vector scenes, one per story visual type.
# Each draws inside (x, y, w, h) with a tinted sky and a ground line.
# ---------------------------------------------------------------------------

def scene_bg(draw, x, y, w, h, sky, ground):
    draw.rectangle([x, y, x + w, y + h], fill=sky)
    gy = y + int(h * 0.72)
    draw.rectangle([x, gy, x + w, y + h], fill=ground)
    return gy


def person(draw, cx, gy, s, shirt, skin=(232, 190, 150), hair=(40, 32, 24)):
    """A seated/standing figure: head, torso, arms. s = scale."""
    r = 7 * s
    draw.ellipse([cx - r, gy - 34 * s, cx + r, gy - 20 * s], fill=skin)
    draw.arc([cx - r, gy - 36 * s, cx + r, gy - 24 * s], 180, 360, fill=hair, width=max(2, int(3 * s)))
    draw.polygon([(cx - 11 * s, gy - 19 * s), (cx + 11 * s, gy - 19 * s),
                  (cx + 8 * s, gy), (cx - 8 * s, gy)], fill=shirt)
    draw.line([(cx - 10 * s, gy - 16 * s), (cx - 17 * s, gy - 6 * s)], fill=shirt, width=max(2, int(3 * s)))
    draw.line([(cx + 10 * s, gy - 16 * s), (cx + 17 * s, gy - 6 * s)], fill=shirt, width=max(2, int(3 * s)))


def draw_chart_bar(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (224, 233, 240), (206, 216, 224))
    vals = [0.92, 0.78, 0.66, 0.48, 0.30]
    bw = w / 8.0
    for i, v in enumerate(vals):
        bx = x + w * 0.10 + i * bw
        bh = (h * 0.55) * v
        col = RED if i >= 3 else BLUE
        draw.rectangle([bx, gy - bh, bx + bw * 0.62, gy], fill=col)
    draw.line([(x + 6, gy), (x + w - 6, gy)], fill=INK, width=2)
    draw.line([(x + 6, y + 6), (x + 6, gy)], fill=INK, width=2)
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + w - 44, y + 4), label, font=f, fill=RED)


def draw_chart_line(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (224, 233, 240), (206, 216, 224))
    for i in range(1, 4):
        gx = x + w * i / 4.0
        draw.line([(gx, y + 4), (gx, gy)], fill=(190, 200, 210), width=1)
    pts = [(x + w * 0.08, y + h * 0.16), (x + w * 0.28, y + h * 0.24),
           (x + w * 0.46, y + h * 0.20), (x + w * 0.62, y + h * 0.42),
           (x + w * 0.80, y + h * 0.60), (x + w * 0.94, y + h * 0.66)]
    draw.line(pts, fill=RED, width=3, joint="curve")
    for px, py in pts:
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=INK)
    draw.line([(x + 6, gy), (x + w - 6, gy)], fill=INK, width=2)
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + w - 46, y + 4), label, font=f, fill=RED)


def draw_summit(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (226, 232, 238), (196, 188, 168))
    # two flags on poles behind the table
    for fx, c1, c2 in [(x + w * 0.16, (0, 57, 166), (255, 213, 0)),
                       (x + w * 0.84, (0, 57, 166), (0, 57, 166))]:
        draw.line([(fx, y + 3), (fx, gy - 6)], fill=INK, width=2)
        fh = max(8, int(h * 0.28))
        draw.rectangle([fx, y + 3, fx + 24, y + 3 + fh // 2], fill=c1)
        draw.rectangle([fx, y + 3 + fh // 2, fx + 24, y + 3 + fh], fill=c2)
    # table
    tt = gy - 8
    draw.rectangle([x + w * 0.14, tt, x + w * 0.86, tt + 5], fill=(122, 84, 52))
    draw.rectangle([x + w * 0.18, tt + 5, x + w * 0.22, gy], fill=(90, 60, 36))
    draw.rectangle([x + w * 0.78, tt + 5, x + w * 0.82, gy], fill=(90, 60, 36))
    # papers on the table
    draw.rectangle([x + w * 0.38, tt - 4, x + w * 0.48, tt], fill=(255, 255, 255))
    draw.rectangle([x + w * 0.54, tt - 4, x + w * 0.64, tt], fill=(255, 255, 255))
    # compact seated figures: head + shoulders only, behind the table
    for cx, shirt in [(x + w * 0.28, (31, 68, 120)), (x + w * 0.50, (120, 32, 32)),
                      (x + w * 0.72, (40, 90, 50))]:
        hr = max(4, int(h * 0.13))
        hcy = tt - hr - 4
        draw.ellipse([cx - hr, hcy - hr, cx + hr, hcy + hr], fill=(232, 190, 150))
        draw.arc([cx - hr, hcy - hr, cx + hr, hcy], 180, 360, fill=(40, 32, 24), width=2)
        draw.polygon([(cx - 2 * hr, tt), (cx + 2 * hr, tt),
                      (cx + int(1.4 * hr), hcy + hr),
                      (cx - int(1.4 * hr), hcy + hr)], fill=shirt)
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + 4, y + 2), label, font=f, fill=INK)


def draw_tower(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (235, 224, 205), (200, 188, 162))
    # tall block with windows, smoke plume
    bx0, bx1 = x + w * 0.34, x + w * 0.66
    draw.rectangle([bx0, y + h * 0.30, bx1, gy], fill=(120, 110, 96))
    draw.rectangle([bx0 - 6, y + h * 0.26, bx1 + 6, y + h * 0.30], fill=(90, 82, 70))
    for r in range(3):
        for c in range(2):
            wx = bx0 + 6 + c * (w * 0.14)
            wy = y + h * 0.36 + r * (h * 0.12)
            draw.rectangle([wx, wy, wx + 10, wy + 8], fill=(255, 220, 120))
    # smoke, scaled to the scene height so it stays inside the box
    sr = max(4, int(h * 0.15))
    for sx, sy in [(0.62, 0.30), (0.70, 0.22), (0.78, 0.16)]:
        draw.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr, y + h * sy + sr],
                     fill=(150, 148, 142))
    # small houses at the base
    for hx in (0.08, 0.78):
        draw.polygon([(x + w * hx, gy - 12), (x + w * (hx + 0.07), gy - 20),
                      (x + w * (hx + 0.14), gy - 12)], fill=(150, 60, 50))
        draw.rectangle([x + w * hx, gy - 12, x + w * (hx + 0.14), gy], fill=(180, 160, 130))
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + 4, y + 2), label, font=f, fill=INK)


def draw_ship(draw, x, y, w, h, label):
    sy = y + int(h * 0.55)
    draw.rectangle([x, y, x + w, y + h], fill=(210, 226, 238))
    draw.rectangle([x, sy, x + w, y + h], fill=(38, 90, 130))
    # waves
    for i in range(4):
        wx = x + 6 + i * (w / 4.0)
        draw.arc([wx, sy + 5, wx + 24, sy + 17], 0, 180, fill=(255, 255, 255), width=2)
    hb = y + h - 2
    # tanker hull
    draw.polygon([(x + w * 0.10, sy - 4), (x + w * 0.88, sy - 4),
                  (x + w * 0.80, hb), (x + w * 0.18, hb)], fill=(90, 40, 36))
    draw.rectangle([x + w * 0.12, sy - 18, x + w * 0.86, sy - 4], fill=(150, 60, 50))
    for i in range(4):
        cx = x + w * (0.18 + i * 0.17)
        draw.rectangle([cx, sy - 15, cx + w * 0.11, sy - 7], fill=(240, 235, 220))
    # mast with a small flag
    mx = x + w * 0.80
    draw.line([(mx, sy - 18), (mx, y + 2)], fill=INK, width=2)
    draw.polygon([(mx, y + 2), (mx + 10, y + 5), (mx, y + 8)], fill=RED)
    # explosion burst
    ex, ey = x + w * 0.30, y + h * 0.25
    for ang in range(0, 360, 45):
        import math
        dx = 9 * math.cos(math.radians(ang))
        dy = 9 * math.sin(math.radians(ang))
        draw.line([(ex, ey), (ex + dx, ey + dy)], fill=(255, 180, 40), width=3)
    draw.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(255, 120, 30))
    for mx2 in (0.55, 0.92):
        draw.ellipse([x + w * mx2 - 3, hb - 4, x + w * mx2 + 3, hb + 2], fill=INK)
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + 4, y + 2), label, font=f, fill=INK)


def draw_flags(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (226, 232, 238), (196, 188, 168))
    # Swedish flag + EU flag on poles, crowd below
    for fx, kind in [(x + w * 0.22, "se"), (x + w * 0.62, "eu")]:
        draw.line([(fx, y + 8), (fx, gy)], fill=INK, width=2)
        if kind == "se":
            draw.rectangle([fx, y + 8, fx + 40, y + 30], fill=(0, 106, 167))
            draw.rectangle([fx + 12, y + 8, fx + 18, y + 30], fill=(254, 204, 0))
            draw.rectangle([fx, y + 16, fx + 40, y + 22], fill=(254, 204, 0))
        else:
            draw.rectangle([fx, y + 8, fx + 40, y + 30], fill=(0, 51, 153))
            for i in range(8):
                import math
                a = math.radians(i * 45)
                sx = fx + 20 + 8 * math.cos(a)
                sy = y + 19 + 6 * math.sin(a)
                draw.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 204, 0))
    for cx, shirt in [(x + w * 0.30, (31, 68, 120)), (x + w * 0.50, (120, 32, 32)),
                      (x + w * 0.70, (40, 90, 50))]:
        person(draw, cx, gy, 0.8, shirt)
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + 4, y + 2), label, font=f, fill=INK)


def draw_courthouse(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (232, 228, 214), (200, 190, 168))
    # pediment + columns + steps
    draw.polygon([(x + w * 0.14, y + h * 0.30), (x + w * 0.50, y + h * 0.10),
                  (x + w * 0.86, y + h * 0.30)], fill=(196, 182, 150))
    draw.ellipse([x + w * 0.46, y + h * 0.16, x + w * 0.54, y + h * 0.26], fill=GOLD)
    draw.rectangle([x + w * 0.14, y + h * 0.30, x + w * 0.86, y + h * 0.36], fill=(170, 154, 122))
    for i in range(4):
        cx = x + w * (0.22 + i * 0.19)
        draw.rectangle([cx - 5, y + h * 0.36, cx + 5, gy - 10], fill=(240, 234, 218))
    draw.rectangle([x + w * 0.10, gy - 10, x + w * 0.90, gy - 4], fill=(170, 154, 122))
    draw.rectangle([x + w * 0.06, gy - 4, x + w * 0.94, gy], fill=(150, 134, 104))
    # gavel resting on the steps
    draw.line([(x + w * 0.72, gy - 22), (x + w * 0.86, gy - 12)], fill=(90, 60, 36), width=3)
    draw.rectangle([x + w * 0.80, gy - 24, x + w * 0.90, gy - 14], fill=(122, 84, 52))
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + 4, y + 2), label, font=f, fill=INK)


def draw_cross(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (226, 236, 232), (196, 200, 190))
    # hospital block with red cross, ambulance, beds
    draw.rectangle([x + w * 0.12, y + h * 0.24, x + w * 0.88, gy], fill=(240, 240, 235))
    draw.rectangle([x + w * 0.12, y + h * 0.24, x + w * 0.88, y + h * 0.32], fill=(200, 205, 200))
    for i in range(4):
        wx = x + w * (0.18 + i * 0.18)
        draw.rectangle([wx, y + h * 0.40, wx + 12, y + h * 0.54], fill=(150, 190, 210))
    cx, cy, s = x + w * 0.50, y + h * 0.22, max(5, int(h * 0.20))
    draw.rectangle([cx - 3, cy - s, cx + 3, cy + s], fill=RED)
    draw.rectangle([cx - s, cy - 3, cx + s, cy + 3], fill=RED)
    # ambulance
    draw.rectangle([x + w * 0.62, gy - 18, x + w * 0.92, gy - 4], fill=(255, 255, 255))
    draw.rectangle([x + w * 0.84, gy - 16, x + w * 0.90, gy - 10], fill=(150, 190, 210))
    draw.ellipse([x + w * 0.66, gy - 6, x + w * 0.70, gy - 2], fill=INK)
    draw.ellipse([x + w * 0.86, gy - 6, x + w * 0.90, gy - 2], fill=INK)
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + 4, y + 2), label, font=f, fill=INK)


def draw_cyber(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (214, 224, 238), (180, 190, 205))
    # chip with pins and traces
    cx0, cy0 = x + w * 0.32, y + h * 0.18
    cx1, cy1 = x + w * 0.68, gy - 8
    inset = max(3, int(h * 0.12))
    for i in range(4):
        px = x + w * (0.36 + i * 0.09)
        draw.line([(px, y + h * 0.08), (px, cy0)], fill=GOLD, width=2)
        draw.line([(px, cy1), (px, gy + 2)], fill=GOLD, width=2)
    draw.rectangle([cx0, cy0, cx1, cy1], fill=(31, 68, 120))
    draw.rectangle([cx0 + inset, cy0 + inset, cx1 - inset, cy1 - inset],
                   fill=(52, 96, 152))
    draw.text((x + w * 0.40, (cy0 + cy1) / 2 - 7), "AI", font=font(SANS_B, 14), fill=(255, 255, 255))
    # nodes and traces
    nodes = [(0.12, 0.25), (0.88, 0.30), (0.16, 0.62), (0.86, 0.66)]
    for nx, ny in nodes:
        draw.ellipse([x + w * nx - 4, y + h * ny - 4, x + w * nx + 4, y + h * ny + 4], fill=RED)
    draw.line([(x + w * 0.12, y + h * 0.25), (cx0, cy0 + 10)], fill=RED, width=1)
    draw.line([(x + w * 0.88, y + h * 0.30), (cx1, cy0 + 10)], fill=RED, width=1)
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + 4, y + 2), label, font=f, fill=INK)


def draw_candles(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (66, 68, 104), (44, 42, 54))
    # dark city silhouette along the horizon
    for bx, bw, bh in [(0.04, 0.16, 0.30), (0.24, 0.10, 0.42), (0.38, 0.14, 0.24),
                       (0.66, 0.12, 0.36), (0.82, 0.14, 0.28)]:
        draw.rectangle([x + w * bx, gy - h * bh, x + w * (bx + bw), gy],
                       fill=(30, 30, 42))
        draw.rectangle([x + w * (bx + 0.03), gy - h * bh - 4,
                        x + w * (bx + 0.05), gy - h * bh], fill=(30, 30, 42))
    # flag pole with the flag lowered to half-mast
    px = x + w * 0.56
    draw.line([(px, y + 3), (px, gy)], fill=(220, 220, 220), width=2)
    draw.rectangle([px, y + h * 0.30, px + 22, y + h * 0.52], fill=(0, 87, 184))
    draw.rectangle([px, y + h * 0.41, px + 22, y + h * 0.52], fill=(255, 215, 0))
    # three candles with flames on the ground line
    for cx in (0.14, 0.28, 0.44):
        ccx = x + w * cx
        draw.rectangle([ccx - 3, gy - 10, ccx + 3, gy - 2], fill=(240, 235, 220))
        draw.ellipse([ccx - 2, gy - 16, ccx + 2, gy - 11], fill=(255, 190, 60))
        draw.ellipse([ccx - 1, gy - 14, ccx + 1, gy - 12], fill=(255, 240, 180))
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + w - 46, y + 4), label, font=f, fill=(255, 220, 120))


def draw_train(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (244, 214, 168), (176, 150, 118))
    # rising sun and far mountains
    draw.ellipse([x + w * 0.78, y + 2, x + w * 0.78 + 14, y + 16], fill=(255, 180, 80))
    draw.polygon([(x, gy), (x + w * 0.22, y + h * 0.22), (x + w * 0.44, gy)],
                 fill=(150, 130, 110))
    draw.polygon([(x + w * 0.55, gy), (x + w * 0.78, y + h * 0.30),
                  (x + w * 0.98, gy)], fill=(138, 118, 100))
    # bridge deck the train crosses
    by = gy - 8
    draw.rectangle([x, by, x + w, by + 3], fill=(90, 70, 55))
    for i in range(5):
        bx = x + w * (0.06 + i * 0.20)
        draw.rectangle([bx, by + 3, bx + 3, gy], fill=(90, 70, 55))
    # green locomotive and two carriages with lit windows
    ty = by - 16
    draw.rectangle([x + w * 0.06, ty, x + w * 0.30, by], fill=(34, 110, 60))
    draw.rectangle([x + w * 0.06, ty, x + w * 0.30, ty + 5], fill=(20, 80, 44))
    draw.rectangle([x + w * 0.24, ty + 7, x + w * 0.29, ty + 12], fill=(255, 230, 140))
    for cx in (0.34, 0.58):
        draw.rectangle([x + w * cx, ty + 2, x + w * (cx + 0.20), by],
                       fill=(52, 130, 76))
        for wx in (0.03, 0.10):
            draw.rectangle([x + w * (cx + wx), ty + 6, x + w * (cx + wx + 0.05),
                            ty + 11], fill=(255, 230, 140))
    for wx in (0.10, 0.24, 0.40, 0.62, 0.78):
        wcx = x + w * wx
        draw.ellipse([wcx - 3, by - 2, wcx + 3, by + 4], fill=INK)
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + 4, y + 2), label, font=f, fill=INK)


def draw_rail(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (226, 232, 238), (190, 182, 164))
    # station canopy and platform
    draw.rectangle([x + 2, y + 4, x + w - 2, y + 10], fill=(120, 32, 32))
    draw.line([(x + 4, y + 10), (x + 4, gy)], fill=INK, width=2)
    draw.line([(x + w - 4, y + 10), (x + w - 4, gy)], fill=INK, width=2)
    # stopped train, side view with doors and windows
    ty = gy - 18
    draw.rectangle([x + w * 0.06, ty, x + w * 0.60, gy - 2], fill=(31, 68, 120))
    draw.rectangle([x + w * 0.06, ty, x + w * 0.60, ty + 4], fill=(220, 220, 220))
    for wx in (0.10, 0.20, 0.30, 0.42, 0.52):
        draw.rectangle([x + w * wx, ty + 7, x + w * (wx + 0.06), ty + 12],
                       fill=(200, 225, 240))
    draw.rectangle([x + w * 0.35, ty + 6, x + w * 0.39, gy - 2], fill=(220, 220, 220))
    # picket signs held up on the platform
    for sx, scol in [(0.70, (178, 32, 42)), (0.86, (31, 68, 120))]:
        spx = x + w * sx
        draw.line([(spx, gy - 22), (spx, gy - 2)], fill=INK, width=2)
        draw.rectangle([spx - 9, gy - 30, spx + 9, gy - 20], fill=scol)
        draw.line([(spx - 6, gy - 25), (spx + 6, gy - 25)], fill=(255, 255, 255), width=2)
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + 4, y + 2), label, font=f, fill=INK)


def draw_chess(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (232, 226, 208), (196, 182, 150))
    # board: 4x4 chequered square on the left, clock on the right
    bs = min(w * 0.52, gy - y - 6)
    bx, by = x + 4, y + 3
    sq = bs / 4.0
    for r in range(4):
        for c in range(4):
            col = (240, 235, 220) if (r + c) % 2 == 0 else (60, 48, 38)
            draw.rectangle([bx + c * sq, by + r * sq,
                            bx + (c + 1) * sq, by + (r + 1) * sq], fill=col)
    draw.rectangle([bx, by, bx + bs, by + bs], outline=INK, width=1)
    # two kings standing on the board
    for kx, ky, col in [(bx + 0.5 * sq, by + 1.5 * sq, (255, 255, 255)),
                        (bx + 2.5 * sq, by + 2.5 * sq, (26, 26, 26))]:
        draw.ellipse([kx - 4, ky - 4, kx + 4, ky + 4], fill=col, outline=INK, width=1)
        draw.polygon([(kx - 4, ky - 4), (kx, ky - 9), (kx + 4, ky - 4)], fill=col,
                     outline=INK)
    # match clock with two faces
    cx0 = x + w * 0.62
    draw.rectangle([cx0, y + h * 0.22, x + w * 0.96, y + h * 0.62], fill=(40, 40, 40))
    for fx in (0.68, 0.84):
        fcx = x + w * fx
        draw.ellipse([fcx - 7, y + h * 0.28, fcx + 7, y + h * 0.28 + 14],
                     fill=(255, 255, 255))
        draw.line([(fcx, y + h * 0.28 + 7), (fcx + 4, y + h * 0.28 + 3)],
                  fill=INK, width=1)
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + 4, y + 2), label, font=f, fill=INK)


def draw_robotaxi(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (224, 232, 240), (120, 122, 126))
    # city blocks behind the street
    for bx, bw, bh in [(0.02, 0.14, 0.42), (0.20, 0.12, 0.55), (0.70, 0.12, 0.48),
                       (0.86, 0.12, 0.38)]:
        draw.rectangle([x + w * bx, gy - h * bh - 14, x + w * (bx + bw), gy - 14],
                       fill=(150, 160, 175))
        for wy in range(2):
            draw.rectangle([x + w * (bx + 0.03), gy - h * bh - 8 + wy * 8,
                            x + w * (bx + 0.06), gy - h * bh - 2 + wy * 8],
                           fill=(255, 220, 120))
    # white robotaxi: body, glass, roof sensor pod, wheels
    cy = gy - 16
    draw.polygon([(x + w * 0.08, cy), (x + w * 0.16, cy - 8),
                  (x + w * 0.42, cy - 8), (x + w * 0.52, cy)],
                 fill=(210, 228, 240))
    draw.rectangle([x + w * 0.06, cy, x + w * 0.56, cy + 8], fill=(245, 245, 245))
    draw.rectangle([x + w * 0.24, cy - 12, x + w * 0.32, cy - 8], fill=(90, 90, 90))
    draw.ellipse([x + w * 0.24, cy - 14, x + w * 0.32, cy - 10], fill=(178, 32, 42))
    for wx in (0.16, 0.46):
        draw.ellipse([x + w * wx - 4, cy + 6, x + w * wx + 4, cy + 14], fill=INK)
    draw.ellipse([x + w * 0.16 - 1, cy + 9, x + w * 0.16 + 1, cy + 11],
                 fill=(200, 200, 200))
    # humanoid robot waiting at the kerb
    rx = x + w * 0.70
    draw.ellipse([rx - 5, gy - 30, rx + 5, gy - 20], fill=(220, 225, 230),
                 outline=INK, width=1)
    draw.ellipse([rx - 2, gy - 26, rx + 2, gy - 22], fill=(120, 200, 220))
    draw.rectangle([rx - 6, gy - 19, rx + 6, gy - 6], fill=(200, 205, 210),
                   outline=INK, width=1)
    draw.line([(rx - 6, gy - 17), (rx - 11, gy - 10)], fill=INK, width=2)
    draw.line([(rx + 6, gy - 17), (rx + 11, gy - 10)], fill=INK, width=2)
    draw.line([(rx - 3, gy - 6), (rx - 3, gy)], fill=INK, width=2)
    draw.line([(rx + 3, gy - 6), (rx + 3, gy)], fill=INK, width=2)
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + 4, y + 2), label, font=f, fill=INK)


def draw_neural(draw, x, y, w, h, label):
    gy = scene_bg(draw, x, y, w, h, (214, 224, 238), (180, 190, 205))
    # three columns of nodes wired together
    cols = [(0.16, 3), (0.50, 4), (0.84, 3)]
    pts = []
    for cx, n in cols:
        for i in range(n):
            py = y + h * (0.18 + i * (0.64 / max(1, n - 1)))
            pts.append((x + w * cx, py))
    for (ax, ay) in pts:
        for (bx, by) in pts:
            if ax < bx and abs(ay - by) < h * 0.45:
                draw.line([(ax, ay), (bx, by)], fill=(150, 170, 200), width=1)
    for (px, py) in pts:
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED,
                     outline=(255, 255, 255), width=1)
    # central chip carrying the parameter count
    cx0, cy0 = x + w * 0.36, y + h * 0.30
    cx1, cy1 = x + w * 0.64, y + h * 0.70
    draw.rectangle([cx0, cy0, cx1, cy1], fill=(31, 68, 120), outline=GOLD, width=2)
    f = font(SANS_B, 11)
    t = "2.74T"
    draw.text((x + w * 0.50 - draw.textlength(t, font=f) / 2, (cy0 + cy1) / 2 - 6),
              t, font=f, fill=(255, 255, 255))
    f = font(SANS_B, max(9, h // 6))
    draw.text((x + 4, y + 2), label, font=f, fill=INK)


SCENES = {
    "candles": draw_candles,
    "train": draw_train,
    "rail": draw_rail,
    "chess": draw_chess,
    "robotaxi": draw_robotaxi,
    "neural": draw_neural,
    "chart_bar": draw_chart_bar,
    "chart_line": draw_chart_line,
    "summit": draw_summit,
    "tower": draw_tower,
    "ship": draw_ship,
    "flags": draw_flags,
    "courthouse": draw_courthouse,
    "cross": draw_cross,
    "cyber": draw_cyber,
}


def draw_scene(draw, visual, x, y, w, h, label=""):
    fn = SCENES.get(visual, draw_chart_bar)
    fn(draw, x, y, w, h, label)
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=1)

# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------
MARGIN = 16
CW = W - 2 * MARGIN  # 992 content width


def badge(draw, x, y, text):
    """Small red source badge; returns its width."""
    fnt = font(SANS_B, 10)
    tw = draw.textlength(text, font=fnt)
    pad = 5
    draw.rectangle([x, y, x + tw + 2 * pad, y + 14], fill=RED)
    draw.text((x + pad, y + 2), text, font=fnt, fill=(255, 255, 255))
    return tw + 2 * pad


def render_masthead(draw, data, y):
    meta = data["meta"]
    f_kick = font(SANS_B, 13)
    kick = meta["kicker"]
    draw.text(((W - draw.textlength(kick, font=f_kick)) / 2, y), kick,
              font=f_kick, fill=RED)
    y += 18
    f_date = font(SERIF_B, 40)
    date = meta["date_long"]
    draw.text(((W - draw.textlength(date, font=f_date)) / 2, y), date,
              font=f_date, fill=INK)
    y += 50
    counts = data["by_field"]
    n_fields = len(counts)
    regions = sorted({s["region"] for s in
                      data["leads"] + data["pictures"] + data["briefs"]})
    n_stories = len(data["leads"]) + len(data["pictures"]) + len(data["briefs"])
    line = ("%d STORIES \u00b7 %d REGIONS \u00b7 %d FIELDS \u00b7 "
            "EVERY ONE FIRST REPORTED THIS FRIDAY" % (n_stories, len(regions), n_fields))
    f_cnt = font(SANS_B, 13)
    draw.text(((W - draw.textlength(line, font=f_cnt)) / 2, y), line,
              font=f_cnt, fill=INK)
    y += 20
    hline(draw, MARGIN, W - MARGIN, y, width=2)
    hline(draw, MARGIN, W - MARGIN, y + 3, width=1)
    return y + 8


def render_timeline(draw, data, y):
    y = section_head(draw, MARGIN, y, CW, "THE DAY IN UTC")
    slots = data["timeline"]
    col_w = CW / len(slots)
    f_time = font(SANS_B, 11)
    f_lab = font(SANS, 10)
    for i, slot in enumerate(slots):
        x = MARGIN + i * col_w
        if i:
            draw.line([(x - 4, y), (x - 4, y + 34)], fill=(200, 194, 180), width=1)
        draw.text((x, y), slot["time"], font=f_time, fill=RED)
        lines = fit_text(draw, slot["label"], f_lab, col_w - 10, 2)
        draw_lines(draw, x, y + 13, lines, f_lab, INK, 11)
    return y + 36


def render_leads(draw, data, y):
    y = section_head(draw, MARGIN, y, CW, "THE DAY'S BIG STORIES")
    leads = data["leads"]
    cols, rows = 3, 2
    gap = 10
    cell_w = (CW - gap * (cols - 1)) / cols
    cell_h = 108
    for idx, lead in enumerate(leads):
        r, c = divmod(idx, cols)
        x = MARGIN + c * (cell_w + gap)
        cy = y + r * (cell_h + gap)
        num = lead["num"]
        draw.rectangle([x, cy, x + cell_w, cy + cell_h], fill=PAPER_DARK,
                       outline=RULE, width=1)
        draw_scene(draw, lead["visual"], x + 1, cy + 1, cell_w - 2, 38,
                   label="No. %d" % num)
        ty = cy + 41
        bw = badge(draw, x + 6, ty, lead["badge"])
        f_cat = font(SANS_B, 9)
        draw.text((x + 6 + bw + 5, ty + 2), lead["category"], font=f_cat, fill=GREY)
        f_head = font(SERIF_B, 13)
        hl = fit_text(draw, lead["headline"], f_head, cell_w - 12, 2)
        draw_lines(draw, x + 6, ty + 16, hl, f_head, INK, 14)
        f_sum = font(SANS, 9)
        sl = fit_text(draw, lead["summary"], f_sum, cell_w - 12, 2)
        draw_lines(draw, x + 6, ty + 16 + len(hl) * 14 + 1, sl, f_sum, INK, 10)
    return y + rows * cell_h + (rows - 1) * gap + 6


def render_pictures(draw, data, y):
    y = section_head(draw, MARGIN, y, CW, "IN PICTURES")
    pics = data["pictures"]
    cols, rows = 4, 3
    gap = 8
    cell_w = (CW - gap * (cols - 1)) / cols
    cell_h = 68
    for idx, pic in enumerate(pics):
        r, c = divmod(idx, cols)
        x = MARGIN + c * (cell_w + gap)
        cy = y + r * (cell_h + gap)
        draw_scene(draw, pic["visual"], x, cy, 66, 42, label=str(pic["num"]))
        tx = x + 72
        tw = cell_w - 72
        badge(draw, tx, cy, pic["badge"])
        f_head = font(SERIF_B, 11)
        hl = fit_text(draw, pic["headline"], f_head, tw, 2)
        draw_lines(draw, tx, cy + 17, hl, f_head, INK, 12)
        f_sum = font(SANS, 9)
        sl = fit_text(draw, pic["summary"], f_sum, tw, 2)
        draw_lines(draw, tx, cy + 17 + len(hl) * 12 + 1, sl, f_sum, INK, 10)
    return y + rows * cell_h + (rows - 1) * gap + 6

CONTINENTS = {
    # rough equirectangular polygons, lon/lat pairs
    "N America": [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69),
                  (-85, 66), (-75, 62), (-60, 55), (-55, 47), (-70, 42),
                  (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20),
                  (-115, 28), (-125, 40), (-125, 48), (-140, 60), (-155, 58),
                  (-168, 66)],
    "S America": [(-80, 10), (-75, 11), (-62, 9), (-52, 5), (-44, -3),
                  (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41),
                  (-70, -52), (-73, -44), (-73, -30), (-77, -12), (-81, -5),
                  (-80, 10)],
    "Europe": [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57),
               (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62),
               (30, 70), (40, 68), (44, 68), (40, 60), (32, 46), (28, 44),
               (23, 40), (19, 42), (12, 44), (8, 44), (3, 42), (-10, 36)],
    "Africa": [(-17, 15), (-16, 20), (-10, 31), (0, 36), (10, 37), (20, 32),
               (30, 31), (32, 31), (35, 28), (38, 22), (43, 12), (48, 11),
               (51, 2), (40, -5), (40, -15), (35, -25), (32, -29), (26, -34),
               (18, -35), (14, -28), (12, -18), (13, -10), (9, -1), (-8, 4),
               (-17, 15)],
    "Asia": [(40, 68), (55, 68), (68, 70), (80, 73), (95, 76), (110, 74),
             (125, 72), (140, 72), (155, 70), (162, 65), (170, 60),
             (158, 52), (142, 45), (135, 43), (127, 40), (122, 32),
             (115, 22), (108, 12), (104, 8), (100, 7), (97, 16), (92, 21),
             (88, 22), (80, 13), (75, 8), (70, 20), (66, 25), (60, 25),
             (57, 27), (52, 26), (48, 30), (44, 29), (40, 36), (36, 36),
             (30, 36), (36, 42), (40, 46), (40, 55), (44, 60), (40, 68)],
    "Oceania": [(113, -22), (122, -14), (130, -12), (137, -12), (142, -11),
                (146, -19), (150, -23), (153, -27), (150, -37), (145, -38),
                (140, -38), (135, -35), (130, -32), (124, -33), (115, -32),
                (113, -22)],
}


def render_map_numbers(draw, data, y):
    y = section_head(draw, MARGIN, y, CW, "WHERE IT HAPPENED  \u00b7  THE DAY IN NUMBERS")
    map_w, map_h = 640, 84
    mx, my = MARGIN, y
    draw.rectangle([mx, my, mx + map_w, my + map_h], fill=(214, 226, 236),
                   outline=RULE, width=1)
    # graticule
    for gx in range(1, 8):
        gx0 = mx + map_w * gx / 8.0
        draw.line([(gx0, my), (gx0, my + map_h)], fill=(190, 202, 214), width=1)
    for gy in range(1, 4):
        gy0 = my + map_h * gy / 4.0
        draw.line([(mx, gy0), (mx + map_w, gy0)], fill=(190, 202, 214), width=1)

    def project(lon, lat):
        px = mx + (lon + 180) / 360.0 * map_w
        py = my + (90 - lat) / 180.0 * map_h
        return px, py

    for pts in CONTINENTS.values():
        poly = [project(lon, lat) for lon, lat in pts]
        draw.polygon(poly, fill=(232, 222, 196), outline=(120, 112, 92))
    # numbered pins for leads + pictures; nudge a pin aside with a
    # leader line when it would land on top of an earlier pin
    f_pin = font(SANS_B, 9)
    placed = []
    for story in data["leads"] + data["pictures"]:
        px, py = project(story["lon"], story["lat"])
        ox, oy = 0, 0
        for dx, dy in [(0, 0), (17, 0), (-17, 0), (0, 15), (0, -15),
                       (17, 15), (-17, -15)]:
            cx, cy = px + dx, py + dy
            if all((cx - qx) ** 2 + (cy - qy) ** 2 >= 17 ** 2
                   for qx, qy in placed):
                ox, oy = dx, dy
                break
        cx, cy = px + ox, py + oy
        placed.append((cx, cy))
        if (ox, oy) != (0, 0):
            draw.line([(px, py), (cx, cy)], fill=INK, width=1)
        r = 8
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=1)
        label = str(story["num"])
        tw = draw.textlength(label, font=f_pin)
        draw.text((cx - tw / 2, cy - 5), label, font=f_pin, fill=(255, 255, 255))
    # region counts on the right
    rx = MARGIN + map_w + 16
    rw = CW - map_w - 16
    counts = {}
    for s in data["leads"] + data["pictures"] + data["briefs"]:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    order = ["Americas", "Europe", "Middle East", "Asia", "Africa", "Global"]
    f_rc = font(SANS_B, 11)
    f_rn = font(SANS_B, 11)
    ry = my + 2
    for region in order:
        n = counts.get(region, 0)
        draw.text((rx, ry), region, font=f_rc, fill=INK)
        ntxt = str(n)
        draw.text((rx + rw - draw.textlength(ntxt, font=f_rn), ry), ntxt,
                  font=f_rn, fill=RED)
        ry += 16
    # numbers strip below the map
    ny = my + map_h + 8
    nums = data["numbers"]
    col_w = CW / len(nums)
    f_nv = font(SERIF_B, 16)
    f_nl = font(SANS, 9)
    for i, item in enumerate(nums):
        x = MARGIN + i * col_w
        if i:
            draw.line([(x - 5, ny), (x - 5, ny + 30)], fill=(200, 194, 180), width=1)
        draw.text((x, ny), item["value"], font=f_nv, fill=RED)
        lab = fit_text(draw, item["label"], f_nl, col_w - 10, 2)
        draw_lines(draw, x, ny + 19, lab, f_nl, INK, 10)
    return ny + 33


def render_briefs(draw, data, y):
    y = section_head(draw, MARGIN, y, CW, "ALSO ON 4 DECEMBER")
    briefs = data["briefs"]
    cols = 3
    per_col = (len(briefs) + cols - 1) // cols
    gap = 10
    col_w = (CW - gap * (cols - 1)) / cols
    f_b = font(COND, 10)
    f_bn = font(COND_B, 10)
    line_h = 11
    for c in range(cols):
        x = MARGIN + c * (col_w + gap)
        chunk = briefs[c * per_col:(c + 1) * per_col]
        for i, b in enumerate(chunk):
            by = y + i * line_h
            ntxt = "%d." % b["num"]
            draw.text((x, by), ntxt, font=f_bn, fill=RED)
            nw = draw.textlength(ntxt + " ", font=f_bn)
            txt = fit_text(draw, b["text"], f_b, col_w - nw, 1)
            draw.text((x + nw, by), txt[0] if txt else "", font=f_b, fill=INK)
    return y + per_col * line_h + 4


def render_datecheck(draw, data, y):
    dc = data["date_check"]
    box_h = 42
    draw.rectangle([MARGIN, y, W - MARGIN, y + box_h], fill=PAPER_DARK,
                   outline=RULE, width=1)
    f_h = font(SANS_B, 11)
    f_t = font(SANS, 10)
    draw.text((MARGIN + 8, y + 4), "DATE CHECK", font=f_h, fill=RED)
    left = "Left out as older news: " + dc["left_out"] + "."
    lines = fit_text(draw, left, f_t, CW - 16, 1)
    draw.text((MARGIN + 8, y + 19), lines[0] if lines else "", font=f_t, fill=INK)
    nxt = "Not yet: " + dc["not_yet"] + "."
    lines = fit_text(draw, nxt, f_t, CW - 16, 1)
    draw.text((MARGIN + 8, y + 30), lines[0] if lines else "", font=f_t, fill=INK)
    return y + box_h + 6


def render_footer(draw, data, y):
    f_f = font(SANS, 10)
    sources = data["footer"]["sources"]
    line = ("Sources: %s.  Badges: CONFIRMED = 2+ outlets, REPORTED = one.  "
            "Original drawings." % sources)
    draw.text((MARGIN, y), line, font=f_f, fill=GREY)
    note = data["footer"]["note"]
    f_n = font(SANS_B, 10)
    draw.text((W - MARGIN - draw.textlength(note, font=f_n), y), note,
              font=f_n, fill=GREY)
    return y + 14


def main():
    with open(DATA_PATH) as fh:
        data = json.load(fh)
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    y = 6
    y = render_masthead(draw, data, y)
    y = render_timeline(draw, data, y)
    y = render_leads(draw, data, y)
    y = render_pictures(draw, data, y)
    y = render_map_numbers(draw, data, y)
    y = render_briefs(draw, data, y)
    y = render_datecheck(draw, data, y)
    y = render_footer(draw, data, y)
    if y > H:
        raise SystemExit("layout overflow: used %d of %d px" % (y, H))
    img.save(OUT_PATH, optimize=True)
    print("wrote %s (%d px used)" % (OUT_PATH, y))


if __name__ == "__main__":
    main()
