"""V3 Museum-Grade Illustrated Tholu Bommalata Puppet & Articulated 5-Finger Hand Engine.

Major upgrades over v2:
- 13 custom hand-painted Tholu Bommalata RGBA character puppets (unique faces, builds,
  ages, genders, crowns/hair, jewelry, dhotis/sarees) extracted cleanly with zero white halo.
- 4 bespoke painterly single-shot minor roles (stranger, guard, princess, astronomer)
  with completely unique silhouettes, faces, gradients, and perforation dots.
- TRUE tapered anatomical painted-leather arms (bicep -> elbow -> forearm -> wrist)
  with 3-tone stained-leather shading, armlets, bangles, brass pivot pins, and dark plum ink.
- TRUE sculpted 5-fingered articulated hands (palm + thumb + 4 jointed fingers + nails)
  supporting 9 poses: open, bless, namaskar, grip, point, shield, cradle, push, fist.
- Two-pass weapon/prop grip parenting: palm behind -> prop locked to exact (hx, hy, wrist_deg)
  -> curled fingers & thumb wrapping cleanly IN FRONT of the hilt/handle!
- Exact world-space target IK override (hands lock to oil-press beam, horse reins, baby, pot).
- Curated exact eye coordinates for real blinking eyelids, gaze glint, and glowing eyes/third eye.
- Returns full kinematic telemetry (anchors, IK error, ground contact) for automated motion QC.
"""
import json
import math
from math import acos, atan2, cos, hypot, pi, sin
from pathlib import Path
import skia as sk
from ink import D, G, I, Pen, R, Y, col, ease, lerp, paint

ROOT = Path(__file__).resolve().parent.parent
PUPPETS_DIR = ROOT / "art" / "puppets"
PROPS_DIR = ROOT / "art" / "props"
_RIG_META = None
_PUPPET_IMGS: dict[str, sk.Image] = {}
_PROP_IMGS: dict[str, sk.Image] = {}


def load_rig_meta() -> dict:
    global _RIG_META
    if _RIG_META is None:
        _RIG_META = json.loads((PUPPETS_DIR / "rig_meta.json").read_text(encoding="utf-8"))
    return _RIG_META


def get_puppet_img(key: str) -> sk.Image | None:
    if key in _PUPPET_IMGS:
        return _PUPPET_IMGS[key]
    p = PUPPETS_DIR / f"{key}.png"
    if not p.exists():
        return None
    data = sk.Data.MakeWithCopy(p.read_bytes())
    im = sk.Image.MakeFromEncoded(data)
    if im is not None:
        _PUPPET_IMGS[key] = im
    return im


def get_prop_img(key: str) -> sk.Image | None:
    if key in _PROP_IMGS:
        return _PROP_IMGS[key]
    p = PROPS_DIR / f"{key}.png"
    if not p.exists():
        return None
    data = sk.Data.MakeWithCopy(p.read_bytes())
    im = sk.Image.MakeFromEncoded(data)
    if im is not None:
        _PROP_IMGS[key] = im
    return im


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def shade_hex(h: str, factor: float) -> str:
    r, g, b = hex_rgb(h)
    r = max(0, min(255, int(round(r * factor))))
    g = max(0, min(255, int(round(g * factor))))
    b = max(0, min(255, int(round(b * factor))))
    return f"{r:02x}{g:02x}{b:02x}"


def make_leather_paint(x1, y1, x2, y2, hi_hex: str, mid_hex: str, sh_hex: str, alpha: float = 1.0) -> sk.Paint:
    """3-tone cross-axis stained-leather gradient matching illustrated Tholu Bommalata puppets."""
    p = sk.Paint()
    p.setAntiAlias(True)
    c1 = col(hi_hex.lstrip("#"), alpha)
    c2 = col(mid_hex.lstrip("#"), alpha)
    c3 = col(sh_hex.lstrip("#"), alpha)
    p.setShader(sk.GradientShader.MakeLinear(
        [(x1, y1), (x2, y2)],
        [c1, c2, c3],
        [0.0, 0.48, 1.0],
    ))
    return p


def solve_ik(sx: float, sy: float, tx: float, ty: float, l1: float, l2: float, bend: int = 1):
    """2-bone analytical IK returning elbow, clamped hand, and stretch error in px."""
    dx, dy = tx - sx, ty - sy
    raw_d = hypot(dx, dy)
    min_d = max(4.0, abs(l1 - l2) + 2.0)
    max_d = l1 + l2 - 0.5
    d = max(min_d, min(max_d, raw_d))
    cos_a = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d)))
    base = atan2(dy, dx)
    theta = base + bend * acos(cos_a)
    ex, ey = sx + l1 * cos(theta), sy + l1 * sin(theta)
    if raw_d > 1e-4:
        hx, hy = sx + dx * (d / raw_d), sy + dy * (d / raw_d)
    else:
        hx, hy = sx + d, sy
    err = max(abs(hypot(ex - sx, ey - sy) - l1), abs(hypot(hx - ex, hy - ey) - l2))
    return ex, ey, hx, hy, err


def draw_brass_pin(p: Pen, x: float, y: float, r: float):
    """Authentic round brass Tholu Bommalata pivot rivet pin."""
    p.e(x, y, r, r, "c99b42", I, max(0.8, r * 0.24))
    p.e(x, y, r * 0.56, r * 0.56, "f5d98e", "6e4a18", max(0.6, r * 0.14))
    p.e(x - r * 0.18, y - r * 0.18, r * 0.22, r * 0.22, "fff6d1")


def draw_tapered_limb(
    p: Pen,
    x1: float, y1: float,
    x2: float, y2: float,
    r1: float, r2: float,
    skin: str, skin_hi: str, skin_sh: str,
    gold: str = "d6a442",
    ornate: bool = True,
    band_at: float = 0.0,
    bangle: bool = False,
    pin_start: bool = True,
    dim: float = 0.0,
):
    """Draw a sculpted anatomical tapered painted-leather limb segment (bicep or forearm)."""
    dx, dy = x2 - x1, y2 - y1
    length = max(2.0, hypot(dx, dy))
    ang = math.degrees(atan2(dy, dx))
    rm = (r1 + r2) * 0.56

    s_mid = skin.lstrip("#")
    s_hi = skin_hi.lstrip("#")
    s_sh = skin_sh.lstrip("#")

    p.push(x1, y1, 1.0, ang)
    limb = sk.Path()
    limb.moveTo(0, -r1 * 0.96)
    limb.quadTo(length * 0.44, -rm * 1.12, length, -r2 * 0.96)
    limb.arcTo(sk.Rect.MakeXYWH(length - r2, -r2, 2 * r2, 2 * r2), -90, 180, False)
    limb.quadTo(length * 0.44, rm * 1.10, 0, r1 * 0.96)
    limb.arcTo(sk.Rect.MakeXYWH(-r1, -r1, 2 * r1, 2 * r1), 90, 180, False)
    limb.close()

    grad_p = make_leather_paint(0, -max(r1, r2), 0, max(r1, r2), s_hi, s_mid, s_sh)
    p.c.drawPath(limb, grad_p)
    if dim > 0.01:
        p.c.drawPath(limb, paint("1c1020", 0.0, dim))
    p.c.drawPath(limb, paint(I, max(1.6, r1 * 0.16), 0.96))

    # Subtle warm backlit top rim highlight
    rim = sk.Path()
    rim.moveTo(length * 0.12, -r1 * 0.62)
    rim.quadTo(length * 0.48, -rm * 0.72, length * 0.88, -r2 * 0.58)
    p.c.drawPath(rim, paint(s_hi, max(1.0, r2 * 0.18), 0.55))

    # Ornate armlet (keyura) or leather strap on upper arm
    if ornate and band_at > 0.05:
        bx = length * band_at
        br = lerp(r1, r2, band_at) * 1.12
        p.box(bx - br * 0.34, -br, br * 0.68, br * 2.0, gold.lstrip("#"), I, 1.4)
        p.poly([(bx - br * 0.25, -br * 0.45), (bx + br * 0.45, 0), (bx - br * 0.25, br * 0.45)], "f7db86", I, 1.0)
        p.e(bx + br * 0.02, 0, max(2.2, br * 0.24), max(2.2, br * 0.24), R, I, 0.8)

    # Wrist bangles (kangan) on forearm
    if bangle:
        for idx, frac in enumerate((0.80, 0.88, 0.94) if ornate else (0.87,)):
            bx = length * frac
            br = lerp(r1, r2, frac) * 1.12
            p.box(bx - 2.2, -br, 4.4, br * 2.0, gold.lstrip("#"), I, 1.1)
            if ornate and idx == 1:
                p.e(bx, 0, max(1.8, br * 0.2), max(1.8, br * 0.2), R, I, 0.5)

    if pin_start:
        draw_brass_pin(p, 0, 0, max(3.6, r1 * 0.40))
    p.pop()


def _finger_capsule(p: Pen, x1: float, y1: float, ang_deg: float, length: float, w: float, skin: str, hi: str, sh: str, ink_w: float = 1.25, nail: bool = True, dim: float = 0.0):
    p.push(x1, y1, 1.0, ang_deg)
    path = sk.Path()
    path.moveTo(0, -w * 0.52)
    path.lineTo(length * 0.84, -w * 0.42)
    path.arcTo(sk.Rect.MakeXYWH(length - w * 0.42, -w * 0.42, w * 0.84, w * 0.84), -90, 180, False)
    path.lineTo(0, w * 0.52)
    path.arcTo(sk.Rect.MakeXYWH(-w * 0.45, -w * 0.45, w * 0.9, w * 0.9), 90, 180, False)
    path.close()
    p.c.drawPath(path, make_leather_paint(0, -w, 0, w, hi, skin, sh))
    if dim > 0.01:
        p.c.drawPath(path, paint("1c1020", 0.0, dim))
    p.c.drawPath(path, paint(I, ink_w, 0.96))
    # Subtle knuckle crease
    p.l(length * 0.48, -w * 0.28, length * 0.48, w * 0.28, sh, max(0.7, w * 0.14), 0.72)
    if nail:
        p.e(length * 0.88, -w * 0.04, max(1.2, w * 0.24), max(0.9, w * 0.17), "f7e2d0", sh, 0.45)
    p.pop()


def draw_hand_v3(
    p: Pen,
    hx: float, hy: float,
    wrist_deg: float,
    hs: float,
    pose: str,
    skin: str, skin_hi: str, skin_sh: str,
    layer: str = "all",
    dim: float = 0.0,
    glow_color: str = None,
):
    """Sculpted 5-fingered Tholu Bommalata articulated hand!
    hs = hand scale (typically palm length ~ 16-26 px).
    layer = 'all' | 'back' (palm behind prop) | 'front' (curled fingers + thumb wrapping prop!).
    """
    sm = skin.lstrip("#")
    sh_h = skin_hi.lstrip("#")
    sd = skin_sh.lstrip("#")
    ink_w = max(1.0, hs * 0.078)
    fw = hs * 0.235  # individual finger width

    p.push(hx, hy, 1.0, wrist_deg)

    if pose == "none":
        p.pop()
        return

    if pose == "namaskar":
        # Classic side-profile pressed prayer palms (Anjali Mudra) — clearly two layered palms!
        if layer in ("all", "back"):
            # Far palm peeking slightly behind
            p.push(-1.5, -2.5, 1.0, -5)
            pp = sk.Path()
            pp.moveTo(-hs * 0.15, hs * 0.30)
            pp.quadTo(hs * 0.32, hs * 0.42, hs * 0.80, hs * 0.15)
            pp.lineTo(hs * 1.15, -hs * 0.12)
            pp.quadTo(hs * 0.65, -hs * 0.36, -hs * 0.12, -hs * 0.26)
            pp.close()
            p.c.drawPath(pp, make_leather_paint(0, -hs * 0.4, 0, hs * 0.4, sm, sd, sd))
            p.c.drawPath(pp, paint(I, ink_w, 0.92))
            p.pop()
            # Near sculpted palm
            palm = sk.Path()
            palm.moveTo(-hs * 0.16, hs * 0.34)
            palm.quadTo(hs * 0.28, hs * 0.42, hs * 0.64, hs * 0.24)
            palm.lineTo(hs * 0.68, -hs * 0.22)
            palm.quadTo(hs * 0.24, -hs * 0.34, -hs * 0.14, -hs * 0.26)
            palm.close()
            p.c.drawPath(palm, make_leather_paint(0, -hs * 0.35, 0, hs * 0.4, sh_h, sm, sd))
            p.c.drawPath(palm, paint(I, ink_w))
            # Aligned stacked straight prayer fingers pointing out/up
            for i, (fy, fl) in enumerate([(-0.18, 0.62), (-0.06, 0.72), (0.07, 0.66), (0.19, 0.52)]):
                _finger_capsule(p, hs * 0.54, hs * fy, -6 + i * 2.5, hs * fl, fw * 0.88, sm, sh_h, sd, ink_w, nail=(i == 0))
            # Folded thumb along near side
            _finger_capsule(p, hs * 0.06, -hs * 0.18, -28, hs * 0.52, fw * 1.05, sm, sh_h, sd, ink_w)
            p.l(hs * 0.20, hs * 0.08, hs * 0.50, hs * 0.06, sd, max(0.8, hs * 0.04), 0.55)
        p.pop()
        return

    if pose == "bless":
        # Abhaya Mudra — graceful upright open blessing palm!
        if layer in ("all", "back"):
            if glow_color:
                p.glow(hs * 0.55, 0, hs * 2.1, glow_color, 0.45)
            palm = sk.Path()
            palm.moveTo(-hs * 0.14, hs * 0.34)
            palm.quadTo(hs * 0.36, hs * 0.48, hs * 0.70, hs * 0.26)
            palm.lineTo(hs * 0.72, -hs * 0.28)
            palm.quadTo(hs * 0.30, -hs * 0.42, -hs * 0.12, -hs * 0.28)
            palm.close()
            p.c.drawPath(palm, make_leather_paint(0, -hs * 0.45, 0, hs * 0.45, sh_h, sm, sd))
            p.c.drawPath(palm, paint(I, ink_w))
            # Sacred faint gold lotus/chakra mark inside open palm
            p.e(hs * 0.32, 0, hs * 0.14, hs * 0.14, None, "f6cf6b", max(0.8, hs * 0.05), 0.65)
            # Four aligned slightly curved upward fingers
            for i, (fy, fl, ang) in enumerate([(-0.22, 0.62, -10), (-0.08, 0.74, -4), (0.07, 0.68, 2), (0.21, 0.52, 8)]):
                _finger_capsule(p, hs * 0.60, hs * fy, ang, hs * fl, fw * 0.90, sm, sh_h, sd, ink_w)
            # Open thumb extending naturally
            _finger_capsule(p, hs * 0.08, -hs * 0.26, -54, hs * 0.54, fw * 1.06, sm, sh_h, sd, ink_w)
        p.pop()
        return

    if pose == "point":
        # Commanding pointing index finger + 3 curled fingers + thumb!
        if layer in ("all", "back"):
            palm = sk.Path()
            palm.moveTo(-hs * 0.14, hs * 0.30)
            palm.quadTo(hs * 0.30, hs * 0.40, hs * 0.62, hs * 0.26)
            palm.lineTo(hs * 0.66, -hs * 0.24)
            palm.quadTo(hs * 0.24, -hs * 0.36, -hs * 0.12, -hs * 0.26)
            palm.close()
            p.c.drawPath(palm, make_leather_paint(0, -hs * 0.4, 0, hs * 0.4, sh_h, sm, sd))
            if dim > 0.01:
                p.c.drawPath(palm, paint("1c1020", 0.0, dim))
            p.c.drawPath(palm, paint(I, ink_w))
            # Extended commanding index finger!
            _finger_capsule(p, hs * 0.56, -hs * 0.18, -3, hs * 0.86, fw * 0.94, sm, sh_h, sd, ink_w, dim=dim)
            if glow_color:
                p.glow(hs * 1.44, -hs * 0.22, hs * 1.2, glow_color, 0.62)
            # Three curled fingers folded tightly against palm
            for i, (fy, fl) in enumerate([(-0.02, 0.38), (0.11, 0.35), (0.24, 0.30)]):
                _finger_capsule(p, hs * 0.52, hs * fy, 128 + i * 8, hs * fl, fw * 0.90, sm, sh_h, sd, ink_w, nail=False, dim=dim)
            # Folded thumb locking over curled middle finger
            _finger_capsule(p, hs * 0.18, -hs * 0.22, 46, hs * 0.46, fw * 1.05, sm, sh_h, sd, ink_w, nail=False, dim=dim)
        p.pop()
        return

    if pose == "grip":
        # Two-pass weapon/pot/reins grip!
        # 'back' = base palm + thumb heel behind handle
        # 'front' = 4 sculpted curled fingers + thumb wrapping cleanly IN FRONT of handle!
        if layer in ("all", "back"):
            palm = sk.Path()
            palm.moveTo(-hs * 0.22, hs * 0.28)
            palm.quadTo(hs * 0.18, hs * 0.42, hs * 0.48, hs * 0.24)
            palm.lineTo(hs * 0.48, -hs * 0.28)
            palm.quadTo(hs * 0.14, -hs * 0.38, -hs * 0.20, -hs * 0.24)
            palm.close()
            p.c.drawPath(palm, make_leather_paint(0, -hs * 0.4, 0, hs * 0.4, sh_h, sm, sd))
            if dim > 0.01:
                p.c.drawPath(palm, paint("1c1020", 0.0, dim))
            p.c.drawPath(palm, paint(I, ink_w))
        if layer in ("all", "front"):
            # 4 rounded gripping fingers wrapping across the shaft right over x=0!
            for i, fy in enumerate((-0.26, -0.09, 0.08, 0.24)):
                fw_i = fw * (0.95 if i < 3 else 0.85)
                _finger_capsule(p, hs * 0.32, hs * fy, 178, hs * (0.56 if i < 3 else 0.48), fw_i, sm, sh_h, sd, ink_w, nail=True, dim=dim)
            # Strong thumb wrapping opposite side across top of fingers!
            _finger_capsule(p, -hs * 0.12, -hs * 0.28, 36, hs * 0.56, fw * 1.12, sm, sh_h, sd, ink_w, nail=False, dim=dim)
        p.pop()
        return

    if pose == "fist":
        if layer in ("all", "back"):
            palm = sk.Path()
            palm.addRRect(sk.RRect.MakeRectXY(sk.Rect.MakeXYWH(-hs * 0.12, -hs * 0.30, hs * 0.66, hs * 0.60), hs * 0.20, hs * 0.20))
            p.c.drawPath(palm, make_leather_paint(0, -hs * 0.35, 0, hs * 0.35, sh_h, sm, sd))
            if dim > 0.01:
                p.c.drawPath(palm, paint("1c1020", 0.0, dim))
            p.c.drawPath(palm, paint(I, ink_w))
            for i, fy in enumerate((-0.21, -0.07, 0.07, 0.21)):
                p.l(hs * 0.24, hs * fy, hs * 0.52, hs * fy, sd, ink_w * 0.85, 0.9)
            _finger_capsule(p, hs * 0.02, -hs * 0.26, 48, hs * 0.48, fw * 1.08, sm, sh_h, sd, ink_w, nail=False, dim=dim)
        p.pop()
        return

    if pose == "cradle":
        # Gentle cupped upturned palm supporting baby/lotus/meditation mudra!
        if layer in ("all", "back"):
            palm = sk.Path()
            palm.moveTo(-hs * 0.16, hs * 0.24)
            palm.quadTo(hs * 0.30, hs * 0.44, hs * 0.72, hs * 0.22)
            palm.lineTo(hs * 0.68, -hs * 0.14)
            palm.quadTo(hs * 0.26, -hs * 0.02, -hs * 0.14, -hs * 0.20)
            palm.close()
            p.c.drawPath(palm, make_leather_paint(0, -hs * 0.25, 0, hs * 0.4, sh_h, sm, sd))
            if dim > 0.01:
                p.c.drawPath(palm, paint("1c1020", 0.0, dim))
            p.c.drawPath(palm, paint(I, ink_w))
            for i, (ang, fl) in enumerate([(-16, 0.56), (-8, 0.64), (0, 0.58), (8, 0.46)]):
                _finger_capsule(p, hs * 0.60, hs * (-0.10 + i * 0.115), ang, hs * fl, fw * 0.92, sm, sh_h, sd, ink_w, dim=dim)
            _finger_capsule(p, hs * 0.06, -hs * 0.20, -28, hs * 0.46, fw * 1.04, sm, sh_h, sd, ink_w, dim=dim)
        p.pop()
        return

    if pose in ("shield", "push"):
        # Flat braced open palm (shielding eyes or pushing wooden beam!)
        if layer in ("all", "back"):
            palm = sk.Path()
            palm.moveTo(-hs * 0.14, hs * 0.30)
            palm.quadTo(hs * 0.28, hs * 0.44, hs * 0.62, hs * 0.24)
            palm.lineTo(hs * 0.62, -hs * 0.24)
            palm.quadTo(hs * 0.24, -hs * 0.36, -hs * 0.14, -hs * 0.24)
            palm.close()
            p.c.drawPath(palm, make_leather_paint(0, -hs * 0.4, 0, hs * 0.4, sh_h, sm, sd))
            if dim > 0.01:
                p.c.drawPath(palm, paint("1c1020", 0.0, dim))
            p.c.drawPath(palm, paint(I, ink_w))
            spread = (-14, -5, 4, 14) if pose == "shield" else (-6, 0, 5, 11)
            lens = (0.58, 0.70, 0.64, 0.50)
            for i, (ang, fl) in enumerate(zip(spread, lens)):
                _finger_capsule(p, hs * 0.52, hs * (-0.20 + i * 0.13), ang, hs * fl, fw * 0.88, sm, sh_h, sd, ink_w, dim=dim)
            _finger_capsule(p, hs * 0.06, -hs * 0.24, -56, hs * 0.48, fw * 1.05, sm, sh_h, sd, ink_w, dim=dim)
        p.pop()
        return

    # Default 'open' — natural slightly fanned relaxed 5-fingered hand!
    if layer in ("all", "back"):
        palm = sk.Path()
        palm.moveTo(-hs * 0.14, hs * 0.30)
        palm.quadTo(hs * 0.30, hs * 0.40, hs * 0.64, hs * 0.24)
        palm.lineTo(hs * 0.64, -hs * 0.26)
        palm.quadTo(hs * 0.24, -hs * 0.36, -hs * 0.12, -hs * 0.24)
        palm.close()
        p.c.drawPath(palm, make_leather_paint(0, -hs * 0.4, 0, hs * 0.4, sh_h, sm, sd))
        if dim > 0.01:
            p.c.drawPath(palm, paint("1c1020", 0.0, dim))
        p.c.drawPath(palm, paint(I, ink_w))
        for i, (ang, fl) in enumerate([(-14, 0.58), (-4, 0.69), (6, 0.63), (18, 0.48)]):
            _finger_capsule(p, hs * 0.55, hs * (-0.19 + i * 0.125), ang, hs * fl, fw * 0.88, sm, sh_h, sd, ink_w, dim=dim)
        _finger_capsule(p, hs * 0.08, -hs * 0.22, -48, hs * 0.48, fw * 1.04, sm, sh_h, sd, ink_w, dim=dim)
    p.pop()


# ---- Sculpted Mythic Props ----
def draw_lamp(p: Pen, x, y, s, t, lit=1.0):
    p.push(x, y, s)
    p.p("M-34 0 Q0 6 34 0 Q30 14 5 18 L3 62 L24 72 L24 77 L-24 77 L-24 72 L-3 62 L-5 18 Q-30 14 -34 0Z", "8e4526", I, 2.0)
    for h, w in [(3, 30), (11, 19), (22, 9), (53, 9), (69, 18), (74, 23)]:
        p.l(-w, h, w, h, G, 2.0)
    p.l(0, 27, 0, 49, G, 2.0)
    if lit > 0.02:
        u = sin(11 * t + x * 0.61) * 0.09 + 0.07 * cos(t * 17 + y)
        p.glow(0, -14, (112 + u * 85) * lit, "ff7a1f", 0.56 * lit)
        p.glow(0, -13, 48 * lit, "ffcf3b", 0.78 * lit)
        p.push(0, 1, lit, 7 * sin(7 * t + y + x * 0.68), (1 + u) * lit)
        p.p("M0 0 Q-16 -4 1 -36 Q2 -28 8 -15 Q13 -5 0 0", "ffb221", None)
        p.e(0, -9, 4.5, 9.5, "fffbd5")
        p.pop()
    p.pop()


def draw_oil_pot(p: Pen, x, y, s, tilt_deg=38.0, pour=0.0, t=0.0):
    """Ornate brass kalasha oil vessel centered near its side-handle/neck grip point (0, 0)."""
    p.push(x, y, s, tilt_deg)
    # Handle rim sits right around (0, 0) so gripping fingers hold the pot naturally!
    p.p("M-18 -20 L18 -20 L13 -6 Q36 8 28 32 Q15 48 0 48 Q-15 48 -28 32 Q-36 8 -13 -6 Z", "c98d32", I, 2.4)
    p.p("M-12 -14 L-10 -2 Q-26 10 -20 30 Q-12 40 0 40 L-6 12 Z", "f0be59", None, a=0.45)
    p.l(-18, -20, 18, -20, Y, 3.2)
    p.l(-25, 16, 25, 16, Y, 2.2)
    p.e(0, 16, 4.5, 4.5, R, I, 0.9)
    p.glow(0, -24, 34 * pour, "ffcf40", 0.52 * pour)
    p.pop()


def draw_swaddled_baby(p: Pen, x, y, s, t):
    """Painted dark-as-amavasya newborn baby Shani cradled gently inside Chhaya's cupped hands."""
    bob = 2.5 * sin(t * 2.2)
    p.push(x, y + bob, s, 14.0 + 2.0 * sin(t * 1.4))
    p.glow(0, 0, 92, "8fa2ff", 0.42)
    im = get_prop_img("baby_shani")
    if im is not None:
        iw, ih = im.width(), im.height()
        dh = 114.0
        dw = dh * (iw / ih)
        samp = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
        bp = sk.Paint()
        bp.setAntiAlias(True)
        p.c.drawImageRect(im, sk.Rect.MakeXYWH(0, 0, iw, ih), sk.Rect.MakeXYWH(-dw * 0.5, -dh * 0.5, dw, dh), samp, bp)
    else:
        p.p("M-48 -10 Q-12 -32 34 -14 Q56 2 34 24 Q-12 36 -50 16 Q-58 2 -48 -10 Z", "4d356b", I, 2.3)
        p.e(-22, -4, 18, 17, "383c5e", I, 2.0)
    p.pop()


def draw_throne(p: Pen, x, y, s):
    p.push(x, y, s)
    p.p("M-96 0 L-96 -240 Q-92 -328 0 -366 Q92 -328 96 -240 L96 0 Z", "7c2130", I, 3.2)
    p.p("M-78 -12 L-78 -232 Q-74 -304 0 -336 Q74 -304 78 -232 L78 -12 Z", "591722", G, 3.5)
    p.sun_disc(0, -252, 44, 18, G, Y, D)
    for sx in (-98, 98):
        p.box(sx - 10, -250, 20, 250, G, I, 2.2)
        p.jewel(sx, -258, 12, R)
    p.box(-116, -98, 232, 34, G, I, 2.5)
    p.box(-106, -112, 212, 18, "b82d38", I, 2.0)
    p.box(-130, -24, 260, 24, "5e3e28", G, 2.5)
    p.pop()


def draw_trishula(p: Pen, x, y, deg, s, t, glow=0.6):
    p.push(x, y, s, deg)
    p.glow(0, -170, 86, "ffdd77", 0.45 * glow)
    p.l(0, 120, 0, -180, I, 11.0)
    p.l(0, 120, 0, -180, G, 6.5)
    p.p("M-42 -192 Q-46 -138 0 -132 Q46 -138 42 -192 Q26 -152 0 -146 Q-26 -152 -42 -192Z", G, I, 2.0)
    p.poly([(-10, -148), (0, -236), (10, -148)], Y, I, 2.0)
    p.poly([(-18, -110), (0, -96), (18, -110)], R, I, 1.6)
    p.poly([(-18, -110), (-18, -82), (0, -96)], R, I, 1.6)
    p.poly([(18, -110), (18, -82), (0, -96)], R, I, 1.6)
    p.pop()


def draw_iron_danda(p: Pen, x, y, deg, s, t, glow=0.3):
    p.push(x, y, s, deg)
    p.l(0, 145, 0, -188, I, 12.0)
    p.l(0, 145, 0, -188, "4a527a", 7.0)
    p.e(0, -196, 16, 16, "282c47", G, 2.5)
    p.e(0, -196, 26, 7, None, G, 2.2)
    p.glow(0, -196, 48, "9eb6ff", 0.55 * glow)
    p.pop()


def draw_gada(p: Pen, x, y, deg, s, t, glow=0.4):
    p.push(x, y, s, deg)
    p.l(0, 36, 0, -118, I, 12.0)
    p.l(0, 36, 0, -118, G, 7.0)
    p.box(-10, -124, 20, 10, G, I, 1.6)
    p.p("M0 -198 Q26 -178 24 -146 Q18 -124 0 -122 Q-18 -124 -24 -146 Q-26 -178 0 -198 Z", G, I, 2.5)
    for ox in (-10, 0, 10):
        p.p(f"M{ox*0.4} -192 Q{ox*1.35} -162 {ox*0.5} -126", None, D, 1.6)
    p.box(-26, -158, 52, 7, "d99026", I, 1.4)
    p.poly([(-7, -196), (0, -216), (7, -196)], Y, I, 1.4)
    p.jewel(0, -155, 6, R)
    p.glow(0, -162, 52, "ffbe3b", 0.34 * glow)
    p.pop()


def draw_sword(p: Pen, x, y, deg, s, t, glow=0.0):
    p.push(x, y, s, deg)
    p.l(0, 30, 0, -24, I, 11.0)
    p.jewel(0, 30, 8, R)
    p.p("M-9 -24 Q-20 -145 24 -206 Q13 -174 12 -134 L10 -24Z", "ffefbd", I, 2.0)
    p.p("M-8 -24 Q-16 -126 19 -191 Q-2 -129 1 -24Z", "bc753c", None)
    p.p("M-28 -34 Q0 -21 28 -34 L22 -20 L-22 -20Z", G, I, 2.0)
    if glow > 0.05:
        p.glow(12, -165, 58, "ffd452", glow * 0.8)
    p.pop()


def draw_spear(p: Pen, x, y, deg, s):
    p.push(x, y, s, deg)
    p.l(0, 175, 0, -225, I, 10.0)
    p.l(0, 175, 0, -225, "7a5236", 6.0)
    p.poly([(-12, -210), (0, -268), (12, -210)], "e0dad2", I, 1.8)
    p.box(-10, -212, 20, 6, G, I, 1.0)
    p.pop()


def draw_chakra(p: Pen, x, y, r, t, glow=1.0):
    p.push(x, y, 1.0, t * 240.0)
    p.glow(0, 0, r * 2.1, "ffdd66", 0.52 * glow)
    p.sun_disc(0, 0, r, 16, G, Y, D)
    p.e(0, 0, r * 0.34, r * 0.34, "fffaea", I, 2.0)
    p.pop()


def draw_vel(p: Pen, x, y, s, deg, t, glow=1.0):
    p.push(x, y, s, deg)
    p.glow(0, -100, 68, "ffd166", 0.48 * glow)
    p.l(0, 120, 0, -56, I, 9.5)
    p.l(0, 120, 0, -56, G, 5.5)
    p.p("M0 -180 Q32 -118 22 -58 L0 -46 L-22 -58 Q-32 -118 0 -180 Z", Y, I, 2.0)
    p.jewel(0, -98, 7, R)
    p.pop()


def draw_shani_idol(p: Pen, x, y, s, t, oil_flow=0.0, eye_glow=0.5):
    p.push(x, y, s)
    p.e(0, 6, 118, 18, I, a=0.45)
    im = get_prop_img("shani_idol")
    if im is not None:
        iw, ih = im.width(), im.height()
        dh = 340.0
        dw = dh * (iw / ih)
        left, top = -dw * 0.5, -dh * 0.994
        samp = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
        bp = sk.Paint()
        bp.setAntiAlias(True)
        p.c.drawImageRect(im, sk.Rect.MakeXYWH(0, 0, iw, ih), sk.Rect.MakeXYWH(left, top, dw, dh), samp, bp)
        # Exact eye glow overlays measured on shani_idol.png: (0.445, 0.395) & (0.555, 0.395)
        le_x, ey_y = left + 0.445 * dw, top + 0.395 * dh
        re_x = left + 0.555 * dw
        p.glow((le_x + re_x) * 0.5, ey_y, 68 * eye_glow, "ffd166", 0.36 * eye_glow)
        for ex_p in (le_x, re_x):
            p.glow(ex_p, ey_y, 18 * eye_glow, "ffe399", 0.48 * eye_glow)
        if oil_flow > 0.02:
            head_y = top + 0.255 * dh
            h_f = min(200.0, oil_flow * 200.0)
            for sx in (-12, 0, 11):
                p.l(sx, head_y, sx, head_y + h_f, "ffcf40", 3.2, 0.46 * oil_flow)
            p.glow(0, head_y + 10, 48 * oil_flow, "ffbe33", 0.42 * oil_flow)
    else:
        p.box(-92, -62, 184, 66, "524957", I, 2.4)
        p.p("M-58 -60 L-58 -228 Q-54 -296 0 -308 Q54 -296 58 -228 L58 -60 Z", "222433", I, 3.0)
    p.pop()


def draw_scales(p: Pen, x, y, s, t, tilt_deg=0.0, glow=0.8):
    p.push(x, y, s)
    p.glow(0, -25, 130 * glow, "ffd166", 0.36 * glow)
    p.l(0, -85, 0, 16, G, 7.0)
    p.push(0, -20, 1.0, tilt_deg)
    p.l(-142, 0, 142, 0, I, 11.0)
    p.l(-142, 0, 142, 0, G, 6.5)
    for sx in (-136, 136):
        p.l(sx, 0, sx - 28, 72, Y, 2.2)
        p.l(sx, 0, sx + 28, 72, Y, 2.2)
        p.p(f"M{sx-36} 72 Q{sx} 102 {sx+36} 72 Z", G, I, 2.0)
    p.pop()
    p.jewel(0, -20, 12, R)
    p.pop()


def draw_crow(p: Pen, x, y, s, t, wing_speed=5.0, facing=1):
    """Painted giant indigo crow mount returning exact world-space crimson saddle anchor."""
    bob = 4.5 * sin(t * wing_speed * 0.65)
    pitch = 3.0 * sin(t * wing_speed * 0.65 - 0.6)
    wing_breathe = 1.0 + 0.032 * sin(t * wing_speed)
    im = get_prop_img("crow")
    dh = 165.0
    dw = dh * (im.width() / im.height()) if im is not None else 198.0
    p.push(x, y + bob, s * facing, pitch, s * wing_breathe)
    p.glow(0, -14, 145, "8fa2ff", 0.36)
    if im is not None:
        iw, ih = im.width(), im.height()
        samp = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
        bp = sk.Paint()
        bp.setAntiAlias(True)
        p.c.drawImageRect(im, sk.Rect.MakeXYWH(0, 0, iw, ih), sk.Rect.MakeXYWH(-dw * 0.5, -dh * 0.5, dw, dh), samp, bp)
    else:
        p.p("M-68 12 Q-12 -32 62 -16 Q88 -6 72 24 Q10 42 -68 12 Z", "323861", "98abf2", 2.4)
    p.pop()
    # Measured crimson saddle pad on crow.png: (0.44, 0.57) normalized
    return {
        "saddle": (x + facing * (0.44 - 0.5) * dw * s, y + bob + (0.57 - 0.5) * dh * s),
    }


def draw_horse(p: Pen, x, y, s, t, coat="201c2d", mane="0f0c18", gallop=1.0, facing=1, smoke_out=0.0, img_key: str = None):
    """Painted v4 horse/mare returning exact world-space bridle_xy & saddle_xy for rider reins!"""
    alpha = max(0.0, 1.0 - smoke_out)
    bob = -8.5 * abs(sin(t * 7.8)) * gallop if gallop > 0.05 else -1.5 * sin(t * 1.8)
    tilt = 3.2 * sin(t * 7.8 - 0.5) * gallop if gallop > 0.05 else 0.0
    im = get_prop_img(img_key) if img_key else None
    if im is not None:
        iw, ih = im.width(), im.height()
        dh = 212.0
        dw = dh * (iw / ih)
        # black_stallion.png faces RIGHT natively; golden_mare.png faces LEFT natively
        nat_face = -1 if img_key == "golden_mare" else 1
        sx_flip = facing * nat_face
        p.e(x, y + dh * 0.49 * s, dw * 0.36 * s, 14 * s, I, a=0.40 * alpha)
        if alpha > 0.02:
            p.c.saveLayerAlpha(None, int(255 * alpha))
            p.push(x, y + bob * s, s * sx_flip, tilt * sx_flip, s)
            samp = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
            bp = sk.Paint()
            bp.setAntiAlias(True)
            p.c.drawImageRect(im, sk.Rect.MakeXYWH(0, 0, iw, ih), sk.Rect.MakeXYWH(-dw * 0.5, -dh * 0.5, dw, dh), samp, bp)
            p.pop()
            p.c.restore()
        # Anchors measured off v4_anchor_grid.jpg (black_stallion faces right: saddle 0.47,0.36; bridle 0.86,0.39)
        if img_key == "black_stallion":
            sad_lx, sad_ly = (0.47 - 0.5) * dw, (0.36 - 0.5) * dh
            br_lx, br_ly = (0.86 - 0.5) * dw, (0.39 - 0.5) * dh
        else:
            sad_lx, sad_ly = (0.50 - 0.5) * dw, (0.36 - 0.5) * dh
            br_lx, br_ly = (0.14 - 0.5) * dw, (0.32 - 0.5) * dh
        return {
            "bridle": (x + sx_flip * br_lx * s, y + (bob + br_ly) * s),
            "saddle": (x + sx_flip * sad_lx * s, y + (bob + sad_ly) * s),
        }

    # Legacy fallback if called without img_key
    p.push(x, y, s * facing, 0.0, s)
    p.e(0, 92, 92, 11, I, a=0.38 * alpha)
    if alpha > 0.02:
        p.c.saveLayerAlpha(None, int(255 * alpha))
        p.push(0, bob)
        p.p("M-68 -8 Q-76 -28 -50 -30 Q-10 -24 38 -32 Q74 -34 72 -6 Q74 18 42 22 Q0 24 -44 20 Q-70 16 -68 -8 Z", coat, I, 2.5)
        p.pop()
        p.c.restore()
    p.pop()
    return {
        "bridle": (x + facing * 104 * s, y + (-48 + bob) * s),
        "saddle": (x + facing * 0 * s, y + (-24 + bob) * s),
    }


def draw_surya_chariot(p: Pen, x, y, s, t, surya_meta):
    """Painted ornate golden chariot with 6 galloping white horses + Surya standing inside the open canopy."""
    bob = -6.0 * sin(t * 7.2)
    im = get_prop_img("surya_chariot")
    p.push(x, y + bob, s)
    p.glow(-60, -10, 390, "ffbe33", 0.36)
    if im is not None:
        iw, ih = im.width(), im.height()
        dw = 920.0
        dh = dw * (ih / iw)
        left, top = -dw * 0.44, -dh * 0.56
        # Warm solar aura inside canopy arch + Surya standing clearly inside behind the front gold rail!
        canopy_cx = left + 0.205 * dw
        canopy_feet_y = top + 0.75 * dh
        p.glow(canopy_cx, top + 0.46 * dh, 96, "ffdf7a", 0.65)
        p.c.save()
        p.c.clipRect(sk.Rect.MakeXYWH(left + 0.115 * dw, top + 0.28 * dh, 0.22 * dw, 0.29 * dh))
        draw_actor_v3(
            p, "surya", surya_meta, canopy_cx, canopy_feet_y, t,
            scale=0.50, facing=1, action="hold", expr="calm",
            weapon_glow=0.95, no_weapon=True,
        )
        p.c.restore()
        samp = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
        bp = sk.Paint()
        bp.setAntiAlias(True)
        p.c.drawImageRect(im, sk.Rect.MakeXYWH(0, 0, iw, ih), sk.Rect.MakeXYWH(left, top, dw, dh), samp, bp)
        # Subtle rotating golden spoke shimmer overlaid right on the painted sun wheel (0.18, 0.80)
        wx = left + 0.18 * dw
        wy = top + 0.80 * dh
        p.push(wx, wy, 1.0, t * 210.0)
        for k in range(8):
            a = k * pi / 4.0
            p.l(14 * cos(a), 14 * sin(a), 64 * cos(a), 64 * sin(a), "ffe88a", 2.2, 0.32)
        p.glow(0, 0, 58, "ffcf4a", 0.30)
        p.pop()
    else:
        p.box(-108, -74, 198, 12, G, I, 2.0)
        draw_actor_v3(p, "surya", surya_meta, -14, 38, t, scale=0.80, facing=1, action="hold", expr="calm", weapon_glow=1.0, no_weapon=True)
    p.pop()


def draw_oil_press(p: Pen, x, y, s, t, turn_angle=0.0):
    """Painted carved granite-and-brass ghani oil mill with rotating wooden beam from central stump."""
    im = get_prop_img("oil_press")
    dh = 240.0
    dw = dh * (im.width() / im.height()) if im is not None else 230.0
    stump_y = -dh * 0.945  # measured stump top ~0.055 from top edge
    bx = 228 * cos(turn_angle)
    by = -182 + 28 * sin(turn_angle)
    p.push(x, y, s)
    p.e(0, 12, 160, 26, I, a=0.45)
    # Draw rotating beam behind stump if sin(ang) < 0, otherwise after base
    def _draw_beam():
        p.l(0, stump_y + 10, bx, by, I, 22.0)
        p.l(0, stump_y + 10, bx, by, "7d5438", 14.5)
        p.l(0, stump_y + 6, bx, by - 4, "a87550", 3.5, 0.65)
        p.l(bx, by, bx, by + 60, I, 13.0)
        p.l(bx, by, bx, by + 60, "5e3e28", 8.0)
        p.e(0, stump_y + 10, 15, 11, G, I, 1.8)
        p.e(0, stump_y + 10, 6, 4.5, Y, I, 0.9)

    if sin(turn_angle) < 0:
        _draw_beam()
    if im is not None:
        iw, ih = im.width(), im.height()
        samp = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
        bp = sk.Paint()
        bp.setAntiAlias(True)
        p.c.drawImageRect(im, sk.Rect.MakeXYWH(0, 0, iw, ih), sk.Rect.MakeXYWH(-dw * 0.5, -dh * 0.991, dw, dh), samp, bp)
    else:
        p.p("M-118 0 L-96 -110 Q0 -132 96 -110 L118 0 Q0 28 -118 0 Z", "4a4340", I, 3.0)
    if sin(turn_angle) >= 0:
        _draw_beam()
    p.pop()
    return {
        "handle": (x + bx * s, y + (by + 24) * s),
        "top": (x + bx * s, y + by * s),
    }


def draw_saturn(p: Pen, x, y, r, t, glow=0.8):
    p.push(x, y, 1.0, -18.0)
    p.glow(0, 0, r * 2.4, "8a9eff", 0.34 * glow)
    p.e(0, 0, r * 2.05, r * 0.44, None, "d9be7a", r * 0.19, 0.65)
    p.e(0, 0, r * 1.72, r * 0.36, None, "8a9eff", r * 0.08, 0.55)
    p.e(0, 0, r, r, "3c436b", I, 2.4)
    p.e(-r * 0.28, -r * 0.24, r * 0.42, r * 0.28, "9ca8db", None, a=0.38)
    rp = sk.Path()
    rp.addArc(sk.Rect.MakeXYWH(-r * 2.05, -r * 0.44, r * 4.10, r * 0.88), 0, 180)
    p.c.drawPath(rp, paint("f0d896", r * 0.19, 0.86))
    p.pop()


def draw_particles(p: Pen, kind: str, t: float, seed: int = 1, count: int = 36, cx: float = 960, cy: float = 540):
    import random
    rng = random.Random(seed)
    for _ in range(count):
        if kind == "dust":
            px = (rng.uniform(0, 1920) + t * rng.uniform(6, 22)) % 1920
            py = (rng.uniform(0, 1080) - t * rng.uniform(4, 14)) % 1080
            p.e(px, py, rng.uniform(1.5, 4.0), rng.uniform(1.5, 4.0), "ffdf9e", a=rng.uniform(0.18, 0.46))
        elif kind in ("ember", "sparks"):
            ph = (t * rng.uniform(0.28, 0.72) + rng.random()) % 1.0
            px = rng.uniform(180, 1740) + sin(t * 2.5 + rng.random() * 10) * 38
            py = 1080 - ph * 1120
            a = sin(ph * pi) * 0.88
            p.e(px, py, rng.uniform(2.0, 4.8), rng.uniform(2.0, 6.2), "ff9a2e" if kind == "ember" else "fff0a8", a=a)
        elif kind == "gold":
            ph = (t * rng.uniform(0.16, 0.42) + rng.random()) % 1.0
            px = rng.uniform(100, 1820) + cos(t * 1.4 + rng.random() * 9) * 30
            py = 1060 - ph * 1040
            p.e(px, py, rng.uniform(2.0, 4.5), rng.uniform(2.0, 4.5), "ffd166", a=sin(ph * pi) * 0.76)
        elif kind == "stars":
            px, py = rng.uniform(0, 1920), rng.uniform(0, 880)
            tw = 0.4 + 0.6 * (0.5 + 0.5 * sin(t * rng.uniform(1.8, 5.2) + rng.random() * 9))
            p.e(px, py, rng.uniform(1.2, 3.0), rng.uniform(1.2, 3.0), "eef2ff", a=tw * 0.85)
        elif kind == "petals":
            ph = (t * rng.uniform(0.12, 0.25) + rng.random()) % 1.0
            px = (rng.uniform(0, 1920) + ph * 220 + sin(t * 2.0 + rng.random() * 8) * 30) % 1920
            py = ph * 1080
            p.e(px, py, 6.5, 3.5, "ff9ebb", I, 0.5, 0.78)
        elif kind == "mist":
            ph = (t * rng.uniform(0.05, 0.12) + rng.random()) % 1.0
            px = (rng.uniform(-200, 2120) + ph * 340) % 2120 - 100
            py = cy + rng.uniform(-70, 70)
            p.glow(px, py, rng.uniform(120, 220), "e0d8ff", 0.10)


# ---- Sculpted Anatomical Leg Helper (replaces straight block tubes!) ----
def _draw_sculpted_leg_seg(p: Pen, x1: float, y1: float, x2: float, y2: float, r_start: float, r_mid: float, r_end: float, mid_frac: float, skin: str, hi: str, sh: str, anklet_gold: str = None, dim: float = 0.0):
    dx, dy = x2 - x1, y2 - y1
    L = max(4.0, hypot(dx, dy))
    ang = math.degrees(atan2(dy, dx))
    p.push(x1, y1, 1.0, ang)
    seg = sk.Path()
    seg.moveTo(0, -r_start)
    seg.quadTo(L * mid_frac, -r_mid * 1.15, L, -r_end)
    seg.lineTo(L, r_end)
    seg.quadTo(L * mid_frac, r_mid * 0.96, 0, r_start)
    seg.close()
    p.c.drawPath(seg, make_leather_paint(0, -r_mid, 0, r_mid, hi, skin, sh))
    if dim > 0.01:
        p.c.drawPath(seg, paint("1c1020", 0.0, dim))
    p.c.drawPath(seg, paint(I, max(1.8, r_start * 0.10)))
    # Top rim highlight
    p.p(f"M{L*0.1:.1f} {-r_start*0.65:.1f} Q{L*mid_frac:.1f} {-r_mid*0.72:.1f} {L*0.9:.1f} {-r_end*0.62:.1f}", None, hi, 1.6, 0.55)
    if anklet_gold:
        p.box(L - 10, -r_end * 1.15, 8.0, r_end * 2.30, anklet_gold, I, 1.2)
    p.pop()


def _draw_sculpted_foot(p: Pen, x: float, y: float, scale_f: float, ang_deg: float, skin: str, hi: str, sh: str, gold: str = None, dim: float = 0.0):
    p.push(x, y, scale_f, ang_deg)
    ft = sk.Path()
    ft.moveTo(-14, -12)
    ft.quadTo(6, -14, 18, -4)
    ft.quadTo(38, -2, 46, 8)
    ft.quadTo(44, 14, 24, 13)
    ft.lineTo(-14, 12)
    ft.quadTo(-20, 4, -14, -12)
    ft.close()
    p.c.drawPath(ft, make_leather_paint(0, -14, 0, 14, hi, skin, sh))
    if dim > 0.01:
        p.c.drawPath(ft, paint("1c1020", 0.0, dim))
    p.c.drawPath(ft, paint(I, 2.0))
    for tx in (32, 37, 42):
        p.l(tx, 6, tx + 2, 12, sh, 1.1, 0.7)
    if gold:
        p.p("M-12 -10 Q4 -4 14 -6", None, gold, 3.0)
    p.pop()


# ---- Matched Lower-Body Legs for Illustrated Puppets in kneel / sit / meditate / kick / ride ----
def _draw_matched_legs(p: Pen, action: str, kick_amt: float, foot_y: float, skin: str, hi: str, sh: str, cloth: str, gold: str, is_fem: bool, waist_y: float, body_h: float):
    """Draw character-palette-matched sculpted anatomical legs & draped dhoti/saree below waist_y."""
    cl = cloth.lstrip("#")
    gl = gold.lstrip("#")
    sk_m, sk_h, sk_s = skin.lstrip("#"), hi.lstrip("#"), sh.lstrip("#")
    w_hip = body_h * (0.14 if is_fem else 0.16)
    cl_hi = shade_hex(cl, 1.38)
    cl_sh = shade_hex(cl, 0.48)
    cl_mid = shade_hex(cl, 0.92)

    if action in ("sit", "meditate"):
        sf = body_h / 465.0
        # Draped lotus-pose thighs with sculpted left/right knee contours & gold brocade hem
        lp = sk.Path()
        lp.moveTo(-w_hip * 0.62, waist_y + 10 * sf)
        lp.cubicTo(-w_hip * 1.18, waist_y + 34 * sf, -w_hip * 1.34, foot_y - 26 * sf, -w_hip * 1.06, foot_y - 4 * sf)
        lp.quadTo(-w_hip * 0.42, foot_y + 8 * sf, 0, foot_y + 4 * sf)
        lp.quadTo(w_hip * 0.42, foot_y + 8 * sf, w_hip * 1.06, foot_y - 4 * sf)
        lp.cubicTo(w_hip * 1.34, foot_y - 26 * sf, w_hip * 1.18, waist_y + 34 * sf, w_hip * 0.62, waist_y + 10 * sf)
        lp.close()
        p.c.drawPath(lp, make_leather_paint(-w_hip * 1.1, waist_y, w_hip * 1.1, foot_y, cl_hi, cl_mid, cl_sh))
        p.c.drawPath(lp, paint(I, 2.4))
        # Inner thigh & knee fold creases
        p.p(f"M{-w_hip*0.86:.1f} {foot_y-28*sf:.1f} Q{-w_hip*0.24:.1f} {foot_y-48*sf:.1f} {w_hip*0.18:.1f} {foot_y-16*sf:.1f}", None, cl_sh, 2.4, 0.65)
        p.p(f"M{w_hip*0.82:.1f} {foot_y-26*sf:.1f} Q{w_hip*0.20:.1f} {foot_y-42*sf:.1f} {-w_hip*0.16:.1f} {foot_y-14*sf:.1f}", None, cl_hi, 1.8, 0.45)
        # Central pleats fan
        for kf in (-0.28, 0.0, 0.28):
            p.p(f"M{kf*w_hip*0.5:.1f} {waist_y+14*sf:.1f} Q{kf*w_hip*1.1:.1f} {(waist_y+foot_y)*0.54:.1f} {kf*w_hip*1.6:.1f} {foot_y-12*sf:.1f}", None, cl_sh, 1.7, 0.50)
        # Double gold temple border along bottom hem & knees
        p.p(f"M{-w_hip*1.02:.1f} {foot_y-14*sf:.1f} Q0 {foot_y-2*sf:.1f} {w_hip*1.02:.1f} {foot_y-14*sf:.1f}", None, gl, 4.4, 0.92)
        p.p(f"M{-w_hip*0.98:.1f} {foot_y-20*sf:.1f} Q0 {foot_y-8*sf:.1f} {w_hip*0.98:.1f} {foot_y-20*sf:.1f}", None, shade_hex(gl, 1.15), 1.6, 0.72)
        _draw_sculpted_foot(p, -body_h * 0.072, foot_y - 8 * sf, sf * 0.60, -4, sk_m, sk_h, sk_s, gl)
        _draw_sculpted_foot(p, body_h * 0.072, foot_y - 8 * sf, sf * 0.60, 4, sk_m, sk_h, sk_s, gl)
        return

    if action == "kneel":
        sf = body_h / 465.0
        # Back tucked calf + foot (shaded behind for true depth!)
        _draw_sculpted_leg_seg(p, -w_hip * 0.16, waist_y + 18 * sf, -body_h * 0.088, foot_y - 16 * sf, 18 * sf, 20 * sf, 11 * sf, 0.44, sk_m, sk_h, sk_s, gl, dim=0.22)
        _draw_sculpted_foot(p, -body_h * 0.132, foot_y - 10 * sf, sf * 0.76, 12, sk_m, sk_h, sk_s, gl, dim=0.22)
        # Rear knee resting thigh fold (deep shaded back curve)
        bk = sk.Path()
        bk.moveTo(-w_hip * 0.56, waist_y + 10 * sf)
        bk.cubicTo(-w_hip * 0.88, waist_y + 42 * sf, -body_h * 0.11, foot_y - 24 * sf, -body_h * 0.06, foot_y - 8 * sf)
        bk.lineTo(w_hip * 0.16, foot_y - 12 * sf)
        bk.lineTo(w_hip * 0.12, waist_y + 10 * sf)
        bk.close()
        p.c.drawPath(bk, make_leather_paint(-w_hip, waist_y, w_hip * 0.2, foot_y, cl_mid, cl_sh, shade_hex(cl, 0.35)))
        p.c.drawPath(bk, paint(I, 2.2))
        # Forward sculpted bent thigh -> knee -> tucked shin draped in pleated brocade dhoti
        dp = sk.Path()
        dp.moveTo(-w_hip * 0.52, waist_y + 8 * sf)
        dp.lineTo(w_hip * 0.58, waist_y + 8 * sf)
        dp.cubicTo(body_h * 0.135, waist_y + 38 * sf, body_h * 0.175, foot_y - 54 * sf, body_h * 0.132, foot_y - 20 * sf)
        dp.quadTo(body_h * 0.055, foot_y - 4 * sf, -body_h * 0.075, foot_y - 12 * sf)
        dp.cubicTo(-w_hip * 0.48, foot_y - 44 * sf, -w_hip * 0.68, waist_y + 52 * sf, -w_hip * 0.52, waist_y + 8 * sf)
        dp.close()
        p.c.drawPath(dp, make_leather_paint(-w_hip * 0.6, waist_y, body_h * 0.16, foot_y, cl_hi, cl_mid, cl_sh))
        p.c.drawPath(dp, paint(I, 2.4))
        # Sculpted thigh highlight arc & curved pleats flowing over bent knee!
        p.p(f"M{-w_hip*0.18:.1f} {waist_y+20*sf:.1f} Q{body_h*0.095:.1f} {waist_y+48*sf:.1f} {body_h*0.112:.1f} {foot_y-28*sf:.1f}", None, cl_hi, 2.2, 0.48)
        p.p(f"M{-w_hip*0.36:.1f} {waist_y+24*sf:.1f} Q{body_h*0.03:.1f} {waist_y+56*sf:.1f} {body_h*0.04:.1f} {foot_y-20*sf:.1f}", None, cl_sh, 2.2, 0.62)
        p.p(f"M{-w_hip*0.10:.1f} {waist_y+28*sf:.1f} Q{body_h*0.075:.1f} {waist_y+62*sf:.1f} {body_h*0.092:.1f} {foot_y-22*sf:.1f}", None, cl_sh, 1.8, 0.55)
        # Ornate gold brocade knee hem border
        p.p(f"M{-body_h*0.070:.1f} {foot_y-22*sf:.1f} Q{body_h*0.04:.1f} {foot_y-10*sf:.1f} {body_h*0.125:.1f} {foot_y-22*sf:.1f}", None, gl, 4.4)
        p.p(f"M{-body_h*0.065:.1f} {foot_y-28*sf:.1f} Q{body_h*0.04:.1f} {foot_y-16*sf:.1f} {body_h*0.122:.1f} {foot_y-28*sf:.1f}", None, shade_hex(gl, 1.18), 1.5, 0.72)
        _draw_sculpted_foot(p, body_h * 0.055, foot_y - 9 * sf, sf * 0.76, -2, sk_m, sk_h, sk_s, gl)
        return

    if action == "ride":
        sf = body_h / 465.0
        dp = sk.Path()
        dp.moveTo(-24 * sf, waist_y + 12 * sf)
        dp.lineTo(30 * sf, waist_y + 12 * sf)
        dp.quadTo(66 * sf, waist_y + 62 * sf, 52 * sf, waist_y + 104 * sf)
        dp.lineTo(14 * sf, waist_y + 92 * sf)
        dp.close()
        p.c.drawPath(dp, make_leather_paint(-20 * sf, waist_y, 60 * sf, waist_y + 90 * sf, cl, cl, cl_sh))
        p.c.drawPath(dp, paint(I, 2.3))
        p.l(16 * sf, waist_y + 84 * sf, 52 * sf, waist_y + 94 * sf, gl, 4.0)
        _draw_sculpted_leg_seg(p, 38 * sf, waist_y + 92 * sf, 22 * sf, waist_y + 168 * sf, 16 * sf, 18 * sf, 10 * sf, 0.36, sk_m, sk_h, sk_s, gl)
        _draw_sculpted_foot(p, 24 * sf, waist_y + 168 * sf, sf * 0.72, 12, sk_m, sk_h, sk_s, gl)
        return

    if action == "kick":
        sf = body_h / 465.0
        _draw_sculpted_leg_seg(p, -w_hip * 0.22, waist_y + 20 * sf, -w_hip * 0.16, waist_y + 102 * sf, 24 * sf, 26 * sf, 19 * sf, 0.45, "3a3236", cl, cl_sh, gl, dim=0.10)
        _draw_sculpted_leg_seg(p, -w_hip * 0.16, waist_y + 98 * sf, -body_h * 0.05, foot_y - 14 * sf, 19 * sf, 21 * sf, 11 * sf, 0.36, sk_m, sk_h, sk_s, gl, dim=0.12)
        _draw_sculpted_foot(p, -body_h * 0.045, foot_y - 11 * sf, sf * 0.88, 0, sk_m, sk_h, sk_s, gl, dim=0.12)
        k_ang = lerp(-0.18, 0.96, kick_amt)
        hip_x, hip_y = w_hip * 0.14, waist_y + 22 * sf
        kx = hip_x + body_h * 0.185 * sin(k_ang + 0.18)
        ky = hip_y + body_h * 0.185 * cos(k_ang + 0.18)
        fx = kx + body_h * 0.185 * sin(k_ang + 0.02)
        fy = ky + body_h * 0.185 * cos(k_ang + 0.02)
        _draw_sculpted_leg_seg(p, hip_x, hip_y, kx, ky, 24 * sf, 26 * sf, 18 * sf, 0.45, cl, cl_hi, cl_sh, gl)
        _draw_sculpted_leg_seg(p, kx, ky, fx, fy, 15 * sf, 17 * sf, 10 * sf, 0.34, sk_m, sk_h, sk_s, gl)
        draw_brass_pin(p, kx, ky, 6.0 * sf)
        _draw_sculpted_foot(p, fx, fy, sf * 0.88, math.degrees(atan2(fy - ky, fx - kx)) - 72, sk_m, sk_h, sk_s, gl)
        return


# ---- 4 Bespoke Organic Painterly Minor Single-Shot Puppets ----
def _draw_minor_body(p: Pen, cid: str, body_h: float, t: float, lid: float, glow_eye: str, lean: float):
    """Organic curved Tholu Bommalata-style silhouettes for the 4 single-shot minor roles
    (stranger, guard, princess, astronomer) — curved drapery, folds, perforation dots, sculpted faces."""
    s = body_h / 520.0
    if cid == "stranger":
        skin, hi, sh, cloth, gold = "3d3f54", "676b8a", "1e2030", "1d2338", "a59cd4"
        # Draped trailing cloak hem & sandals
        _draw_sculpted_foot(p, -18 * s, -8 * s, s * 0.9, 0, "4a3a30", "6e5749", "241b16", gold)
        _draw_sculpted_foot(p, 28 * s, -8 * s, s * 0.9, 0, "4a3a30", "6e5749", "241b16", gold)
        ck = sk.Path()
        ck.moveTo(-78 * s, -18 * s)
        ck.cubicTo(-108 * s, -140 * s, -104 * s, -290 * s, -48 * s, -390 * s)
        ck.cubicTo(-16 * s, -445 * s, 54 * s, -448 * s, 60 * s, -382 * s)
        ck.quadTo(34 * s, -342 * s, 44 * s, -304 * s)
        ck.cubicTo(74 * s, -220 * s, 82 * s, -110 * s, 64 * s, -18 * s)
        ck.quadTo(0, -4 * s, -78 * s, -18 * s)
        ck.close()
        p.c.drawPath(ck, make_leather_paint(-95 * s, -260 * s, 75 * s, -240 * s, "455078", "202742", "0d101f"))
        p.c.drawPath(ck, paint(I, 2.8))
        # Rich layered cloak folds & silver-violet filigree border
        for fx_o, curv in [(-46, -64), (-16, -24), (16, 22)]:
            p.p(f"M{fx_o*0.6*s:.1f} {-320*s:.1f} Q{curv*s:.1f} {-170*s:.1f} {fx_o*s:.1f} {-24*s:.1f}", None, "0b0d1a", 2.6, 0.55)
            p.p(f"M{(fx_o*0.6+3)*s:.1f} {-318*s:.1f} Q{(curv+4)*s:.1f} {-170*s:.1f} {(fx_o+4)*s:.1f} {-26*s:.1f}", None, "5c6896", 1.2, 0.42)
        p.p(f"M{-72*s:.1f} {-28*s:.1f} Q0 {-14*s:.1f} {60*s:.1f} {-28*s:.1f}", None, gold, 3.6, 0.80)
        p.p(f"M{36*s:.1f} {-326*s:.1f} Q{62*s:.1f} {-180*s:.1f} {52*s:.1f} {-28*s:.1f}", None, gold, 3.0, 0.72)
        for k in range(7):
            p.e((-54 + k * 18) * s, -34 * s, 2.2 * s, 2.2 * s, "dfd6ff", a=0.72)
        # Wrapped travel sash belt
        p.p(f"M{-68*s:.1f} {-244*s:.1f} Q0 {-228*s:.1f} {58*s:.1f} {-244*s:.1f} L{62*s:.1f} {-216*s:.1f} Q0 {-202*s:.1f} {-72*s:.1f} {-218*s:.1f} Z", "3b2830", I, 2.2)
        p.e(12 * s, -226 * s, 9 * s, 9 * s, gold, I, 1.4)
        # Hooded cowl dark void & sharp glowing violet-silver eye
        cowl = sk.Path()
        cowl.moveTo(-14 * s, -398 * s)
        cowl.quadTo(38 * s, -418 * s, 50 * s, -368 * s)
        cowl.quadTo(38 * s, -328 * s, -6 * s, -334 * s)
        cowl.quadTo(-22 * s, -360 * s, -14 * s, -398 * s)
        cowl.close()
        p.c.drawPath(cowl, paint("090814", 0, 1.0))
        p.c.drawPath(cowl, paint(gold, 1.5, 0.55))
        p.glow(26 * s, -368 * s, 22 * s, "c5b3f2", 0.60 + 0.16 * sin(t * 2.5))
        p.p(f"M{14*s:.1f} {-368*s:.1f} Q{26*s:.1f} {-376*s:.1f} {36*s:.1f} {-368*s:.1f} Q{26*s:.1f} {-361*s:.1f} {14*s:.1f} {-368*s:.1f} Z", "efe8ff", None)
        return (-28 * s, -310 * s, 38 * s, -305 * s, 26 * s, -368 * s, dict(skin=skin, skin_hi=hi, skin_sh=sh, cloth=cloth, gold=gold, ornate=False, is_fem=False, is_boy=False))

    if cid == "guard":
        skin, hi, sh, cloth, gold = "a3704d", "cf9c74", "633d24", "28545e", "cfa044"
        # Sculpted muscular legs + curved bronze greaves + full sandals
        for lx, dim_v in [(-24, 0.15), (26, 0.0)]:
            _draw_sculpted_leg_seg(p, lx * s, -172 * s, (lx + 6) * s, -16 * s, 22 * s, 23 * s, 13 * s, 0.42, skin, hi, sh, None, dim=dim_v)
            gr = sk.Path()
            gr.moveTo((lx - 9) * s, -112 * s); gr.quadTo((lx + 24) * s, -112 * s, (lx + 19) * s, -22 * s)
            gr.lineTo((lx - 6) * s, -22 * s); gr.close()
            p.c.drawPath(gr, make_leather_paint((lx - 10) * s, -65 * s, (lx + 22) * s, -65 * s, "d9b27a", "87633c", "422e18"))
            p.c.drawPath(gr, paint(I, 1.9))
            p.l((lx - 7) * s, -98 * s, (lx + 19) * s, -98 * s, gold, 2.8)
            _draw_sculpted_foot(p, (lx + 6) * s, -10 * s, s * 0.88, 0, "523422", "7d543a", "2b1a10", gold, dim=dim_v)
        # Pleated teal-slate military dhoti/tunic with curved waist sash
        tu = sk.Path()
        tu.moveTo(-58 * s, -222 * s); tu.lineTo(54 * s, -222 * s)
        tu.quadTo(76 * s, -165 * s, 72 * s, -112 * s)
        tu.quadTo(0, -96 * s, -68 * s, -112 * s)
        tu.quadTo(-72 * s, -165 * s, -58 * s, -222 * s); tu.close()
        p.c.drawPath(tu, make_leather_paint(-65 * s, -160 * s, 68 * s, -160 * s, "427a85", cloth, "142c33"))
        p.c.drawPath(tu, paint(I, 2.5))
        for k in (-36, -12, 12, 36):
            p.p(f"M{k*0.8*s:.1f} {-214*s:.1f} Q{k*1.1*s:.1f} {-160*s:.1f} {k*1.2*s:.1f} {-114*s:.1f}", None, "11252b", 1.8, 0.55)
        p.p(f"M{-66*s:.1f} {-124*s:.1f} Q0 {-110*s:.1f} {69*s:.1f} {-124*s:.1f}", None, gold, 4.2)
        # Curved bronze lamellar scale cuirass torso + crimson neck sash
        ar = sk.Path()
        ar.moveTo(-54 * s, -342 * s); ar.quadTo(0, -356 * s, 50 * s, -340 * s)
        ar.quadTo(62 * s, -280 * s, 52 * s, -218 * s)
        ar.quadTo(0, -206 * s, -56 * s, -218 * s)
        ar.quadTo(-66 * s, -280 * s, -54 * s, -342 * s); ar.close()
        p.c.drawPath(ar, make_leather_paint(-58 * s, -280 * s, 58 * s, -280 * s, "c99d62", "825c34", "402914"))
        p.c.drawPath(ar, paint(I, 2.5))
        for row in range(4):
            ry = (-320 + row * 24) * s
            p.p(f"M{-50*s:.1f} {ry:.1f} Q0 {ry+9*s:.1f} {48*s:.1f} {ry:.1f}", None, I, 1.5)
            for col_i in range(5):
                p.e((-38 + col_i * 19) * s, ry + 11 * s, 2.4 * s, 2.4 * s, gold, I, 0.6)
        p.p(f"M{-58*s:.1f} {-228*s:.1f} Q0 {-214*s:.1f} {56*s:.1f} {-228*s:.1f}", None, "472c1d", 16 * s)
        p.e(4 * s, -222 * s, 11 * s, 10 * s, gold, I, 1.5)
        # Expressive curved bearded soldier side-profile head
        p.p(f"M{-24*s:.1f} {-396*s:.1f} Q{8*s:.1f} {-426*s:.1f} {34*s:.1f} {-398*s:.1f} L{46*s:.1f} {-374*s:.1f} Q{40*s:.1f} {-368*s:.1f} {35*s:.1f} {-368*s:.1f} Q{38*s:.1f} {-350*s:.1f} {22*s:.1f} {-342*s:.1f} Q{-4*s:.1f} {-336*s:.1f} {-22*s:.1f} {-358*s:.1f} Z", skin, I, 2.2)
        p.p(f"M{-18*s:.1f} {-366*s:.1f} Q{16*s:.1f} {-368*s:.1f} {38*s:.1f} {-356*s:.1f} Q{30*s:.1f} {-336*s:.1f} {2*s:.1f} {-338*s:.1f} Q{-20*s:.1f} {-346*s:.1f} {-18*s:.1f} {-366*s:.1f} Z", "1f1614", I, 1.4)
        p.e(-14 * s, -378 * s, 7 * s, 10 * s, skin, I, 1.5)
        p.p(f"M{8*s:.1f} {-384*s:.1f} Q{20*s:.1f} {-392*s:.1f} {30*s:.1f} {-383*s:.1f} Q{20*s:.1f} {-377*s:.1f} {8*s:.1f} {-384*s:.1f} Z", "fff6e2", I, 1.3)
        p.e(21 * s, -384 * s, 3.0 * s, 3.0 * s, I)
        p.p(f"M{6*s:.1f} {-394*s:.1f} Q{20*s:.1f} {-398*s:.1f} {34*s:.1f} {-388*s:.1f}", None, "1c1210", 3.0)
        # Sweeping crimson horsehair plume & domed bronze conical helmet
        p.p(f"M{-4*s:.1f} {-452*s:.1f} C{-48*s:.1f} {-472*s:.1f} {-76*s:.1f} {-438*s:.1f} {-72*s:.1f} {-388*s:.1f} Q{-52*s:.1f} {-416*s:.1f} {-20*s:.1f} {-414*s:.1f} Z", "b82b2b", I, 2.0)
        hm = sk.Path()
        hm.moveTo(-38 * s, -396 * s); hm.cubicTo(-34 * s, -456 * s, 34 * s, -460 * s, 38 * s, -396 * s)
        hm.quadTo(0, -404 * s, -38 * s, -396 * s); hm.close()
        p.c.drawPath(hm, make_leather_paint(-38 * s, -432 * s, 38 * s, -432 * s, "e8c488", "8f6a3b", "402b14"))
        p.c.drawPath(hm, paint(I, 2.5))
        p.p(f"M{-40*s:.1f} {-396*s:.1f} Q0 {-404*s:.1f} {40*s:.1f} {-396*s:.1f}", None, gold, 8.5 * s)
        p.poly([(-4 * s, -452 * s), (2 * s, -486 * s), (8 * s, -452 * s)], gold, I, 1.5)
        return (-28 * s, -326 * s, 42 * s, -322 * s, 21 * s, -384 * s, dict(skin=skin, skin_hi=hi, skin_sh=sh, cloth=cloth, gold=gold, ornate=False, is_fem=False, is_boy=False))

    if cid == "princess":
        skin, hi, sh, cloth, gold = "ebc096", "fbe0c2", "b07b58", "147a7c", "e2b44c"
        _draw_sculpted_foot(p, -10 * s, -9 * s, s * 0.72, 0, skin, hi, sh, gold)
        _draw_sculpted_foot(p, 28 * s, -9 * s, s * 0.72, 0, skin, hi, sh, gold)
        # Flowing pleated emerald-teal lehenga skirt with soft bell curve & crimson temple lotus border!
        sk_p = sk.Path()
        sk_p.moveTo(-36 * s, -264 * s); sk_p.lineTo(30 * s, -264 * s)
        sk_p.cubicTo(52 * s, -168 * s, 72 * s, -88 * s, 92 * s, -20 * s)
        sk_p.quadTo(0, -4 * s, -88 * s, -20 * s)
        sk_p.cubicTo(-68 * s, -88 * s, -52 * s, -168 * s, -36 * s, -264 * s); sk_p.close()
        p.c.drawPath(sk_p, make_leather_paint(-82 * s, -140 * s, 84 * s, -140 * s, "2bb5b8", cloth, "083d3f"))
        p.c.drawPath(sk_p, paint(I, 2.5))
        for k in range(-4, 5):
            p.p(f"M{k*6.5*s:.1f} {-252*s:.1f} Q{k*14*s:.1f} {-130*s:.1f} {k*19*s:.1f} {-22*s:.1f}", None, gold if k % 2 == 0 else "073234", 1.7, 0.70)
        p.p(f"M{-84*s:.1f} {-56*s:.1f} Q0 {-42*s:.1f} {86*s:.1f} {-56*s:.1f} L{90*s:.1f} {-20*s:.1f} Q0 {-6*s:.1f} {-86*s:.1f} {-20*s:.1f} Z", "a82458", I, 2.0)
        p.p(f"M{-82*s:.1f} {-40*s:.1f} Q0 {-28*s:.1f} {84*s:.1f} {-40*s:.1f}", None, gold, 4.0)
        for lx in (-54, -26, 2, 30, 58):
            p.e(lx * s, -36 * s, 4.5 * s, 6.0 * s, "f7d67e", I, 0.8)
        # Magenta silk choli & translucent trailing voni veil!
        p.p(f"M{-30*s:.1f} {-344*s:.1f} C{-74*s:.1f} {-276*s:.1f} {-102*s:.1f} {-190*s:.1f} {-108*s:.1f} {-112*s:.1f} L{-56*s:.1f} {-106*s:.1f} Q{-44*s:.1f} {-200*s:.1f} {26*s:.1f} {-262*s:.1f} Z", "d63876", I, 2.0, 0.90)
        p.p(f"M{-104*s:.1f} {-118*s:.1f} L{-58*s:.1f} {-112*s:.1f}", None, gold, 4.0)
        bl = sk.Path()
        bl.moveTo(-30 * s, -342 * s); bl.quadTo(0, -348 * s, 28 * s, -338 * s)
        bl.quadTo(38 * s, -300 * s, 28 * s, -262 * s); bl.lineTo(-34 * s, -262 * s); bl.close()
        p.c.drawPath(bl, make_leather_paint(-32 * s, -300 * s, 34 * s, -300 * s, "e35a92", "a82458", "5c0c2e"))
        p.c.drawPath(bl, paint(I, 2.3))
        p.p(f"M{-36*s:.1f} {-264*s:.1f} Q0 {-254*s:.1f} {32*s:.1f} {-264*s:.1f}", None, gold, 9.0 * s)
        p.e(0, -258 * s, 8 * s, 8 * s, "24b0a8", I, 1.0)
        # Neck & royal gold haram necklace
        p.p(f"M{-12*s:.1f} {-360*s:.1f} L{14*s:.1f} {-360*s:.1f} L{16*s:.1f} {-340*s:.1f} L{-16*s:.1f} {-340*s:.1f} Z", skin, I, 1.6)
        p.p(f"M{-20*s:.1f} {-338*s:.1f} Q{2*s:.1f} {-302*s:.1f} {22*s:.1f} {-336*s:.1f}", None, gold, 3.8)
        # Long thick royal braid with gold billa ornaments & jasmine flowers
        p.p(f"M{-24*s:.1f} {-402*s:.1f} Q{-60*s:.1f} {-340*s:.1f} {-46*s:.1f} {-214*s:.1f} Q{-34*s:.1f} {-200*s:.1f} {-26*s:.1f} {-214*s:.1f} Q{-30*s:.1f} {-326*s:.1f} {-6*s:.1f} {-388*s:.1f} Z", "1a1420", I, 2.0)
        for by in (-360, -326, -292, -258, -228):
            p.e((-42 if by > -330 else -34) * s, by * s, 6.2 * s, 6.2 * s, gold, I, 1.0)
        for jy in (-404, -392, -380):
            p.e(-28 * s, jy * s, 5.5 * s, 5.5 * s, "fff9eb", I, 0.7)
        # Graceful curved feminine profile with nose, lips, kohl eye, jhumka & delicate emerald tiara!
        fc = sk.Path()
        fc.moveTo(-22 * s, -408 * s); fc.quadTo(4 * s, -442 * s, 30 * s, -412 * s)
        fc.quadTo(36 * s, -396 * s, 42 * s, -386 * s); fc.quadTo(35 * s, -380 * s, 30 * s, -378 * s)
        fc.quadTo(34 * s, -366 * s, 22 * s, -356 * s); fc.quadTo(2 * s, -350 * s, -16 * s, -368 * s); fc.close()
        p.c.drawPath(fc, make_leather_paint(-20 * s, -395 * s, 42 * s, -395 * s, hi, skin, sh))
        p.c.drawPath(fc, paint(I, 2.0))
        p.p(f"M{-26*s:.1f} {-408*s:.1f} Q{2*s:.1f} {-450*s:.1f} {30*s:.1f} {-416*s:.1f} Q{8*s:.1f} {-424*s:.1f} {-20*s:.1f} {-394*s:.1f} Z", "1a1420", I, 1.8)
        p.p(f"M{8*s:.1f} {-396*s:.1f} Q{18*s:.1f} {-406*s:.1f} {30*s:.1f} {-396*s:.1f} Q{18*s:.1f} {-388*s:.1f} {8*s:.1f} {-396*s:.1f} Z", "fffaf0", I, 1.4)
        p.e(20 * s, -396 * s, 3.3 * s, 3.3 * s, I)
        p.p(f"M{6*s:.1f} {-406*s:.1f} Q{18*s:.1f} {-414*s:.1f} {30*s:.1f} {-404*s:.1f}", None, I, 2.0)
        p.e(28 * s, -412 * s, 4.0 * s, 4.0 * s, "24b0a8", gold, 1.0)
        p.e(-10 * s, -380 * s, 6.0 * s, 8.0 * s, gold, I, 1.1)
        p.p(f"M{20*s:.1f} {-370*s:.1f} Q{26*s:.1f} {-364*s:.1f} {32*s:.1f} {-371*s:.1f}", None, "a82442", 2.0)
        p.p(f"M{-20*s:.1f} {-432*s:.1f} Q{-4*s:.1f} {-472*s:.1f} {10*s:.1f} {-442*s:.1f} Q{20*s:.1f} {-464*s:.1f} {26*s:.1f} {-424*s:.1f} Z", gold, I, 1.8)
        p.e(8 * s, -444 * s, 4.0 * s, 4.0 * s, "24b0a8", I, 0.8)
        return (-18 * s, -330 * s, 26 * s, -326 * s, 20 * s, -396 * s, dict(skin=skin, skin_hi=hi, skin_sh=sh, cloth=cloth, gold=gold, ornate=True, is_fem=True, is_boy=False))

    # 'astronomer': wise organic silver-bearded sage in draped ivory turban & saffron-bordered dhoti!
    skin, hi, sh, cloth, gold = "b07e57", "d6a87e", "6e472c", "efe6d5", "c9954c"
    _draw_sculpted_foot(p, -14 * s, -9 * s, s * 0.82, 0, "5e4028", "8c6544", "2f1e12", gold)
    _draw_sculpted_foot(p, 28 * s, -9 * s, s * 0.82, 0, "5e4028", "8c6544", "2f1e12", gold)
    dh = sk.Path()
    dh.moveTo(-44 * s, -220 * s); dh.lineTo(42 * s, -220 * s)
    dh.quadTo(62 * s, -120 * s, 58 * s, -18 * s)
    dh.quadTo(0, -4 * s, -58 * s, -18 * s)
    dh.quadTo(-62 * s, -120 * s, -44 * s, -220 * s); dh.close()
    p.c.drawPath(dh, make_leather_paint(-58 * s, -120 * s, 58 * s, -120 * s, "fffaf0", cloth, "bdae93"))
    p.c.drawPath(dh, paint(I, 2.4))
    for k in (-28, 0, 26):
        p.p(f"M{k*0.7*s:.1f} {-212*s:.1f} Q{k*1.1*s:.1f} {-110*s:.1f} {k*1.1*s:.1f} {-22*s:.1f}", None, "a8987d", 1.8, 0.58)
    p.p(f"M{-56*s:.1f} {-30*s:.1f} Q0 {-18*s:.1f} {56*s:.1f} {-30*s:.1f}", None, "d9822b", 5.0)
    # Torso & softly draped ivory angavastram
    tr = sk.Path()
    tr.moveTo(-44 * s, -346 * s); tr.quadTo(0, -356 * s, 42 * s, -344 * s)
    tr.quadTo(50 * s, -280 * s, 42 * s, -218 * s); tr.lineTo(-44 * s, -218 * s); tr.close()
    p.c.drawPath(tr, make_leather_paint(-44 * s, -280 * s, 44 * s, -280 * s, hi, skin, sh))
    p.c.drawPath(tr, paint(I, 2.4))
    p.p(f"M{-44*s:.1f} {-346*s:.1f} Q{-16*s:.1f} {-354*s:.1f} {-4*s:.1f} {-346*s:.1f} Q{18*s:.1f} {-280*s:.1f} {44*s:.1f} {-222*s:.1f} L{2*s:.1f} {-218*s:.1f} Q{-24*s:.1f} {-280*s:.1f} {-44*s:.1f} {-346*s:.1f} Z", "f4ede0", I, 2.2)
    p.p(f"M{-26*s:.1f} {-346*s:.1f} Q0 {-280*s:.1f} {26*s:.1f} {-220*s:.1f}", None, "d9822b", 3.6)
    for k in range(7):
        p.e((-18 + k * 6) * s, (-328 + k * 8) * s, 4.0 * s, 4.0 * s, "6b3d24", I, 0.8)
    # Wise curved elder head + flowing silver beard + softly folded ivory turban
    fc = sk.Path()
    fc.moveTo(-22 * s, -404 * s); fc.quadTo(8 * s, -432 * s, 32 * s, -402 * s)
    fc.lineTo(44 * s, -380 * s); fc.lineTo(32 * s, -372 * s)
    fc.quadTo(28 * s, -346 * s, 2 * s, -340 * s); fc.quadTo(-20 * s, -352 * s, -22 * s, -404 * s); fc.close()
    p.c.drawPath(fc, make_leather_paint(-22 * s, -386 * s, 42 * s, -386 * s, hi, skin, sh))
    p.c.drawPath(fc, paint(I, 2.2))
    p.p(f"M{2*s:.1f} {-366*s:.1f} Q{26*s:.1f} {-368*s:.1f} {36*s:.1f} {-342*s:.1f} C{30*s:.1f} {-302*s:.1f} {4*s:.1f} {-288*s:.1f} {-8*s:.1f} {-322*s:.1f} Q{-16*s:.1f} {-344*s:.1f} {2*s:.1f} {-366*s:.1f} Z", "f0ece6", I, 1.9)
    for bx in (4, 14, 22):
        p.p(f"M{bx*s:.1f} {-354*s:.1f} Q{(bx+3)*s:.1f} {-328*s:.1f} {(bx-2)*s:.1f} {-306*s:.1f}", None, "bfb6a8", 1.2)
    p.p(f"M{8*s:.1f} {-390*s:.1f} Q{18*s:.1f} {-398*s:.1f} {28*s:.1f} {-389*s:.1f} Q{18*s:.1f} {-383*s:.1f} {8*s:.1f} {-390*s:.1f} Z", "fff8e8", I, 1.2)
    p.e(19 * s, -390 * s, 2.7 * s, 2.7 * s, I)
    p.p(f"M{6*s:.1f} {-399*s:.1f} Q{18*s:.1f} {-404*s:.1f} {30*s:.1f} {-396*s:.1f}", None, "ded8ce", 2.8)
    tb = sk.Path()
    tb.moveTo(-42 * s, -400 * s); tb.cubicTo(-34 * s, -468 * s, 32 * s, -466 * s, 40 * s, -410 * s)
    tb.quadTo(6 * s, -394 * s, -42 * s, -400 * s); tb.close()
    p.c.drawPath(tb, make_leather_paint(-40 * s, -438 * s, 38 * s, -408 * s, "ffffff", "ece4d4", "b8ac94"))
    p.c.drawPath(tb, paint(I, 2.3))
    p.p(f"M{-34*s:.1f} {-416*s:.1f} Q0 {-442*s:.1f} {30*s:.1f} {-414*s:.1f}", None, gold, 2.6)
    p.p(f"M{-26*s:.1f} {-430*s:.1f} Q4 {-452*s:.1f} {30*s:.1f} {-426*s:.1f}", None, "bfb39c", 1.8)
    return (-22 * s, -330 * s, 34 * s, -326 * s, 19 * s, -390 * s, dict(skin=skin, skin_hi=hi, skin_sh=sh, cloth=cloth, gold=gold, ornate=False, is_fem=False, is_boy=False))


def _draw_bandage_cap(p: Pen, x: float, y: float, ang_deg: float, r: float, length: float, dim: float = 0.0):
    """Respectful cream-linen cloth bandage wrap capping an amputated limb stump (zero gore)."""
    p.push(x, y, 1.0, ang_deg)
    bp = sk.Path()
    bp.moveTo(-length * 0.25, -r * 1.08)
    bp.lineTo(length * 0.72, -r * 0.98)
    bp.arcTo(sk.Rect.MakeXYWH(length * 0.72 - r * 0.94, -r * 0.94, r * 1.88, r * 1.88), -90, 180, False)
    bp.lineTo(-length * 0.25, r * 1.08)
    bp.close()
    p.c.drawPath(bp, make_leather_paint(0, -r * 1.1, 0, r * 1.1, "f5ebd6", "d8c49e", "8e7350"))
    if dim > 0.01:
        p.c.drawPath(bp, paint("1c1020", 0.0, dim))
    p.c.drawPath(bp, paint(I, max(1.6, r * 0.14)))
    # Criss-cross linen wrap folds & tie bands
    p.l(length * 0.08, -r * 0.96, length * 0.30, r * 0.98, "9c7c54", max(1.1, r * 0.11), 0.72)
    p.l(length * 0.30, -r * 0.96, length * 0.08, r * 0.98, "7d5f3c", max(1.0, r * 0.09), 0.65)
    p.l(length * 0.44, -r * 0.88, length * 0.64, r * 0.82, "9c7c54", max(1.0, r * 0.10), 0.70)
    p.l(length * 0.0, -r * 1.04, length * 0.0, r * 1.04, "6b3326", max(1.3, r * 0.15), 0.88)
    p.pop()


def _draw_amputee_legs(p: Pen, foot_y: float, cloth: str, gold: str, waist_y: float, body_h: float, on_mat: bool = False, on_cart: bool = False):
    """Shortened draped dhoti ending at knee level with two clean cream-linen wrapped leg stumps (NO lower legs/feet)."""
    sf = body_h / 465.0
    cl = shade_hex(cloth.lstrip("#"), 0.82)
    cl_hi = shade_hex(cl, 1.30)
    cl_sh = shade_hex(cl, 0.46)
    gl = gold.lstrip("#")
    w_hip = body_h * 0.165

    if on_cart:
        # Humble low wooden rolling oil-press cart with two small spoked wheels & crimson cushion
        wheel_r = 22.0 * sf
        deck_y = foot_y - wheel_r * 1.65
        for wx in (-52 * sf, 48 * sf):
            p.e(wx, foot_y - wheel_r, wheel_r, wheel_r, "4a3020", I, 2.2)
            p.e(wx, foot_y - wheel_r, wheel_r * 0.68, wheel_r * 0.68, "2b1b12", G, 1.5)
            for k in range(6):
                a = k * pi / 3.0
                p.l(wx, foot_y - wheel_r, wx + wheel_r * 0.64 * cos(a), foot_y - wheel_r + wheel_r * 0.64 * sin(a), "8c623d", 1.8)
            p.e(wx, foot_y - wheel_r, 4.5 * sf, 4.5 * sf, G, I, 1.0)
        p.box(-76 * sf, deck_y - 12 * sf, 152 * sf, 18 * sf, "634028", I, 2.4)
        p.box(-68 * sf, deck_y - 22 * sf, 136 * sf, 12 * sf, "8c322b", G, 1.8)
        stump_y = deck_y - 28 * sf
    elif on_mat:
        # Woven ochre/maroon humble floor cushion mat
        p.p(f"M{-92*sf:.1f} {foot_y:.1f} L{-82*sf:.1f} {foot_y-16*sf:.1f} L{82*sf:.1f} {foot_y-16*sf:.1f} L{92*sf:.1f} {foot_y:.1f} Z", "6e362e", I, 2.2)
        p.l(-76 * sf, foot_y - 10 * sf, 76 * sf, foot_y - 10 * sf, "d6a442", 2.2, 0.85)
        stump_y = foot_y - 22 * sf
    else:
        stump_y = foot_y - 14 * sf

    # Back wrapped leg stump (dimmed slightly for clear depth)
    _draw_bandage_cap(p, w_hip * 0.12, stump_y - 12 * sf, 16.0, 17.5 * sf, 38.0 * sf, dim=0.22)
    # Short draped upper-thigh dhoti ending firmly at mid-thigh/knee!
    dp = sk.Path()
    dp.moveTo(-w_hip * 0.68, waist_y + 6 * sf)
    dp.lineTo(w_hip * 0.70, waist_y + 6 * sf)
    dp.quadTo(w_hip * 1.02, (waist_y + stump_y) * 0.55, w_hip * 0.72, stump_y - 4 * sf)
    dp.quadTo(0, stump_y + 10 * sf, -w_hip * 0.76, stump_y - 6 * sf)
    dp.quadTo(-w_hip * 0.96, (waist_y + stump_y) * 0.55, -w_hip * 0.68, waist_y + 6 * sf)
    dp.close()
    p.c.drawPath(dp, make_leather_paint(-w_hip, waist_y, w_hip, stump_y, cl_hi, cl, cl_sh))
    p.c.drawPath(dp, paint(I, 2.4))
    p.p(f"M{-w_hip*0.42:.1f} {waist_y+14*sf:.1f} Q{0:.1f} {(waist_y+stump_y)*0.56:.1f} {w_hip*0.18:.1f} {stump_y-2*sf:.1f}", None, cl_sh, 2.0, 0.60)
    p.p(f"M{-w_hip*0.72:.1f} {stump_y-10*sf:.1f} Q0 {stump_y+2*sf:.1f} {w_hip*0.66:.1f} {stump_y-10*sf:.1f}", None, gl, 3.6, 0.85)
    # Prominent front wrapped knee/leg stump (unmistakably visible even at small phone size!)
    _draw_bandage_cap(p, w_hip * 0.28, stump_y + 2 * sf, 6.0, 20.0 * sf, 42.0 * sf, dim=0.0)


def draw_actor_v3(
    p: Pen,
    cid: str,
    meta: dict,
    x: float,
    y: float,
    t: float,
    scale: float = 1.0,
    facing: int = 1,
    action: str = "idle",
    u: float = 0.5,
    global_t: float = None,
    expr: str = "calm",
    lid: float = None,
    glow_eye: str = None,
    third_eye: bool = False,
    humbled: bool = False,
    amputee: bool = False,
    amputee_cart: bool = False,
    amputee_mat: bool = False,
    no_weapon: bool = False,
    weapon_glow: float = 0.0,
    shadow_rim: str = None,
    walk_phase: float = 0.0,
    world_near_target: tuple = None,
    world_far_target: tuple = None,
    hand_pose_override: str = None,
    far_pose_override: str = None,
    attached_prop: str = None,
    attached_prop_deg: float = None,
    oil_pour: float = 0.0,
    no_tail: bool = False,
    body_tilt_deg: float = 0.0,
    variant: str = None,
):
    """Render any of the 17 Shani Saga characters with V3 articulated hands, keyframed poses,
    and exact prop parenting. Returns telemetry dict for automated motion QC."""
    from performance_v3 import eval_pose

    rig_all = load_rig_meta()
    pose = eval_pose(action, u, t, walk_phase=walk_phase, global_t=global_t)
    # Allow explicit variant (e.g. 'scholar' uses astronomer puppet)
    eff_cid = "astronomer" if variant == "scholar" else cid
    rm = rig_all.get(eff_cid)
    has_png = rm is not None and not humbled

    # Visual height standardization (so boy is boy-height, gods towering, princess petite!)
    base_h = 465.0 * scale * (rm["height_mult"] if rm else (0.62 if cid == "shani_boy" else 0.94))
    if humbled:
        base_h = 465.0 * scale * 0.98

    if lid is None:
        lid = 0.0 if action == "meditate" else ease(abs((t + x * 0.013) % 4.4 - 2.2) * 9.0)

    is_seated_or_bent = action in ("sit", "meditate", "kneel", "kick", "ride") or amputee
    is_walk = action in ("walk", "run") and not amputee
    bob_y = pose["breath"] * scale

    # Contact shadow grounded cleanly at (x, y)
    if action != "ride":
        p.e(x, y, (98 if amputee else 82) * scale, 12 * scale, I, a=0.42)

    # Back-side atmospheric divine halos BEFORE puppet pixels
    if cid == "surya" and not humbled:
        p.glow(x, y - base_h * 0.72, 185 * scale, "ffaa22", 0.42 + 0.08 * sin(t * 3.0))
    elif cid == "shiva":
        p.glow(x, y - base_h * 0.70, 175 * scale, "7ec8ff", 0.34)
    elif cid == "shani" and action not in ("pain", "bound"):
        p.glow(x, y - base_h * 0.68, 165 * scale, "6c7cd8", 0.30)
    if shadow_rim or cid == "chhaya":
        p.glow(x, y - base_h * 0.52, 155 * scale, shadow_rim or "b39ddb", 0.25 + 0.07 * sin(t * 3.2))

    # Ground shift for kneeling/meditating/sitting/amputee so hips sit low onto stone/cart/mat!
    torso_drop = 0.0
    if amputee:
        torso_drop = base_h * (0.24 if amputee_cart else 0.30)
    elif action in ("sit", "meditate"):
        torso_drop = base_h * 0.28
    elif action == "kneel":
        torso_drop = base_h * 0.14

    lean_deg = pose["lean"] + body_tilt_deg
    px_base = x + facing * pose["weight"] * scale * 0.6
    py_base = y + bob_y

    # Setup local actor frame: origin = feet ground center (0, 0), +x = facing forward, -y = UP!
    p.push(px_base, py_base, 1.0, 0.0)
    p.c.scale(facing, 1.0)
    p.push(0, 0, 1.0, lean_deg)

    if rm is not None:
        img_key = "hanuman_notail" if (eff_cid == "hanuman" and no_tail) else eff_cid
        im = get_puppet_img(img_key)
        iw, ih = im.width(), im.height()
        draw_h = base_h
        draw_w = base_h * (iw / ih)
        left = -draw_w * 0.50
        top = -draw_h * rm["feet_y"] + torso_drop
        sx_l = left + rm["sx"] * draw_w
        sy_l = top + rm["sy"] * draw_h
        fx_l = left + rm["fx"] * draw_w
        fy_l = top + rm["fy"] * draw_h
        ex_l = left + rm["ex"] * draw_w
        ey_l = top + rm["ey"] * draw_h
        waist_y_l = top + rm["wy"] * draw_h
        l1 = draw_h * rm["l1"]
        l2 = draw_h * rm["l2"]
        arm_r1 = draw_h * rm["arm_w"] * 0.52
        arm_r2 = arm_r1 * 0.72
        hand_s = draw_h * (0.044 if rm["is_fem"] else 0.049)
        s_mid, s_hi, s_sh = rm["skin"], rm["skin_hi"], rm["skin_sh"]
        gold_c = rm["gold"]
        ornate = eff_cid not in ("devotee", "shani_boy", "vishwakarma", "astronomer") and not humbled
    else:
        # 4 bespoke single-shot minor puppets
        l1 = base_h * 0.155
        l2 = base_h * 0.142
        arm_r1 = base_h * 0.025
        arm_r2 = arm_r1 * 0.74
        hand_s = base_h * 0.048
        sx_l = sy_l = fx_l = fy_l = ex_l = ey_l = 0.0
        waist_y_l = -base_h * 0.45
        s_mid, s_hi, s_sh, gold_c, ornate = "bc7c4e", "dda374", "784628", "c99b42", False

    # Convert optional world-space IK targets into local pivoted actor coords!
    def world_to_local(wx, wy):
        dx_w = wx - px_base
        dy_w = wy - py_base
        dx_f = dx_w * facing
        ang_r = -math.radians(lean_deg)
        return (dx_f * cos(ang_r) - dy_w * sin(ang_r), dx_f * sin(ang_r) + dy_w * cos(ang_r))

    def local_to_world(lx, ly):
        ang_r = math.radians(lean_deg)
        rx = lx * cos(ang_r) - ly * sin(ang_r)
        ry = lx * sin(ang_r) + ly * cos(ang_r)
        return (px_base + rx * facing, py_base + ry)

    # ---- Solve FAR ARM target FIRST (drawn behind body!) ----
    # Note: for bespoke minor puppets we call a helper after determining target or get anchors first
    far_pose = far_pose_override or pose["far_pose"]
    near_pose = hand_pose_override or pose["hand_pose"]

    # Approximate far shoulder for minor puppets before drawing body
    if rm is None:
        ms = base_h / 520.0
        if eff_cid == "stranger":
            sx_l, sy_l, fx_l, fy_l = -28 * ms, -310 * ms, 38 * ms, -305 * ms
            s_mid, s_hi, s_sh, gold_c, ornate = "3d3f54", "676b8a", "1e2030", "8f87b8", False
        elif eff_cid == "guard":
            sx_l, sy_l, fx_l, fy_l = -28 * ms, -326 * ms, 42 * ms, -322 * ms
            s_mid, s_hi, s_sh, gold_c, ornate = "a3704d", "cc9870", "633d24", "c99b42", False
        elif eff_cid == "princess":
            sx_l, sy_l, fx_l, fy_l = -18 * ms, -330 * ms, 26 * ms, -326 * ms
            s_mid, s_hi, s_sh, gold_c, ornate = "ebc096", "fbe0c2", "b07b58", "e2b44c", True
        else:
            sx_l, sy_l, fx_l, fy_l = -22 * ms, -330 * ms, 34 * ms, -326 * ms
            s_mid, s_hi, s_sh, gold_c, ornate = "b07e57", "d6a87e", "6e472c", "c9954c", False

    if world_far_target is not None:
        ftx, fty = world_to_local(*world_far_target)
    else:
        ftx = fx_l + pose["fx"] * base_h
        fty = fy_l + pose["fy"] * base_h

    fex, fey, fhx, fhy, f_err = solve_ik(fx_l, fy_l, ftx, fty, l1 * 0.96, l2 * 0.96, bend=1)
    if far_pose != "none":
        if amputee:
            f_ang = math.degrees(atan2(fhy - fey, fhx - fex))
            fu_x, fu_y = cos(math.radians(f_ang)), sin(math.radians(f_ang))
            fst_x, fst_y = fex + fu_x * l2 * 0.24, fey + fu_y * l2 * 0.24
            draw_tapered_limb(p, fx_l, fy_l, fex, fey, arm_r1 * 0.92, arm_r2 * 1.05, s_mid, s_hi, s_sh, gold_c, False, 0.0, False, False, dim=0.18)
            _draw_bandage_cap(p, fst_x, fst_y, f_ang, arm_r2 * 1.08, arm_r2 * 2.2, dim=0.18)
            fhx, fhy, f_err = fst_x, fst_y, 0.0
        else:
            draw_tapered_limb(p, fx_l, fy_l, fex, fey, arm_r1 * 0.92, arm_r2 * 1.05, s_mid, s_hi, s_sh, gold_c, ornate, 0.42, False, False, dim=0.18)
            draw_tapered_limb(p, fex, fey, fhx, fhy, arm_r2 * 1.02, arm_r2 * 0.80, s_mid, s_hi, s_sh, gold_c, ornate, 0.0, True, True, dim=0.18)
            draw_hand_v3(p, fhx, fhy, math.degrees(atan2(fhy - fey, fhx - fex)) + pose["fw"], hand_s * 0.92, far_pose, s_mid, s_hi, s_sh, layer="all", dim=0.18)

    # ---- Draw Puppet Body (Illustrated RGBA PNG OR Bespoke Minor Painterly Puppet) ----
    if rm is not None:
        samp = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
        bp = sk.Paint()
        bp.setAntiAlias(True)

        # Subtle grounded walking step bounce (no detached sliding ovals underneath!)
        if is_walk:
            ws = pose["walk_sin"]
            p.c.translate(0.0, -abs(ws) * 5.0 * scale)
            p.c.rotate(ws * 1.6)

        clip_top = top + draw_h * 0.148 if humbled else top - 60
        if amputee:
            # 1) Draw shortened thigh dhoti + cream-linen wrapped leg stumps (NO lower legs/feet!)
            _draw_amputee_legs(p, 0.0, rm["cloth"], gold_c, waist_y_l - 8, base_h, on_mat=amputee_mat, on_cart=amputee_cart)
            # 2) Clip painted torso strictly at waist belt so painted full legs never show!
            p.c.save()
            clip_bot = waist_y_l + 0.048 * draw_h
            p.c.clipRect(sk.Rect.MakeXYWH(left - 60, clip_top, draw_w + 120, clip_bot - clip_top))
            p.c.drawImageRect(im, sk.Rect.MakeXYWH(0, 0, iw, ih), sk.Rect.MakeXYWH(left, top, draw_w, draw_h), samp, bp)
            p.c.restore()
        elif is_seated_or_bent:
            # 1) Draw matched painted lower garment & articulated legs BELOW waist!
            _draw_matched_legs(p, action, pose["kick_amt"], 0.0 if action != "ride" else waist_y_l + base_h * 0.36, s_mid, s_hi, s_sh, rm["cloth"], gold_c, rm["is_fem"], waist_y_l - 8, base_h)
            # 2) Draw upper illustrated torso + head + FULL ornate waist belt cleanly on top!
            p.c.save()
            belt_keep = 0.072 * draw_h if action == "kick" else 0.048 * draw_h
            clip_bot = waist_y_l + belt_keep
            p.c.clipRect(sk.Rect.MakeXYWH(left - 60, clip_top, draw_w + 120, clip_bot - clip_top))
            p.c.drawImageRect(im, sk.Rect.MakeXYWH(0, 0, iw, ih), sk.Rect.MakeXYWH(left, top, draw_w, draw_h), samp, bp)
            p.c.restore()
        elif humbled:
            p.c.save()
            p.c.clipRect(sk.Rect.MakeXYWH(left - 60, clip_top, draw_w + 120, draw_h))
            p.c.drawImageRect(im, sk.Rect.MakeXYWH(0, 0, iw, ih), sk.Rect.MakeXYWH(left, top, draw_w, draw_h), samp, bp)
            p.c.restore()
        else:
            p.c.drawImageRect(im, sk.Rect.MakeXYWH(0, 0, iw, ih), sk.Rect.MakeXYWH(left, top, draw_w, draw_h), samp, bp)

        if humbled:
            # Natural rounded wavy hair hugging skull & temples (no flat mushroom-cap beret!)
            hp = sk.Path()
            hp.moveTo(left + draw_w * 0.27, top + draw_h * 0.210)
            hp.cubicTo(left + draw_w * 0.24, top + draw_h * 0.140, left + draw_w * 0.36, top + draw_h * 0.088, left + draw_w * 0.52, top + draw_h * 0.086)
            hp.cubicTo(left + draw_w * 0.65, top + draw_h * 0.085, left + draw_w * 0.72, top + draw_h * 0.125, left + draw_w * 0.71, top + draw_h * 0.168)
            hp.quadTo(left + draw_w * 0.62, top + draw_h * 0.145, left + draw_w * 0.52, top + draw_h * 0.156)
            hp.quadTo(left + draw_w * 0.42, top + draw_h * 0.152, left + draw_w * 0.36, top + draw_h * 0.190)
            hp.quadTo(left + draw_w * 0.32, top + draw_h * 0.220, left + draw_w * 0.27, top + draw_h * 0.210)
            hp.close()
            p.c.drawPath(hp, make_leather_paint(left + draw_w * 0.30, top + draw_h * 0.088, left + draw_w * 0.68, top + draw_h * 0.20, "423134", "1f161a", "0d080c"))
            p.c.drawPath(hp, paint(I, 1.8))
            # Soft hair wave highlight curve
            p.p(f"M{left+draw_w*0.33:.1f} {top+draw_h*0.145:.1f} Q{left+draw_w*0.49:.1f} {top+draw_h*0.105:.1f} {left+draw_w*0.64:.1f} {top+draw_h*0.128:.1f}", None, "5a4648", 1.8, 0.55)
            # Curved maroon-saffron angavastram drape
            p.p(f"M{left+draw_w*0.24:.1f} {top+draw_h*0.295:.1f} Q{left+draw_w*0.42:.1f} {top+draw_h*0.258:.1f} {left+draw_w*0.54:.1f} {top+draw_h*0.302:.1f} C{left+draw_w*0.65:.1f} {top+draw_h*0.395:.1f} {left+draw_w*0.72:.1f} {top+draw_h*0.48:.1f} {left+draw_w*0.74:.1f} {top+draw_h*0.555:.1f} Q{left+draw_w*0.58:.1f} {top+draw_h*0.57:.1f} {left+draw_w*0.46:.1f} {top+draw_h*0.545:.1f} Q{left+draw_w*0.34:.1f} {top+draw_h*0.42:.1f} {left+draw_w*0.24:.1f} {top+draw_h*0.295:.1f} Z", "6b2c25", I, 2.0, 0.92)
            p.p(f"M{left+draw_w*0.31:.1f} {top+draw_h*0.295:.1f} Q{left+draw_w*0.49:.1f} {top+draw_h*0.415:.1f} {left+draw_w*0.64:.1f} {top+draw_h*0.55:.1f}", None, "d6983c", 3.0, 0.86)
            p.p(f"M{left+draw_w*0.39:.1f} {top+draw_h*0.31:.1f} Q{left+draw_w*0.54:.1f} {top+draw_h*0.42:.1f} {left+draw_w*0.68:.1f} {top+draw_h*0.54:.1f}", None, "3d1612", 1.8, 0.60)
            if not is_seated_or_bent:
                # Subtle darkening over lower garment so humbled attire reads humble & weathered
                p.box(left + draw_w * 0.16, top + draw_h * 0.56, draw_w * 0.68, draw_h * 0.38, "2c1816", a=0.28)

        # Dynamic blinking eyelid & divine glowing eye overlay right on the curated (ex_l, ey_l)!
        if lid < 0.82:
            blink_a = ease(1.0 - lid / 0.82)
            p.e(ex_l, ey_l, draw_h * 0.0155, draw_h * 0.0095, s_mid, I, 1.3, blink_a)
            p.p(f"M{ex_l-draw_h*0.014:.1f} {ey_l+1:.1f} Q{ex_l:.1f} {ey_l+draw_h*0.007:.1f} {ex_l+draw_h*0.014:.1f} {ey_l:.1f}", None, I, 1.8, blink_a)
        if glow_eye and lid > 0.2:
            p.glow(ex_l, ey_l, draw_h * 0.042, glow_eye, 0.62 * lid)
            p.e(ex_l, ey_l, draw_h * 0.0075, draw_h * 0.006, "fffef0", glow_eye, 0.8, 0.75 * lid)
        if third_eye and "te_x" in rm:
            tex = left + rm["te_x"] * draw_w
            tey = top + rm["te_y"] * draw_h
            p.glow(tex, tey, draw_h * 0.055, "ff6e2b", 0.78)
            p.e(tex, tey, draw_h * 0.006, draw_h * 0.013, "ffdd66", "ff3300", 1.2)
    else:
        sx_l, sy_l, fx_l, fy_l, ex_l, ey_l, m_info = _draw_minor_body(p, eff_cid, base_h, t, lid, glow_eye, lean_deg)
        s_mid, s_hi, s_sh, gold_c, ornate = m_info["skin"], m_info["skin_hi"], m_info["skin_sh"], m_info["gold"], m_info["ornate"]

    # ---- Solve NEAR ARM (drawn IN FRONT of body, attached straight to brass shoulder socket!) ----
    if world_near_target is not None:
        ntx, nty = world_to_local(*world_near_target)
    else:
        ntx = sx_l + pose["nx"] * base_h
        nty = sy_l + pose["ny"] * base_h

    # Natural elbow bend (+1 bends elbow down-back like real human profile!)
    ex_j, ey_j, hx_j, hy_j, n_err = solve_ik(sx_l, sy_l, ntx, nty, l1, l2, bend=1)
    wrist_ang = math.degrees(atan2(hy_j - ey_j, hx_j - ex_j)) + pose["nw"]

    if amputee:
        # Upper arm ending cleanly past elbow wrapped in respectful cream-linen bandage (NO hand/fingers/bangles/weapon!)
        st_ang = math.degrees(atan2(hy_j - ey_j, hx_j - ex_j))
        ux, uy = cos(math.radians(st_ang)), sin(math.radians(st_ang))
        st_x, st_y = ex_j + ux * l2 * 0.25, ey_j + uy * l2 * 0.25
        draw_tapered_limb(p, sx_l, sy_l, ex_j, ey_j, arm_r1, arm_r2 * 1.08, s_mid, s_hi, s_sh, gold_c, False, 0.0, False, True)
        _draw_bandage_cap(p, st_x, st_y, st_ang, arm_r2 * 1.12, arm_r2 * 2.4, dim=0.0)
        hx_j, hy_j, n_err = st_x, st_y, 0.0
        prop_type = None
        near_pose = "none"
    else:
        # Sculpted tapered bicep + forearm + armlet + bangles + brass pins!
        draw_tapered_limb(p, sx_l, sy_l, ex_j, ey_j, arm_r1, arm_r2 * 1.08, s_mid, s_hi, s_sh, gold_c, ornate, 0.44, False, True)
        draw_tapered_limb(p, ex_j, ey_j, hx_j, hy_j, arm_r2 * 1.05, arm_r2 * 0.78, s_mid, s_hi, s_sh, gold_c, ornate, 0.0, True, True)

        # ---- 2-Pass Prop Attachment (back palm -> exact parented prop -> curled front fingers!) ----
        prop_type = attached_prop
        if prop_type is None and not no_weapon and not humbled:
            if cid == "shiva":
                prop_type = "trishula"
            elif cid == "shani" and action not in ("pain", "bound", "meditate", "namaskar", "pray"):
                prop_type = "iron_danda"
            elif cid == "hanuman" and action not in ("pour", "namaskar", "pray", "bless"):
                prop_type = "gada"
            elif cid == "yama" and action not in ("namaskar", "pray", "kick"):
                prop_type = "gada_small"
            elif cid == "vikramaditya" and action not in ("namaskar", "pray", "kneel", "ride", "fear", "push"):
                prop_type = "sword"
            elif cid == "guard":
                prop_type = "spear"
            elif cid == "vishwakarma":
                prop_type = "chisel"
            elif cid == "shani_wife" and action != "curse":
                prop_type = "lamp_hand"
            elif variant == "scholar" or cid == "astronomer":
                prop_type = "scroll"

        h_glow = None
        if action == "bless":
            h_glow = "ffd466"
        elif action == "curse":
            h_glow = "ff5252"
        elif action == "point" and cid == "shani":
            h_glow = "ffd166"

        if prop_type and near_pose == "grip":
            # Pass 1: Back palm behind hilt/shaft
            draw_hand_v3(p, hx_j, hy_j, wrist_ang, hand_s, "grip", s_mid, s_hi, s_sh, layer="back", glow_color=h_glow)
            # Pass 2: Prop rotated & anchored EXACTLY at solved hand center (hx_j, hy_j)!
            ps = base_h / 465.0
            p_deg = attached_prop_deg if attached_prop_deg is not None else (
                -50 + sin(t * 2.8) * 3 if action == "carry_gada" else (wrist_ang + 85)
            )
            if prop_type == "trishula":
                draw_trishula(p, hx_j, hy_j, attached_prop_deg if attached_prop_deg is not None else -6, 0.96 * ps, t, max(0.5, weapon_glow))
            elif prop_type == "iron_danda":
                draw_iron_danda(p, hx_j, hy_j, attached_prop_deg if attached_prop_deg is not None else -5, 0.95 * ps, t, max(0.25, weapon_glow))
            elif prop_type in ("gada", "gada_small"):
                draw_gada(p, hx_j, hy_j, p_deg, (0.94 if prop_type == "gada" else 0.78) * ps, t, max(0.3, weapon_glow))
            elif prop_type == "sword":
                draw_sword(p, hx_j, hy_j, attached_prop_deg if attached_prop_deg is not None else -18, 0.92 * ps, t, weapon_glow)
            elif prop_type == "spear":
                draw_spear(p, hx_j, hy_j, attached_prop_deg if attached_prop_deg is not None else 0, 0.95 * ps)
            elif prop_type == "oil_pot":
                # Oil pot attached straight inside hand grip! Tilt rotates naturally with wrist!
                draw_oil_pot(p, hx_j, hy_j, 0.72 * ps, tilt_deg=attached_prop_deg if attached_prop_deg is not None else (wrist_ang + 35), pour=oil_pour, t=t)
            elif prop_type == "chisel":
                p.push(hx_j, hy_j, ps, wrist_ang)
                p.l(-14, 0, 56, 0, I, 10.0)
                p.l(-14, 0, 56, 0, gold_c, 6.0)
                p.glow(60, 0, 34, "ffd452", 0.75)
                p.pop()
            elif prop_type == "lamp_hand":
                draw_lamp(p, hx_j + 14 * ps, hy_j - 6 * ps, 0.46 * ps, t, 1.0)
            elif prop_type == "lotus":
                p.push(hx_j, hy_j, ps, wrist_ang + 90)
                p.l(0, 18, 0, -56, "4a7c44", 5.0)
                p.e(0, -64, 15, 11, "ff80ab", I, 1.5)
                p.e(0, -66, 7, 6, "ffd86b")
                p.glow(0, -64, 34, "ffd86b", 0.55)
                p.pop()
            elif prop_type == "scroll":
                p.push(hx_j, hy_j, ps, wrist_ang + 40)
                p.box(-10, -32, 20, 64, "ebd8b5", I, 1.8)
                p.e(0, -32, 11, 5, gold_c, I, 1.2)
                p.e(0, 32, 11, 5, gold_c, I, 1.2)
                p.pop()
            # Pass 3: Sculpted curled fingers + thumb wrapping cleanly IN FRONT of the hilt!
            draw_hand_v3(p, hx_j, hy_j, wrist_ang, hand_s, "grip", s_mid, s_hi, s_sh, layer="front", glow_color=h_glow)
        else:
            draw_hand_v3(p, hx_j, hy_j, wrist_ang, hand_s, near_pose, s_mid, s_hi, s_sh, layer="all", glow_color=h_glow)

    p.pop()
    p.pop()

    # Exact world-space telemetry returned for prop parenting & automated check_motion_v3.py!
    nh_w = local_to_world(hx_j, hy_j)
    fh_w = local_to_world(fhx, fhy)
    eye_w = local_to_world(ex_l, ey_l)
    sh_w = local_to_world(sx_l, sy_l)
    el_w = local_to_world(ex_j, ey_j)
    return {
        "cid": cid,
        "near_hand": nh_w,
        "far_hand": fh_w,
        "near_wrist": wrist_ang,
        "eye": eye_w,
        "shoulder": sh_w,
        "elbow": el_w,
        "feet_y": y,
        "base_h": base_h,
        "ik_err": n_err,
        "far_ik_err": f_err,
        "prop": prop_type,
        "hand_pose": near_pose,
    }
