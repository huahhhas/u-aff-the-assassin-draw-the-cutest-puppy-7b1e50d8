#!/usr/bin/env python3
"""Draw the Cutest Puppy — make.fun bounty entry.

A pure-stdlib procedural drawing program. It renders one cute cartoon
puppy (big glossy eyes, floppy ears, pink tongue, blush cheeks) onto a
1024x1024 canvas using scanline shape fills, then writes a PNG with a
hand-rolled zlib encoder (struct + zlib, no PIL, no network).

Deterministic: fixed constants only, no randomness, no timestamps.
Output: os.environ.get("OUTPUT_DIR", "/output") + "/entry.png"
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
BG_TOP = (255, 243, 226)      # warm cream
BG_BOT = (255, 214, 190)      # soft peach
GLOW = (255, 233, 240)        # pink glow behind the puppy
FUR = (242, 190, 126)         # golden fur
FUR_DARK = (214, 154, 84)     # fur outline / shading
EAR = (201, 138, 75)          # floppy ears
EAR_DARK = (176, 111, 54)     # ear inner
CREAM = (255, 241, 214)       # muzzle / paws
WHITE = (255, 253, 248)
EYE = (58, 42, 30)            # big glossy eyes
NOSE = (74, 50, 38)
TONGUE = (242, 139, 160)
TONGUE_DARK = (217, 106, 130)
BLUSH = (246, 168, 184)
HEART = (244, 114, 140)
HEART_SOFT = (250, 170, 186)
SHADOW = (150, 90, 50)


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def blend(self, x, y, color, alpha):
        """Blend one pixel. alpha in [0, 1]."""
        if x < 0 or y < 0 or x >= self.w or y >= self.h or alpha <= 0.0:
            return
        i = (y * self.w + x) * 3
        if alpha >= 1.0:
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]
            return
        inv = 1.0 - alpha
        self.px[i] = int(self.px[i] * inv + color[0] * alpha + 0.5)
        self.px[i + 1] = int(self.px[i + 1] * inv + color[1] * alpha + 0.5)
        self.px[i + 2] = int(self.px[i + 2] * inv + color[2] * alpha + 0.5)

    def span(self, y, x0, x1, color, alpha=1.0):
        """Fill a horizontal span [x0, x1) on row y, with fractional
        edge coverage for smooth anti-aliased edges."""
        if y < 0 or y >= self.h or alpha <= 0.0:
            return
        if x1 <= x0:
            return
        x0 = max(x0, 0.0)
        x1 = min(x1, float(self.w))
        if x1 <= x0:
            return
        i0 = int(math.floor(x0))
        i1 = int(math.ceil(x1))
        base = y * self.w
        for x in range(i0, i1):
            lo = x0 if x0 > x else float(x)
            hi = x1 if x1 < x + 1 else float(x + 1)
            cov = hi - lo
            if cov <= 0.0:
                continue
            a = alpha * cov
            i = (base + x) * 3
            if a >= 1.0:
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]
            else:
                inv = 1.0 - a
                self.px[i] = int(self.px[i] * inv + color[0] * a + 0.5)
                self.px[i + 1] = int(self.px[i + 1] * inv + color[1] * a + 0.5)
                self.px[i + 2] = int(self.px[i + 2] * inv + color[2] * a + 0.5)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        y0 = max(0, int(math.floor(cy - ry)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry)))
        for y in range(y0, y1 + 1):
            dy = (y + 0.5 - cy) / ry
            if abs(dy) >= 1.0:
                continue
            dx = rx * math.sqrt(1.0 - dy * dy)
            self.span(y, cx - dx, cx + dx, color, alpha)

    def disc(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def poly(self, pts, color, alpha=1.0):
        """Even-odd scanline polygon fill."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                    t = (yc - y1p) / (y2p - y1p)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.span(y, xs[k], xs[k + 1], color, alpha)

    def rot_ellipse_poly(self, cx, cy, rx, ry, deg, steps=48):
        """A rotated ellipse as a polygon (used for the floppy ears)."""
        th = math.radians(deg)
        c, s = math.cos(th), math.sin(th)
        pts = []
        for i in range(steps):
            a = 2.0 * math.pi * i / steps
            ex, ey = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + ex * c - ey * s, cy + ex * s + ey * c))
        return pts

    def thick_line(self, x0, y0, x1, y1, w, color, alpha=1.0):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist) + 1)
        r = w / 2.0
        for i in range(steps + 1):
            t = i / steps
            self.disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, color, alpha)

    def arc(self, cx, cy, r, a0, a1, w, color, alpha=1.0):
        """Arc sampled as small discs; angles in degrees."""
        n = max(4, int(abs(a1 - a0) * r / 12.0))
        prev = None
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            p = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev is not None:
                self.thick_line(prev[0], prev[1], p[0], p[1], w, color, alpha)
            prev = p

    def heart(self, cx, cy, s, color, alpha=1.0):
        """A plump heart centred at (cx, cy), size s (half-width)."""
        self.disc(cx - s * 0.42, cy - s * 0.28, s * 0.52, color, alpha)
        self.disc(cx + s * 0.42, cy - s * 0.28, s * 0.52, color, alpha)
        self.poly([(cx - s * 0.92, cy - s * 0.05),
                   (cx + s * 0.92, cy - s * 0.05),
                   (cx, cy + s * 1.05)], color, alpha)

    def paw_print(self, cx, cy, s, color, alpha=1.0):
        """A tiny paw print: one pad + three toes."""
        self.ellipse(cx, cy, s * 0.62, s * 0.5, color, alpha)
        self.disc(cx - s * 0.55, cy - s * 0.62, s * 0.26, color, alpha)
        self.disc(cx, cy - s * 0.78, s * 0.26, color, alpha)
        self.disc(cx + s * 0.55, cy - s * 0.62, s * 0.26, color, alpha)


def draw():
    cv = Canvas(W, H)

    # ---- background: warm vertical gradient -------------------------
    for y in range(H):
        t = y / (H - 1)
        r = int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t + 0.5)
        g = int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t + 0.5)
        b = int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t + 0.5)
        cv.span(y, 0, W, (r, g, b))

    # ---- soft glow behind the puppy ---------------------------------
    cv.ellipse(512, 540, 440, 430, GLOW, 0.55)
    cv.ellipse(512, 540, 360, 350, (255, 246, 244), 0.5)

    # ---- polka dots --------------------------------------------------
    dots = [(120, 180, 16), (905, 150, 13), (150, 880, 14), (905, 880, 16),
            (95, 480, 11), (930, 520, 12), (300, 120, 10), (720, 110, 12),
            (210, 700, 9), (830, 700, 10)]
    for (x, y, r) in dots:
        cv.disc(x, y, r, (255, 255, 255), 0.35)

    # ---- floating hearts --------------------------------------------
    cv.heart(852, 208, 46, HEART_SOFT, 0.9)
    cv.heart(852, 208, 34, HEART, 0.95)
    cv.heart(168, 258, 26, HEART_SOFT, 0.85)
    cv.heart(888, 420, 20, HEART, 0.8)
    cv.heart(140, 640, 18, HEART_SOFT, 0.8)

    # ---- little paw prints in the corners ---------------------------
    cv.paw_print(150, 838, 26, (190, 130, 85), 0.35)
    cv.paw_print(880, 812, 22, (190, 130, 85), 0.35)

    # ---- ground shadow ----------------------------------------------
    cv.ellipse(512, 928, 310, 40, SHADOW, 0.16)

    # ---- body (mostly hidden behind the big head) -------------------
    cv.ellipse(512, 862, 218, 104, FUR_DARK)
    cv.ellipse(512, 860, 210, 98, FUR)
    cv.ellipse(512, 892, 148, 62, CREAM)  # belly patch

    # ---- floppy ears (behind the head) ------------------------------
    for cx, deg in ((252, 20), (772, -20)):
        ear = cv.rot_ellipse_poly(cx, 478, 102, 212, deg)
        cv.poly(ear, EAR_DARK)
        inner = cv.rot_ellipse_poly(cx, 500, 78, 178, deg)
        cv.poly(inner, EAR)
        inner2 = cv.rot_ellipse_poly(cx, 512, 52, 138, deg)
        cv.poly(inner2, EAR_DARK)

    # ---- head --------------------------------------------------------
    cv.disc(512, 472, 312, FUR_DARK)   # soft outline ring
    cv.disc(512, 472, 304, FUR)

    # forehead tuft: three little scallops on top of the head
    cv.disc(468, 178, 34, FUR)
    cv.disc(512, 164, 38, FUR)
    cv.disc(556, 178, 34, FUR)

    # ---- muzzle / face mask ------------------------------------------
    cv.ellipse(512, 592, 208, 142, CREAM)

    # ---- blush cheeks -------------------------------------------------
    for cx in (332, 692):
        cv.ellipse(cx, 566, 46, 28, BLUSH, 0.5)
        cv.ellipse(cx, 566, 32, 19, BLUSH, 0.55)

    # ---- eyes: huge, glossy ------------------------------------------
    for cx in (396, 628):
        cv.disc(cx, 432, 58, (255, 255, 255))          # eye white
        cv.disc(cx, 432, 58, (120, 70, 35), 0.18)      # soft rim shade
        cv.disc(cx, 436, 45, EYE)                      # dark iris
        cv.disc(cx - 15, 418, 16, WHITE)               # big highlight
        cv.disc(cx + 15, 452, 7, WHITE, 0.9)           # small highlight
        # upper lash line
        cv.arc(cx, 432, 58, 195, 345, 6, (90, 55, 28))
        # three little lashes fanning out
        for (dx, dy, ex, ey) in ((-46, -34, -62, -52), (-56, -12, -76, -20),
                                 (46, -34, 62, -52)):
            cv.thick_line(cx + dx, 432 + dy, cx + ex, 432 + ey, 5,
                          (90, 55, 28))
        # happy eyebrow
        cv.arc(cx, 356, 34, 200, 340, 6, FUR_DARK)

    # ---- nose: plump rounded triangle, point down -------------------
    cv.ellipse(512, 556, 44, 24, NOSE)
    cv.poly([(472, 552), (552, 552), (512, 602)], NOSE)
    cv.disc(512, 600, 13, NOSE)
    cv.ellipse(494, 550, 12, 7, WHITE, 0.75)           # nose shine

    # ---- mouth --------------------------------------------------------
    cv.thick_line(512, 602, 512, 626, 5, NOSE)
    cv.arc(484, 622, 28, 15, 165, 5, NOSE)             # left smile
    cv.arc(540, 622, 28, 15, 165, 5, NOSE)             # right smile

    # ---- tongue sticking out, happy -----------------------------------
    cv.ellipse(512, 692, 46, 64, TONGUE_DARK)
    cv.ellipse(512, 690, 40, 58, TONGUE)
    cv.ellipse(500, 668, 10, 18, (250, 175, 190), 0.8)  # tongue shine
    cv.thick_line(512, 648, 512, 726, 4, TONGUE_DARK)

    # ---- muzzle freckles ----------------------------------------------
    for (x, y) in [(438, 600), (462, 622), (586, 600), (562, 622)]:
        cv.disc(x, y, 4, (160, 110, 70), 0.7)

    # ---- front paws ----------------------------------------------------
    for cx in (392, 632):
        cv.ellipse(cx, 912, 84, 52, FUR_DARK)
        cv.ellipse(cx, 910, 78, 48, CREAM)
        cv.thick_line(cx - 22, 892, cx - 22, 936, 4, (200, 150, 100))
        cv.thick_line(cx + 22, 892, cx + 22, 936, 4, (200, 150, 100))

    # ---- soft white frame ----------------------------------------------
    cv.ellipse(512, 512, 500, 500, (255, 255, 255), 0.0)  # no-op, keeps order clear
    return cv


# ---------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: None
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    cv = draw()
    size = write_png(cv, path)
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
