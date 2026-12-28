"""Epic Mythology Animation Studio V2 — Skia ink & lighting helpers (bundled for Shani Saga)."""
import json
import math
import random
import re
from functools import lru_cache
from math import cos, hypot, pi, sin
from pathlib import Path
import numpy as np
import skia as sk

# Traditional Tholu Bommalata / V2 Studio Palette Anchors
I = "241827"  # Near-black plum ink contour
G = "e9aa46"  # Antique gold filigree
Y = "fff0a6"  # Warm ivory highlight
R = "ad3623"  # Vermilion / crimson accent
D = "733536"  # Deep terracotta / maroon shade


def col(c: str, a: float = 1.0) -> int:
    a = max(0.0, min(1.0, a))
    return (round(255 * a) << 24) | int(c.lstrip("#"), 16)


def mix_hex(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    v1 = int(c1.lstrip("#"), 16)
    v2 = int(c2.lstrip("#"), 16)
    r = round(((v1 >> 16) & 255) * (1 - t) + ((v2 >> 16) & 255) * t)
    g = round(((v1 >> 8) & 255) * (1 - t) + ((v2 >> 8) & 255) * t)
    b = round((v1 & 255) * (1 - t) + (v2 & 255) * t)
    return f"{r:02x}{g:02x}{b:02x}"


def ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def ease_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 3


def ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 4 * u * u * u if u < 0.5 else 1 - ((-2 * u + 2) ** 3) / 2


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def sample_keys(keys, u: float) -> float:
    if isinstance(keys, (int, float)):
        return float(keys)
    if u <= keys[0][0]:
        return float(keys[0][1])
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if u <= b:
            span = max(1e-6, b - a)
            return x + (y - x) * ease((u - a) / span)
    return float(keys[-1][1])


@lru_cache(4096)
def paint(c: str, w: float = 0.0, a: float = 1.0, blend: str = "src_over") -> sk.Paint:
    p = sk.Paint(Color=col(c, a), AntiAlias=True)
    if w > 0:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    if blend == "plus":
        p.setBlendMode(sk.BlendMode.kPlus)
    elif blend == "screen":
        p.setBlendMode(sk.BlendMode.kScreen)
    elif blend == "multiply":
        p.setBlendMode(sk.BlendMode.kMultiply)
    return p


@lru_cache(2048)
def path(d: str) -> sk.Path:
    p = sk.Path()
    it = iter(re.findall(r"[MLQCZ]|-?[0-9.]+", d))
    for op in it:
        fn, n = {
            "M": (p.moveTo, 2),
            "L": (p.lineTo, 2),
            "Q": (p.quadTo, 4),
            "C": (p.cubicTo, 6),
            "Z": (p.close, 0),
        }[op]
        fn(*(float(next(it)) for _ in range(n)))
    return p


@lru_cache(4)
def grain_img(w: int, h: int) -> sk.Image:
    rng = np.random.default_rng(432)
    v = rng.integers(0, 256, (h, w), dtype=np.uint8)
    b = np.empty((h, w, 4), np.uint8)
    b[:, :, :3] = v[:, :, None]
    b[:, :, 3] = 7
    return sk.Image.fromarray(b)


class Pen:
    def __init__(self, c: sk.Canvas):
        self.c = c

    def push(self, x: float = 0, y: float = 0, z: float = 1, r: float = 0, sy=None):
        self.c.save()
        self.c.translate(x, y)
        if r:
            self.c.rotate(r)
        self.c.scale(z, z if sy is None else sy)

    def pop(self):
        self.c.restore()

    def shape(self, fn, obj, f=None, b=None, w: float = 1.5, a: float = 1.0):
        if a <= 0.002:
            return
        if f:
            fn(obj, paint(f, 0, a))
        if b:
            fn(obj, paint(b, w, a))

    def e(self, x, y, u, v, f=None, b=None, w: float = 1.5, a: float = 1.0):
        self.shape(self.c.drawOval, sk.Rect.MakeLTRB(x - u, y - v, x + u, y + v), f, b, w, a)

    def box(self, x, y, u, v, f=None, b=None, w: float = 1.5, a: float = 1.0):
        self.shape(self.c.drawRect, sk.Rect.MakeXYWH(x, y, u, v), f, b, w, a)

    def rbox(self, x, y, u, v, rx, f=None, b=None, w: float = 1.5, a: float = 1.0):
        self.shape(self.c.drawRRect, sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(x, y, u, v), rx, rx), f, b, w, a)

    def p(self, d, f=None, b=I, w: float = 1.5, a: float = 1.0):
        self.shape(self.c.drawPath, path(d), f, b, w, a)

    def path_obj(self, obj: sk.Path, f=None, b=I, w: float = 1.5, a: float = 1.0):
        self.shape(self.c.drawPath, obj, f, b, w, a)

    def l(self, x, y, u, v, f=I, w: float = 1.5, a: float = 1.0):
        if a <= 0.002:
            return
        self.c.drawLine(x, y, u, v, paint(f, w, a))

    def poly(self, pts, f=None, b=None, w: float = 1.0, a: float = 1.0):
        if a <= 0.002:
            return
        p = sk.Path()
        p.addPoly(pts, True)
        self.shape(self.c.drawPath, p, f, b, w, a)

    def glow(self, x, y, r, f, a: float = 1.0, blend: str = "plus"):
        if a <= 0.003 or r <= 1:
            return
        q = sk.Paint(AntiAlias=True)
        q.setShader(
            sk.GradientShader.MakeRadial(
                (x, y), r, [col(f, a), col(f, a * 0.42), col(f, 0.0)], [0.0, 0.36, 1.0]
            )
        )
        if blend == "plus":
            q.setBlendMode(sk.BlendMode.kPlus)
        elif blend == "screen":
            q.setBlendMode(sk.BlendMode.kScreen)
        self.c.drawCircle(x, y, r, q)

    def grad(self, x, y, u, v, colors, a: float = 1.0):
        q = sk.Paint()
        q.setShader(
            sk.GradientShader.MakeLinear([(x, y), (x, y + v)], [col(k, a) for k in colors])
        )
        self.c.drawRect(sk.Rect.MakeXYWH(x, y, u, v), q)

    def jewel(self, x, y, r, f=R):
        self.e(x, y, r, r, G, I, max(0.8, r * 0.13))
        self.e(x, y, r * 0.64, r * 0.64, f, I, max(0.6, r * 0.09))
        self.e(x + r * 0.2, y - r * 0.25, r * 0.19, r * 0.19, Y)

    def filigree(self, x, y, r, n=12, c="fff4ba"):
        for i in range(n):
            ang = 2 * pi * i / n
            self.e(x + r * cos(ang), y + r * sin(ang), 1.2, 1.2, c, D, 0.5)

    def sun_disc(self, x, y, r, n=24, outer=G, inner=Y, stroke=D):
        for j in range(n):
            self.push(x, y, r / 100.0, j * 360.0 / n)
            self.p("M-9 -72 Q-10 -80 0 -102 Q10 -80 9 -72Z", outer, stroke, 1.1)
            self.e(0, -84, 2.2, 4.2, inner)
            self.pop()
        self.e(x, y, r * 0.74, r * 0.74, outer, stroke, max(1.0, r * 0.025))
        self.e(x, y, r * 0.64, r * 0.64, inner, stroke, max(0.8, r * 0.015))


def draw_rays(p: Pen, x: float, y: float, t: float, strength: float, color: str = "ffe596"):
    if strength <= 0.01:
        return
    for i in range(-9, 10):
        a = i * 0.115 + 0.045 * sin(t * 0.73 + i)
        b = a + 0.022 + 0.055 * (i % 3 == 0)
        al = strength * (0.042 + 0.048 * cos(i * 2) ** 2)
        p.poly([(x, y), (x + 2200 * a, y + 2200), (x + 2200 * b, y + 2200)], color, a=al)


def draw_grade(p: Pen, w: int, h: int, vig_alpha: float = 0.48, fade: float = 0.0, tint: str = None, tint_a: float = 0.0):
    if tint and tint_a > 0.002:
        p.box(0, 0, w, h, tint, a=tint_a)
    p.c.drawImage(grain_img(w, h), 0, 0)
    q = sk.Paint()
    q.setShader(
        sk.GradientShader.MakeRadial(
            (w * 0.5, h * 0.47),
            hypot(w, h) * 0.56,
            [col("130e20", 0.0), col("130e20", 0.0), col("130e20", vig_alpha)],
            [0.0, 0.46, 1.0],
        )
    )
    p.c.drawRect(sk.Rect.MakeWH(w, h), q)
    if fade > 0.002:
        p.box(0, 0, w, h, "0e0916", a=fade)
