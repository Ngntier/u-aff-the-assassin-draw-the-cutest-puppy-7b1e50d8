#!/usr/bin/env python3
"""Draw the Cutest Puppy — a code-drawn puppy portrait, 1024x1024 PNG.

Stdlib only. Hand-encodes the PNG with struct/zlib (no Pillow).
Deterministic: no randomness, no time, no dict-order dependence.
"""
import math
import os
import struct
import zlib

W = H = 1024
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUT_PATH = os.path.join(OUT_DIR, "entry.png")

buf = bytearray(W * H * 3)


def _clamp01(v):
    return 0.0 if v < 0.0 else 1.0 if v > 1.0 else v


def _put(i, r, g, b, a):
    """Blend colour (r,g,b) over pixel at byte index i with coverage a."""
    if a <= 0.0:
        return
    if a >= 1.0:
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b
    else:
        ia = 1.0 - a
        buf[i] = int(buf[i] * ia + r * a + 0.5)
        buf[i + 1] = int(buf[i + 1] * ia + g * a + 0.5)
        buf[i + 2] = int(buf[i + 2] * ia + b * a + 0.5)


def ellipse(cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
    """Filled ellipse with a soft 1px anti-aliased edge."""
    r, g, b = color
    if rot == 0.0:
        x0 = max(0, int(cx - rx - 2))
        x1 = min(W - 1, int(cx + rx + 2))
        y0 = max(0, int(cy - ry - 2))
        y1 = min(H - 1, int(cy + ry + 2))
        irx = 1.0 / rx
        iry = 1.0 / ry
        for y in range(y0, y1 + 1):
            dy = (y - cy) * iry
            dy2 = dy * dy
            row = y * W * 3
            for x in range(x0, x1 + 1):
                dx = (x - cx) * irx
                d2 = dx * dx + dy2
                if d2 >= 1.04:
                    continue
                cov = 1.0 if d2 <= 0.96 else (1.04 - d2) * 12.5
                _put(row + x * 3, r, g, b, alpha * cov)
    else:
        cr = math.cos(rot)
        sr = math.sin(rot)
        rad = max(rx, ry)
        x0 = max(0, int(cx - rad - 2))
        x1 = min(W - 1, int(cx + rad + 2))
        y0 = max(0, int(cy - rad - 2))
        y1 = min(H - 1, int(cy + rad + 2))
        irx = 1.0 / rx
        iry = 1.0 / ry
        for y in range(y0, y1 + 1):
            row = y * W * 3
            for x in range(x0, x1 + 1):
                px = x - cx
                py = y - cy
                lx = px * cr + py * sr
                ly = -px * sr + py * cr
                d2 = (lx * irx) ** 2 + (ly * iry) ** 2
                if d2 >= 1.04:
                    continue
                cov = 1.0 if d2 <= 0.96 else (1.04 - d2) * 12.5
                _put(row + x * 3, r, g, b, alpha * cov)


def circle(cx, cy, rad, color, alpha=1.0):
    ellipse(cx, cy, rad, rad, color, alpha)


def soft_circle(cx, cy, rad, color, alpha):
    """Circle with a feathered radial falloff (for bokeh / glow)."""
    r, g, b = color
    x0 = max(0, int(cx - rad))
    x1 = min(W - 1, int(cx + rad))
    y0 = max(0, int(cy - rad))
    y1 = min(H - 1, int(cy + rad))
    for y in range(y0, y1 + 1):
        row = y * W * 3
        dy = y - cy
        for x in range(x0, x1 + 1):
            dx = x - cx
            d = math.sqrt(dx * dx + dy * dy) / rad
            if d >= 1.0:
                continue
            fall = (1.0 - d * d) * (1.0 - d * d)
            _put(row + x * 3, r, g, b, alpha * fall)


def capsule(x1, y1, x2, y2, rad, color, alpha=1.0):
    """Thick line segment with rounded ends, soft edge."""
    r, g, b = color
    vx = x2 - x1
    vy = y2 - y1
    seg = vx * vx + vy * vy
    pad = rad + 2
    x0 = max(0, int(min(x1, x2) - pad))
    x1b = min(W - 1, int(max(x1, x2) + pad))
    y0 = max(0, int(min(y1, y2) - pad))
    y1b = min(H - 1, int(max(y1, y2) + pad))
    for y in range(y0, y1b + 1):
        row = y * W * 3
        for x in range(x0, x1b + 1):
            t = ((x - x1) * vx + (y - y1) * vy) / seg if seg else 0.0
            t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
            nx = x1 + t * vx
            ny = y1 + t * vy
            d = math.sqrt((x - nx) ** 2 + (y - ny) ** 2)
            if d >= rad + 1.0:
                continue
            cov = 1.0 if d <= rad - 1.0 else (rad + 1.0 - d) * 0.5
            _put(row + x * 3, r, g, b, alpha * cov)


def quad_bezier(p0, p1, p2, color, width, alpha=1.0, steps=48):
    """Stroke a quadratic bezier by stamping small circles along it."""
    prev = None
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        if prev is not None:
            capsule(prev[0], prev[1], x, y, width, color, alpha)
        prev = (x, y)


def vgrad(top, bottom):
    """Vertical gradient background."""
    for y in range(H):
        t = y / (H - 1)
        r = int(top[0] + (bottom[0] - top[0]) * t + 0.5)
        g = int(top[1] + (bottom[1] - top[1]) * t + 0.5)
        b = int(top[2] + (bottom[2] - top[2]) * t + 0.5)
        row = y * W * 3
        for x in range(W):
            i = row + x * 3
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b


# ---- palette ---------------------------------------------------------
CREAM_TOP = (255, 243, 214)
CREAM_BOT = (255, 201, 143)
FUR = (246, 201, 138)          # golden puppy fur
FUR_DARK = (214, 150, 76)      # ear / shading
FUR_DEEP = (188, 122, 56)
MUZZLE = (253, 238, 218)       # pale cream muzzle
NOSE = (164, 74, 63)           # warm brown-pink nose
NOSE_DARK = (122, 48, 42)
TONGUE = (245, 138, 154)
TONGUE_DARK = (224, 96, 118)
EYE = (58, 36, 24)
EYE_BROWN = (96, 58, 34)
BLUSH = (244, 150, 130)
WHITE = (255, 255, 255)


def draw():
    # ---- background: warm sunlit gradient + glow + bokeh -------------
    vgrad(CREAM_TOP, CREAM_BOT)
    soft_circle(300, 210, 340, (255, 255, 240), 0.55)   # sun glow, top-left
    soft_circle(880, 830, 260, (255, 214, 160), 0.35)
    bokeh = [
        (150, 700, 70, (255, 255, 255), 0.16),
        (880, 220, 90, (255, 255, 255), 0.14),
        (920, 620, 55, (255, 190, 170), 0.18),
        (110, 320, 48, (255, 220, 150), 0.16),
        (760, 120, 60, (255, 255, 255), 0.12),
        (210, 900, 80, (255, 255, 255), 0.10),
        (830, 900, 46, (255, 200, 140), 0.14),
    ]
    for cx, cy, rad, col, a in bokeh:
        soft_circle(cx, cy, rad, col, a)

    # ---- floppy ears (behind the head) -------------------------------
    ellipse(228, 520, 118, 228, FUR_DARK, 1.0, rot=0.38)
    ellipse(796, 520, 118, 228, FUR_DARK, 1.0, rot=-0.38)
    ellipse(246, 540, 78, 175, FUR_DEEP, 0.55, rot=0.38)
    ellipse(778, 540, 78, 175, FUR_DEEP, 0.55, rot=-0.38)

    # ---- head ---------------------------------------------------------
    ellipse(512, 540, 330, 305, FUR)
    # soft shading: darker at the sides, lighter on the forehead
    ellipse(272, 580, 130, 205, FUR_DARK, 0.18)
    ellipse(752, 580, 130, 205, FUR_DARK, 0.18)
    ellipse(512, 345, 205, 95, (255, 226, 170), 0.35)
    # forehead tuft
    ellipse(462, 272, 40, 54, FUR, 1.0, rot=-0.35)
    ellipse(512, 254, 42, 58, FUR, 1.0, rot=0.0)
    ellipse(562, 272, 40, 54, FUR, 1.0, rot=0.35)
    ellipse(512, 266, 28, 40, FUR_DARK, 0.25)

    # ---- muzzle -------------------------------------------------------
    ellipse(512, 672, 165, 102, MUZZLE)
    ellipse(512, 642, 118, 62, (255, 246, 232), 0.5)

    # ---- tongue (behind the mouth line, sticking out) ----------------
    capsule(512, 714, 512, 818, 48, TONGUE)
    capsule(512, 728, 512, 806, 7, TONGUE_DARK, 0.55)
    ellipse(512, 792, 28, 15, (255, 170, 185), 0.45)

    # ---- nose ---------------------------------------------------------
    ellipse(512, 618, 62, 42, NOSE)
    ellipse(512, 610, 36, 21, (190, 100, 88), 0.6)
    circle(490, 604, 7, WHITE, 0.85)
    circle(470, 626, 6, NOSE_DARK, 0.9)
    circle(554, 626, 6, NOSE_DARK, 0.9)

    # ---- mouth: two little arcs from the nose down to the tongue -----
    quad_bezier((512, 654), (484, 692), (448, 700), NOSE_DARK, 6, 0.9)
    quad_bezier((512, 654), (540, 692), (576, 700), NOSE_DARK, 6, 0.9)

    # ---- eyes: big, round, double highlight -------------------------
    for ex in (390, 634):
        circle(ex, 482, 72, EYE)
        circle(ex, 482, 54, EYE_BROWN, 0.55)
        circle(ex - 22, 458, 22, WHITE, 0.95)
        circle(ex + 20, 502, 10, WHITE, 0.9)
        # catch-light sparkle
        circle(ex - 22, 458, 8, (255, 255, 255), 1.0)
    # brows: soft light arcs above the eyes
    ellipse(390, 398, 68, 22, (255, 232, 180), 0.55, rot=-0.12)
    ellipse(634, 398, 68, 22, (255, 232, 180), 0.55, rot=0.12)

    # ---- blush cheeks -------------------------------------------------
    ellipse(308, 646, 60, 32, BLUSH, 0.38)
    ellipse(716, 646, 60, 32, BLUSH, 0.38)

    # ---- whisker dots on the muzzle -----------------------------------
    for dx in (-96, -72, -48):
        circle(512 + dx, 692, 4, (150, 100, 60), 0.5)
        circle(512 - dx, 692, 4, (150, 100, 60), 0.5)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        start = y * W * 3
        raw += buf[start:start + W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    size = write_png(OUT_PATH)
    print(f"wrote {OUT_PATH} ({size} bytes)")


if __name__ == "__main__":
    main()
