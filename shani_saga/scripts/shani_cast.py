"""Articulated Tholu Bommalata / Epic Mythology Animation Studio V2 Puppet & Prop Library
for Shani Saga (v2 — full video-review polish pass).
Fixes:
- Sculpted anatomical horses (Surya chariot 7-horse team, Sanjna Mare, Vikramaditya Stallion)
- Proper fluted golden lotus-mace (gada) instead of flat lollipop disc
- Bronze warrior helmets & gripped spears for guards (no royal crowns on guards)
- Dignified sculpted draped shawl & proper kneeling legs for humbled Vikramaditya
- Newborn swaddled baby Shani for S10 birth scene
- Articulated raised kick leg for Yama in S12
- Ornate brass kalasha oil pot for S01 & S24
- Royal golden throne for Ujjain court S25
- Graceful curved namaskar & brow-shielding arm poses
- Luminous slate-indigo feathered Crow wings with gold rim highlights for S20
"""
import math
import random
from math import acos, atan2, cos, hypot, pi, sin
import skia as sk
from ink import D, G, I, Pen, R, Y, col, ease, lerp, paint


def bone(p: Pen, x1, y1, x2, y2, r, skin, metal, joints=True):
    length = max(2.0, hypot(y2 - y1, x2 - x1))
    ang = math.degrees(atan2(y2 - y1, x2 - x1))
    p.push(x1, y1, 1.0, ang)
    p.l(0, 0, length, 0, I, 2 * r + 4.0)
    p.l(0, 0, length, 0, skin, 2 * r)
    p.l(0, -r * 0.60, length, -r * 0.60, Y, 1.1, 0.42)
    for frac in (0.28, 0.35, 0.72, 0.84):
        d = length * frac
        p.box(d, -r - 1.5, 4.0, r * 2 + 3.0, metal, I, 1.0)
    if joints:
        p.jewel(0, 0, max(3.5, r * 0.60))
    p.pop()


def solve_ik(sx, sy, tx, ty, l1, l2, bend=1):
    dx, dy = tx - sx, ty - sy
    d = max(4.0, min(l1 + l2 - 0.5, hypot(dx, dy)))
    cos_a = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d)))
    theta = atan2(dy, dx) + bend * acos(cos_a)
    ex, ey = sx + l1 * cos(theta), sy + l1 * sin(theta)
    nx, ny = (sx + dx * (d / max(1e-4, hypot(dx, dy))), sy + dy * (d / max(1e-4, hypot(dx, dy))))
    return ex, ey, nx, ny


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
    p.push(x, y, s, tilt_deg)
    # Ornate brass kalasha pouring vessel
    p.p("M-18 -24 L18 -24 L12 -10 Q32 4 26 24 Q14 38 0 38 Q-14 38 -26 24 Q-32 4 -12 -10 Z", "c98d32", I, 2.2)
    p.l(-18, -24, 18, -24, Y, 3.0)
    p.l(-22, 10, 22, 10, Y, 2.2)
    p.e(0, 10, 4, 4, R, I, 0.8)
    p.glow(0, -28, 30 * pour, "ffcf40", 0.55 * pour)
    p.pop()


def draw_swaddled_baby(p: Pen, x, y, s, t):
    """Dark-as-amavasya newborn baby Shani cradled gently in cloth."""
    p.push(x, y + 3 * sin(t * 2.2), s, -12.0)
    p.glow(0, 0, 72, "7c88d8", 0.28)
    # Soft violet-gold swaddle blanket
    p.p("M-46 -12 Q-12 -32 32 -16 Q56 0 34 22 Q-12 36 -48 16 Q-58 2 -46 -12 Z", "4d356b", I, 2.2)
    p.p("M-32 -8 Q-6 -20 18 -6", None, G, 2.0, 0.8)
    p.p("M-28 8 Q-4 20 22 8", None, G, 2.0, 0.8)
    # Midnight-dark infant face & halo hair curl
    p.e(-22, -4, 18, 17, "2e2f4d", I, 2.0)
    p.e(-32, -16, 10, 8, "141122", I, 1.5)
    p.e(-16, -2, 3.8, 3.4, "e8efff")
    p.e(-15, -2, 1.8, 1.8, I)
    p.e(-16, -12, 1.4, 2.5, "c5d4ff")
    p.p("M-18 6 Q-12 10 -6 6", None, "9fa8da", 1.2)
    p.pop()


def draw_throne(p: Pen, x, y, s):
    """Carved golden ancient Indian royal throne for Ujjain durbar court."""
    p.push(x, y, s)
    # Ornate arched backrest
    p.p("M-92 0 L-92 -230 Q-90 -318 0 -356 Q90 -318 92 -230 L92 0 Z", "7c2130", I, 3.2)
    p.p("M-74 -12 L-74 -222 Q-72 -294 0 -326 Q72 -294 74 -222 L74 -12 Z", "591722", G, 3.5)
    p.sun_disc(0, -242, 42, 18, G, Y, D)
    # Golden pillars & cushion seat
    for sx in (-94, 94):
        p.box(sx - 10, -240, 20, 240, G, I, 2.2)
        p.jewel(sx, -248, 12, R)
    p.box(-112, -98, 224, 34, G, I, 2.5)
    p.box(-102, -112, 204, 18, "b82d38", I, 2.0)
    p.box(-126, -24, 252, 24, "5e3e28", G, 2.5)
    p.pop()


def draw_ribbon(p: Pen, x, y, t, sash, metal, length=180, width=22, lag=0.0, seed=0):
    top = []
    for i in range(0, length + 1, 8):
        wy = y + 0.16 * i + (3.2 + i * 0.085) * sin(i * 0.042 - 3.3 * t + seed) + lag * sin(i * 0.015)
        top.append((x - i, wy))
    low = [(u, v + width + 4.5 * cos(u * 0.03 + t * 2.8)) for u, v in top]
    p.poly(top + low[::-1], sash, I, 1.8)
    for j in range(1, len(top)):
        p.l(top[j - 1][0], top[j - 1][1] + 3.5, top[j][0], top[j][1] + 3.5, metal, 1.6)
        p.l(low[j - 1][0], low[j - 1][1] - 3.0, low[j][0], low[j][1] - 3.0, metal, 1.0)
        if j % 3 == 1:
            p.e(top[j][0], top[j][1] + width * 0.52, 1.5, 1.3, Y, D, 0.5)


def draw_face_crown(p: Pen, cid, t, f, m, hair, lid, gaze, tilt, expr, glow_eye=None, third_eye=False):
    is_fem = cid in ("sanjna", "chhaya", "princess", "shani_wife")
    is_boy = cid == "shani_boy"
    is_elder = cid in ("vishwakarma", "astronomer")
    is_monkey = cid == "hanuman"
    is_shiva = cid == "shiva"
    is_ravana = cid == "ravana"
    is_yama = cid == "yama"
    is_stranger = cid == "stranger"
    is_guard = cid == "guard"
    is_scholar = cid == "scholar"

    p.push(-6, 30, 1.0, tilt)
    p.push(6, -30)

    if is_stranger:
        p.p("M-40 -34 Q-4 -66 28 -26 L38 2 Q28 24 14 38 L-48 48 Q-58 6 -40 -34Z", "243545", I, 2.4)
        p.p("M-12 -18 Q18 -36 28 -10 Q24 18 6 32 L-16 14Z", "12101a", None)
        p.e(14, -4, 4.5, 3.5, "c5b3f2", a=0.75 + 0.25 * sin(t * 2.5))
        p.pop(); p.pop()
        return

    # Hair back & bun
    p.e(-16, -6, 34 if not is_fem else 38, 42 if not is_fem else 46, hair, I, 2.0)
    if not is_shiva and not is_boy and not is_guard:
        p.e(-32, -48, 20, 20, hair, I, 1.8)
        for i in range(3):
            p.e(-32, -48, 6 + 4 * i, 7 + 4 * i, None, D, 0.9)

    if is_shiva:
        p.p("M-32 -16 Q-28 -78 2 -96 Q24 -76 22 -18 Z", hair, I, 2.4)
        for i in range(4):
            p.p(f"M{-24+i*12} -24 Q{-16+i*12} -60 {0+i*8} -82", None, "485469", 2.0, 0.7)
        p.p("M-18 -64 Q-32 -52 -16 -38 Q-24 -52 -12 -60 Z", "f4fbff", I, 1.2)
        p.glow(-19, -51, 24, "cceeff", 0.55)
        p.p("M4 -82 Q-28 -55 -48 -18 Q-58 8 -46 38", None, "8ad8ff", 3.5, 0.85)
        p.glow(-32, -38, 18, "8ad8ff", 0.35)

    if is_monkey:
        p.p("M-28 -24 Q-2 -52 24 -26 L26 -6 Q46 0 42 18 Q39 30 22 30 L8 34 L-12 24 L-24 6Z", f, I, 2.2)
        p.p("M20 -4 Q42 0 40 16 Q32 22 18 16 Z", "f09c62", I, 1.4)
        p.p("M14 14 Q28 10 38 14 Q26 20 14 14", R, I, 1.0)
    else:
        jaw = "M-27 -23 Q-4 -49 23 -24 L25 -9 L38 7 Q39 10 27 10 L28 17 Q25 19 28 24 Q26 36 10 33 L-9 26 L-22 6Z"
        p.p(jaw, f, I, 2.1)
        p.p("M-16 2 Q-6 21 22 30 L8 32 L-14 23Z", "70333a", None, a=0.32)
        p.p("M23 -12 L24 -7 L36 7 L28 6", Y, None, 1.0, 0.55)

    if is_elder:
        p.p("M12 20 Q28 22 32 46 Q20 74 4 68 Q-12 58 -4 26 Z", "e8dfd0", I, 1.8)
        for i in range(4):
            p.l(2 + i * 5, 28, 6 + i * 4, 58 - i * 4, "b8ac98", 1.2)
    elif not is_fem and not is_boy and not is_monkey:
        p.p("M27 13 C16 10 7 22 1 12 Q-1 10 3 9 C-4 8 -2 19 7 18 Q22 14 28 16Z", hair, I, 0.9)

    p.p("M-20 -10 Q-14 -1 -17 16 Q-4 14 -8 1 Q-12 -18 5 -23 L-22 -22Z", hair, hair)
    p.e(-18, 7, 7.5, 11, f, I, 1.5)
    p.p("M-20 11 Q-26 -4 -14 4 L-18 8", None, D, 1.2)

    if is_shiva:
        for i in range(3):
            p.l(4, -22 + i * 3.5, 22, -22 + i * 3.5, "e8f3ff", 1.8, 0.9)
        if third_eye:
            p.e(18, -17, 3.0, 5.8, "ff5522", Y, 1.0)
            p.glow(18, -17, 26, "ff8833", 0.72)
    elif is_fem:
        p.e(20, -16, 2.8, 2.8, R, Y, 0.6)
        p.p("M27 8 Q34 15 26 19", None, G, 1.6)
    elif not is_boy:
        p.e(21, -16, 2.1, 5.2, R if cid != "shani" else "d8e6ff", I, 0.5)
    else:
        p.e(20, -15, 1.8, 4.0, "b8c7ff", I, 0.4)

    brow_y = -11
    if expr == "anger":
        p.l(0, brow_y - 3, 23, brow_y + 5, I, 2.8)
    elif expr in ("grief", "sad"):
        p.l(0, brow_y + 4, 21, brow_y - 4, I, 2.1)
    elif expr == "fear":
        p.l(-1, brow_y - 5, 21, brow_y - 7, I, 2.0)
    else:
        p.p("M-3 -8 Q7 -18 22 -10 Q13 -12 -3 -6", hair, I, 1.0)

    if lid > 0.03:
        elid = sk.Path()
        elid.moveTo(-1, -4)
        elid.quadTo(13, 8 - 17 * lid, 23, 0)
        elid.quadTo(13, 8, -1, -4)
        elid.close()
        ec = glow_eye if glow_eye else "fff0bd"
        p.c.drawPath(elid, paint(ec, 0, 1.0))
        p.c.save()
        p.c.clipPath(elid, True)
        px = 14 + 2.2 * gaze
        if glow_eye:
            p.e(px, -0.5, 4.0, 4.4, "ffffff")
            p.glow(px, -0.5, 14, glow_eye, 0.65)
        else:
            p.e(px, -0.5, 4.2, 4.7, I)
            p.e(px + 1.0, -1.7, 1.2, 1.2, Y)
        p.pop()
        p.c.drawPath(elid, paint(I, 1.75))
    else:
        p.p("M-1 -4 Q13 8 23 0", None, I, 2.3)

    if expr == "anger":
        p.p("M12 22 Q20 18 28 21", None, I, 1.8)
    elif expr in ("grief", "sad"):
        p.p("M11 24 Q19 19 27 23", None, I, 1.6)
    elif expr == "smile":
        p.p("M11 20 Q20 26 28 19", None, R, 1.7)
    else:
        p.p("M10 21 Q19 16 28 18 Q22 23 15 21", R, I, 0.85)

    # Bespoke Headwear (no crowns on guards, humble exiles, devotees, or scholars!)
    if is_guard:
        # Domed bronze soldier helmet with spike & crimson plume
        p.p("M-38 -16 Q-26 -54 2 -58 Q28 -52 32 -16 Z", "7a6045", I, 2.2)
        p.box(-40, -20, 74, 8, m, I, 1.5)
        p.poly([(-4, -56), (0, -76), (6, -56)], m, I, 1.2)
        p.p("M-10 -60 Q-34 -72 -44 -48 Q-24 -52 -6 -52 Z", R, I, 1.2)
    elif is_scholar:
        # Crisp white cloth scholar turban
        p.p("M-36 -18 Q-10 -56 26 -24 Q8 -12 -36 -18 Z", "ede6d8", I, 1.8)
        p.p("M-28 -26 Q0 -42 22 -24", None, "c2b6a0", 1.5)
    elif cid == "devotee":
        p.p("M-32 -20 Q-8 -44 20 -26 Q4 -20 -32 -20Z", "c77a3e", I, 1.5)
    elif cid == "astronomer":
        p.e(-22, -42, 15, 16, hair, I, 1.4)
    elif not is_shiva and not is_boy:
        if is_ravana:
            trem = 3.5 * sin(t * 14.0) if expr == "fear" else 0.0
            for k in range(-4, 5):
                if k == 0:
                    continue
                ang = k * 14.0 + trem
                p.push(-6 + k * 23, -10 + abs(k) * 4, 0.55, ang)
                p.e(0, 0, 22, 26, f, I, 2.0)
                p.e(4, -2, 4, 3, "ff6b42")
                p.p("M-20 -12 L-16 -46 L0 -58 L16 -46 L20 -12 Z", m, I, 2.0)
                p.jewel(0, -28, 6, R)
                p.pop()
        if is_yama:
            p.p("M-46 -18 L-58 -54 L-32 -36 L-18 -72 L0 -46 L18 -74 L28 -36 L44 -48 L28 -22 Z", m, I, 2.2)
            p.jewel(-8, -38, 9, R)
        elif cid == "surya":
            p.p("M-46 -16 L-48 -56 L-28 -40 L-16 -82 L0 -50 L14 -88 L26 -42 L38 -52 L28 -22 Z", m, I, 2.2)
            p.sun_disc(-6, -42, 18, 12, m, Y, D)
            p.jewel(-6, -42, 9, "ff551f")
        elif is_fem:
            p.p("M-42 -16 L-40 -42 L-22 -30 L-10 -56 L4 -36 L16 -48 L24 -24 Q-12 -28 -42 -16Z", m, I, 2.0)
            p.jewel(-8, -35, 8, "249b94" if cid == "princess" else R)
        else:
            p.p("M-47 -15 L-50 -49 L-30 -37 L-24 -65 L-5 -42 L8 -70 L17 -40 L32 -50 L27 -23 Q-14 -28 -47 -15Z", m, I, 2.1)
            p.sun_disc(-12, -41, 18, 12, m, Y, D)
            p.jewel(-12, -41, 9, "2b7a9e" if cid == "shani" else R)
        p.filigree(-12, -41, 13, 10)

    p.push(-18, 13, 1.0, -tilt + 5 * sin(4 * t))
    p.jewel(0, 0, 5.5)
    p.e(0, 11, 8.5, 10.5, m, I, 1.4)
    p.jewel(0, 11, 6, "287f8a" if cid == "shani" else R)
    p.e(0, 22, 2.8, 3.8, Y, I, 0.9)
    p.pop()
    p.pop()
    p.pop()


def draw_actor(
    p: Pen,
    cid: str,
    meta: dict,
    x: float,
    y: float,
    t: float,
    scale: float = 1.0,
    facing: int = 1,
    action: str = "idle",
    expr: str = "calm",
    gaze: float = 1.0,
    lid: float = None,
    glow_eye: str = None,
    arm_target: tuple = None,
    far_arm_target: tuple = None,
    bow_deg: float = 0.0,
    walk_phase: float = 0.0,
    shadow_rim: str = None,
    humbled: bool = False,
    third_eye: bool = False,
    tail_pts: list = None,
    weapon_glow: float = 0.0,
    no_weapon: bool = False,
    variant: str = None,
):
    m = meta["palette"]["metal"]
    cloth = meta["palette"]["cloth"]
    sash = meta["palette"]["sash"]
    hair = meta["palette"]["hair"]
    f = meta["skin"]
    if cid == "shani_boy":
        scale *= 0.68
    is_fem = cid in ("sanjna", "chhaya", "princess", "shani_wife")
    is_walk = action in ("walk", "run")
    is_sit = action in ("sit", "meditate")
    step = walk_phase if is_walk else t * 2.2
    bob = 2.5 * sin(t * 2.6 + x * 0.01) + (abs(sin(step)) * 9 if is_walk else 0)
    chin = bow_deg * 0.45 + (12 if expr in ("grief", "sad") else -5 + 1.5 * sin(t * 1.9))
    if lid is None:
        lid = 0.0 if action == "meditate" else ease(abs((t + x * 0.013) % 4.2 - 2.1) * 8.0)

    p.push(x, y - 330 * scale, scale * facing, 0.0, scale)

    p.e(0, 330, 96, 12, I, a=0.42)

    if cid == "surya":
        p.glow(0, 30, 215, "ffaa22", 0.55)
        p.push(0, 30, 1.0, t * 8.0)
        p.sun_disc(0, 0, 138, 24, "f5b83e", "fff2a8", "b5541a")
        p.pop()
    elif cid == "shiva":
        p.glow(0, 32, 195, "7ec8ff", 0.36)
        p.e(0, 32, 108, 108, None, "cceeff", 2.0, 0.45)
        p.filigree(0, 32, 108, 24, "e8f5ff")
    elif cid == "shani" and action not in ("pain", "bound"):
        p.glow(0, 35, 175, "5c6bc0", 0.32)
        p.e(0, 35, 102, 102, None, G, 2.2, 0.55)
        p.filigree(0, 35, 102, 20, Y)

    if shadow_rim or cid == "chhaya":
        rc = shadow_rim or "b39ddb"
        p.glow(0, 140, 170, rc, 0.25 + 0.08 * sin(t * 3.5))

    if cid == "hanuman":
        if tail_pts is None:
            pts = [(-32, 146)]
            for i in range(1, 14):
                uu = i / 13.0
                tx = -32 - uu * 155 - 28 * sin(uu * pi * 1.4 + t * 2.5)
                ty = 146 - uu * 225 + 38 * cos(uu * pi * 1.7 + t * 2.0)
                pts.append((tx, ty))
        else:
            pts = tail_pts
        if len(pts) >= 2:
            tp = sk.Path()
            tp.moveTo(pts[0][0], pts[0][1])
            for px, py in pts[1:]:
                tp.lineTo(px, py)
            p.c.drawPath(tp, paint(I, 21.0, 1.0))
            p.c.drawPath(tp, paint(f, 15.0, 1.0))
            p.c.drawPath(tp, paint(m, 3.0, 0.7))
            p.jewel(pts[-1][0], pts[-1][1], 9, m)

    # Legs (Standing / Walking / Seated / Kneeling / Articulated Kick)
    leg_cloth = "6e3630" if humbled else cloth
    if is_sit:
        p.e(-22, 294, 72, 34, leg_cloth, I, 2.2)
        p.e(24, 294, 72, 34, leg_cloth, I, 2.2)
        p.l(-68, 304, 68, 304, m, 3.5)
        p.e(-52, 314, 18, 10, f, I, 1.8)
        p.e(52, 314, 18, 10, f, I, 1.8)
        torso_dy = 96 - bob * 0.5
    elif action == "kneel":
        # Clean kneeling pose with bent legs grounded on terrace
        bone(p, -22, 232, -52, 310, 13, f, m)
        bone(p, 18, 224, 52, 290, 13, f, m)
        p.p("M-48 296 Q0 318 60 314 L52 328 L-58 326 Z", leg_cloth, I, 2.2)
        p.p("M-38 158 Q6 218 58 242 L48 312 L-54 310 Z", leg_cloth, I, 2.2)
        p.l(-50, 302, 48, 302, m, 3.0)
        torso_dy = 64 - bob * 0.4
    else:
        torso_dy = -bob
        for side in (-1, 1):
            phase = (step / (2 * pi) + (side < 0) * 0.5) % 1.0
            if is_walk:
                stride = 68 if action == "run" else 48
                fx = side * 8 + stride * (0.5 - 2 * phase if phase < 0.5 else ease(2 * phase - 1) - 0.5)
                fy = 319 - (sin(pi * (phase - 0.5) * 2) * (34 if action == "run" else 20) if phase > 0.5 else 0)
            elif action == "kick" and side == 1:
                # Properly articulated kicked leg (bent knee, angled shin & foot)
                bone(p, 18, 166, 98, 184, 13.5, f, m)
                bone(p, 98, 184, 164, 214, 11.5, f, m)
                p.push(166, 216, 1.0, 18.0)
                p.p("M-10 -11 L10 -11 Q12 -4 28 2 Q34 9 25 11 L-10 11Z", f, I, 2.0)
                p.box(-12, -10, 24, 5.0, m, I, 1.0)
                p.pop()
                p.poly([(16, 152), (104, 168), (94, 206), (10, 188)], cloth, I, 2.0)
                continue
            else:
                fx, fy = side * 44, 319
            knee_x = (fx * 0.55 + 16 + (319 - fy) * 0.55) if is_walk else side * 34 + 12
            knee_y = 240
            bone(p, knee_x, knee_y, fx, fy - 6, 11.5, f, m)
            p.push(fx, fy)
            p.p("M-11 -12 L10 -12 Q12 -5 30 1 Q37 9 27 11 L-11 11Z", f, I, 2.0)
            p.box(-13, -11, 26, 5.5, m, I, 1.0)
            p.pop()
            if is_fem:
                if side == 1:
                    p.p("M-38 148 L38 148 L62 316 L-56 316 Z", cloth, I, 2.2)
                    for k in range(5):
                        p.l(-28 + k * 15, 160, -40 + k * 21, 312, m, 1.6, 0.75)
                    p.l(-54, 304, 60, 304, m, 5.0)
            else:
                p.poly(
                    [(side * 28, 152 - bob), (knee_x + side * 30, knee_y - 6), (knee_x + side * 18, knee_y + 26),
                     (knee_x - side * 20, knee_y + 18), (-side * 12, 174 - bob)],
                    leg_cloth, I, 2.0,
                )
                p.l(knee_x - 16, knee_y + 10, knee_x + 18, knee_y + 14, m, 3.5)

    p.push(0, torso_dy, 1.0, bow_deg)

    for i in range(4 if is_fem else 3):
        p.push(-26, 2 + i * 9, 1.0, sin(t * 2.3 + i) * 4 + chin * 0.28)
        p.p("M0 -8 C-38 16 -46 64 -102 48 Q-68 82 -14 44 L8 0", hair, D, 1.0)
        p.pop()
    draw_ribbon(p, -20, 56, t, sash if not humbled else "7a3b34", m, 185 if not is_fem else 155, 22, bow_deg * 0.8, 1)
    if not humbled:
        draw_ribbon(p, -22, 154, t, sash, m, 165, 18, bow_deg * 0.5, 3)

    # Torso & Royal Costume
    p.p("M-15 18 L12 22 L13 45 Q54 48 44 87 L28 148 L-32 156 L-50 75 Q-52 50 -19 45Z", f, I, 2.1)
    if humbled:
        # Respectful draped maroon angavastram sash (shoulders & arms stay VISIBLE & natural!)
        p.p("M-48 58 Q0 88 43 60 L29 152 L-32 156 Z", "e3d2bc" if variant == "white" else "6e3630", I, 2.1)
        p.p("M-48 54 L-20 44 L36 140 L18 152 Z", "9e5232", I, 2.0)
        p.l(-36, 56, 24, 144, G, 2.4, 0.85)
        p.box(-35, 143, 70, 15, "8f5c30", I, 1.8)
    else:
        p.p("M-48 58 Q0 92 43 60 L27 150 L-31 154Z", cloth, I, 2.1)
        if cid == "shiva":
            p.p("M-26 38 Q0 62 28 38", None, "48685c", 7.0)
            p.e(30, 34, 8, 5, "5c8274", I, 1.2)
            for j in range(11):
                p.e(-28 + j * 5.6, 58 + 30 * sin(j * pi / 10), 4.0, 4.0, "6b3b24", I, 0.8)
        else:
            p.p("M-32 49 Q0 110 32 50", None, m, 2.2)
            for j in range(11):
                p.e(-28 + j * 5.6, 57 + 26 * sin(j * pi / 10), 3.0, 3.0, Y, I, 0.9)
        p.p("M-46 56 L-24 47 L33 136 L19 149Z", sash, I, 2.0)
        p.l(-36, 57, 23, 141, m, 2.0)
        p.sun_disc(0, 90, 17, 12, m, Y, D)
        p.jewel(0, 90, 9, "2b7a9e" if cid == "shani" else R)
        p.box(-36, 143, 72, 18, m, I, 2.0)
        for i in range(-3, 4):
            p.jewel(i * 10, 152, 4, cloth)
        p.jewel(0, 152, 11, R)
        if not is_fem:
            p.p("M-28 152 Q-22 208 -42 248 L10 264 Q28 238 28 154Z", sash, I, 2.0)
            for i in range(4):
                p.l(-16 + i * 10, 168, -32 + i * 12, 242, m, 1.5)

    # Head & Crown
    head_id = "scholar" if variant == "scholar" else ("devotee" if humbled else cid)
    draw_face_crown(p, head_id, t, f, m, hair, lid, gaze, chin, expr, glow_eye=glow_eye, third_eye=third_eye)

    # Graceful natural IK arms
    if far_arm_target is None:
        if action in ("namaskar", "pray"):
            ftx, fty = (50, 98)
        elif action == "meditate":
            ftx, fty = (-48, 224)
        elif action == "shield":
            ftx, fty = (48, -4)
        elif action == "fear":
            ftx, fty = (54, 34)
        elif action == "raise":
            ftx, fty = (-68, 128)
        elif action == "push":
            ftx, fty = (98, 92)
        elif action == "cradle":
            ftx, fty = (62, 128)
        elif action == "ride":
            ftx, fty = (74, 112)
        else:
            ftx, fty = (-46 + 10 * sin(step), 156)
    else:
        ftx, fty = far_arm_target

    fex, fey, fx2, fy2 = solve_ik(-36, 60, ftx, fty, 68, 64, bend=-1)
    bone(p, -36, 60, fex, fey, 12.5, f, m)
    bone(p, fex, fey, fx2, fy2, 10.5, f, m)
    p.e(fx2, fy2, 10.5, 10.5, f, I, 1.5)

    if arm_target is None:
        if action in ("namaskar", "pray"):
            tx, ty = (56, 94)
        elif action == "meditate":
            tx, ty = (58, 226)
        elif action == "shield":
            tx, ty = (62, -16)
        elif action in ("point", "curse"):
            tx, ty = (132, 52)
        elif action in ("raise", "bless"):
            tx, ty = (108, -22)
        elif action == "pour":
            tx, ty = (126, 72)
        elif action == "fear":
            tx, ty = (68, 16)
        elif action == "push":
            tx, ty = (118, 88)
        elif action == "cradle":
            tx, ty = (82, 118)
        elif action == "ride":
            tx, ty = (92, 102)
        elif action == "carry_gada":
            tx, ty = (-42, 62)
        else:
            tx, ty = (98 + 8 * sin(t * 2.0), 146)
    else:
        tx, ty = arm_target

    ex, ey, hx, hy = solve_ik(24, 58, tx, ty, 70, 66, bend=1)
    bone(p, 24, 58, ex, ey, 13, f, m)
    bone(p, ex, ey, hx, hy, 11, f, m)
    p.sun_disc(24, 58, 17, 12, m, Y, D)
    p.jewel(24, 58, 9.5, cloth)
    p.jewel(ex, ey, 5.5, R)

    if not no_weapon:
        if cid == "shiva":
            draw_trishula(p, hx, hy, -8 + sin(t * 2) * 2, 1.0, t, max(0.5, weapon_glow))
        elif cid == "shani" and action not in ("pain", "bound", "meditate", "namaskar", "pray"):
            draw_iron_danda(p, hx, hy, -6, 1.0, t, max(0.25, weapon_glow))
        elif cid == "hanuman" and action not in ("oil", "gentle", "pour", "namaskar"):
            draw_gada(p, hx, hy, -52 + sin(t * 3) * 3, 0.96, t, max(0.3, weapon_glow))
        elif cid == "yama" and action not in ("namaskar", "pray"):
            draw_gada(p, hx, hy, -38 if action == "kneel" else 28, 0.78, t, 0.2)
        elif cid == "vikramaditya" and action not in ("oil_press", "namaskar", "pray", "kneel", "ride", "fear", "push"):
            if not humbled:
                draw_sword(p, hx, hy, -28 if action == "raise" else 18, 0.95, t, weapon_glow)
        elif cid == "guard":
            # Spear gripped cleanly right inside front hand!
            p.l(hx, hy + 175, hx, hy - 225, I, 10.0)
            p.l(hx, hy + 175, hx, hy - 225, "7a5236", 6.0)
            p.poly([(hx - 12, hy - 210), (hx, hy - 266), (hx + 12, hy - 210)], "e0dad2", I, 1.8)
        elif cid == "vishwakarma":
            p.l(hx - 14, hy + 14, hx + 46, hy + 38, m, 8.0)
            p.glow(hx + 50, hy + 42, 34, "ffd452", 0.75)
        elif cid == "shani_wife" and action != "curse":
            draw_lamp(p, hx + 18, hy - 8, 0.52, t, 1.0)
        elif cid == "surya":
            p.l(hx, hy + 20, hx, hy - 95, m, 6.0)
            p.e(hx, hy - 102, 16, 12, "ff80ab", I, 1.6)
            p.glow(hx, hy - 102, 36, "ffd86b", 0.6)
        elif variant == "scholar":
            p.l(hx, hy + 14, hx + 36, hy - 48, "e6d6b8", 6.0)

    p.e(hx, hy, 11, 11, f, I, 1.5)
    p.pop()
    p.pop()


def draw_trishula(p: Pen, x, y, deg, s, t, glow=0.6):
    p.push(x, y, s, deg)
    p.glow(0, -170, 82, "ffdd77", 0.45 * glow)
    p.l(0, 120, 0, -180, I, 11.0)
    p.l(0, 120, 0, -180, G, 6.5)
    p.p("M-42 -192 Q-46 -138 0 -132 Q46 -138 42 -192 Q26 -152 0 -146 Q-26 -152 -42 -192Z", G, I, 2.0)
    p.poly([(-10, -148), (0, -236), (10, -148)], Y, I, 2.0)
    p.poly([(-18, -110), (0, -96), (18, -110), (0, -96)], R, I, 1.6)
    p.poly([(-18, -110), (-18, -82), (0, -96)], R, I, 1.6)
    p.poly([(18, -110), (18, -82), (0, -96)], R, I, 1.6)
    p.pop()


def draw_iron_danda(p: Pen, x, y, deg, s, t, glow=0.3):
    p.push(x, y, s, deg)
    p.l(0, 140, 0, -188, I, 12.0)
    p.l(0, 140, 0, -188, "4a527a", 7.0)
    p.e(0, -196, 16, 16, "282c47", G, 2.5)
    p.e(0, -196, 26, 7, None, G, 2.2)
    p.glow(0, -196, 48, "9eb6ff", 0.55 * glow)
    p.pop()


def draw_gada(p: Pen, x, y, deg, s, t, glow=0.4):
    """Sculpted fluted golden Indian lotus-mace (gada) — NO lollipop circle!"""
    p.push(x, y, s, deg)
    p.l(0, 36, 0, -118, I, 12.0)
    p.l(0, 36, 0, -118, G, 7.0)
    p.box(-10, -124, 20, 10, G, I, 1.6)
    # Teardrop ribbed lotus mace head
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


def draw_chakra(p: Pen, x, y, r, t, glow=1.0):
    p.push(x, y, 1.0, t * 210.0)
    p.glow(0, 0, r * 2.2, "ffcf40", 0.55 * glow)
    for j in range(16):
        p.push(0, 0, r / 60.0, j * 360 / 16)
        p.poly([(-8, -46), (0, -68), (8, -46)], "ffe685", I, 1.2)
        p.pop()
    p.e(0, 0, r * 0.82, r * 0.82, G, I, 2.2)
    p.e(0, 0, r * 0.52, r * 0.52, "ff8f26", I, 1.8)
    p.e(0, 0, r * 0.24, r * 0.24, Y, I, 1.5)
    p.pop()


def draw_vel(p: Pen, x, y, s, deg, t, glow=1.0):
    p.push(x, y, s, deg)
    p.glow(0, -60, 72, "ffcf40", 0.48 * glow)
    p.l(0, 120, 0, -40, I, 9.0)
    p.l(0, 120, 0, -40, G, 5.0)
    p.p("M0 -130 C28 -88 32 -46 0 -24 C-32 -46 -28 -88 0 -130Z", "ffe585", I, 2.2)
    p.p("M0 -106 C10 -78 10 -52 0 -38 C-10 -52 -10 -78 0 -106Z", "ff8c28", None)
    p.pop()


def draw_shani_idol(p: Pen, x, y, s, t, oil_flow=0.0, eye_glow=0.6):
    p.push(x, y, s)
    p.box(-110, -28, 220, 28, "5e4034", I, 2.5)
    p.box(-94, -52, 188, 26, "75513e", I, 2.2)
    p.l(-108, -28, 108, -28, G, 2.5)
    p.l(-92, -52, 92, -52, G, 2.5)
    for k in range(-3, 4):
        p.e(k * 24, -39, 5, 5, G, I, 1.0)
    p.glow(0, -170, 195, "7c88d8", 0.24 + 0.12 * eye_glow)
    p.p("M-64 -52 Q-68 -245 0 -286 Q68 -245 64 -52 Z", "222230", I, 3.0)
    p.p("M-46 -58 Q-48 -225 0 -260 Q48 -225 46 -58 Z", "2e2e40", "45455f", 1.5)
    p.p("M-38 -195 Q-20 -208 -6 -195 Q-20 -184 -38 -195Z", Y, I, 1.5, eye_glow)
    p.p("M6 -195 Q20 -208 38 -195 Q20 -184 6 -195Z", Y, I, 1.5, eye_glow)
    p.e(-22, -195, 4.5, 4.5, "ffcf40" if eye_glow > 0.4 else I, a=eye_glow)
    p.e(22, -195, 4.5, 4.5, "ffcf40" if eye_glow > 0.4 else I, a=eye_glow)
    p.glow(-22, -195, 22, "ffbe3b", 0.45 * eye_glow)
    p.glow(22, -195, 22, "ffbe3b", 0.45 * eye_glow)
    p.l(0, -238, 0, -214, "ffcf40", 3.2)
    for j in range(11):
        ang = pi * (0.12 + 0.76 * j / 10.0)
        p.e(52 * cos(ang), -150 + 52 * sin(ang), 9, 9, "f59e0b" if j % 2 == 0 else "d94e1f", I, 1.2)
    if oil_flow > 0.02:
        phase = t * 4.0
        for sx in (-12, 0, 14):
            pts = [(sx + 5 * sin(phase + i * 0.6), -260 + i * 19) for i in range(12)]
            for i in range(len(pts) - 1):
                p.l(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], "ffbe33", 4.5 * oil_flow, 0.72)
        p.glow(0, -278, 36, "ffcf40", 0.55 * oil_flow)
    draw_lamp(p, 0, -78, 0.9, t, 1.0)
    p.pop()


def draw_crow(p: Pen, x, y, s, t, wing_speed=5.2, facing=1):
    """Articulated flapping Crow with luminous slate-indigo wings & crisp gold rim lines."""
    flap = sin(t * wing_speed)
    p.push(x, y, s * facing, 4.0 * sin(t * 2.5), s)
    # Back wing
    p.push(-10, -8, 1.0, -34 + flap * 32)
    p.p("M0 0 Q-56 -54 -116 -24 Q-82 8 -14 14 Z", "2b3052", "8fa8ff", 2.0)
    p.pop()
    # Fan tail feathers
    p.p("M-42 6 L-114 -8 L-108 12 L-118 24 L-40 18 Z", "252845", G, 1.8)
    # Body with sheen
    p.e(0, 4, 50, 23, "2e3254", G, 2.2)
    p.e(10, -3, 34, 12, "4a5280", None, a=0.62)
    # Front flapping wing with feather highlights
    p.push(2, -4, 1.0, 26 - flap * 42)
    p.p("M0 0 Q-48 -72 -130 -40 Q-94 -2 -18 16 Z", "383e66", G, 2.2)
    for k in range(5):
        p.l(-20 - k * 20, -16 - k * 5, -52 - k * 18, 6 - k * 2, "9fb6ff", 1.8, 0.72)
    p.pop()
    # Head, gleam eye & beak
    p.e(42, -14, 19, 16, "2e3254", G, 2.0)
    p.poly([(56, -18), (88, -10), (58, -4)], "9096b5", I, 1.6)
    p.e(46, -17, 4.2, 4.2, "ffcf40")
    p.e(47, -17, 1.8, 1.8, I)
    p.pop()


def draw_horse(p: Pen, x, y, s, t, coat="3c261f", mane="1e1214", gallop=1.0, facing=1, smoke_out=0.0):
    """Graceful sculpted Tholu Bommalata anatomical horse (used for Surya chariot, Sanjna Mare, & Black Stallion)."""
    alpha = max(0.0, 1.0 - smoke_out)
    if alpha <= 0.02:
        return
    phase = t * (8.5 if gallop > 0.2 else 1.4)
    p.push(x, y, s * facing, -3.5 * sin(phase) * gallop, s)
    p.e(0, 108, 92, 11, I, a=0.32 * alpha)

    # Flowing curved tail
    tw = 12 * sin(t * 5.2)
    p.p(f"M-68 -6 C-112 -18 -132 {16+tw} -122 {56+tw} Q-98 {44+tw} -72 16 Z", mane, I, 1.8, alpha)

    # Articulated back legs (curved thigh + hock + hoof)
    for off in (0.0, 0.48):
        a = sin(phase + off * 2 * pi) * 28 * gallop
        p.push(-52, 26, 1.0, a)
        p.p("M-18 -10 Q-26 24 -8 42 L6 38 Q16 14 8 -12 Z", coat, I, 1.9, alpha)
        p.l(-6, 40, -14, 78, I, 13, alpha)
        p.l(-6, 40, -6, 78, coat, 8.5, alpha)
        p.poly([(-18, 76), (0, 76), (4, 86), (-18, 86)], I, None, 1.0, alpha)
        p.pop()

    # Sculpted curved equine torso (broad chest, tapered flank, rounded rump)
    p.p("M-74 6 C-76 -26 -38 -32 -8 -18 C16 -10 42 -26 62 -10 C78 6 76 34 50 40 C22 46 -18 38 -52 44 C-72 46 -74 24 -74 6 Z",
        coat, I, 2.4, alpha)
    # Soft backlit highlight ridge along back & flank
    p.p("M-58 -10 Q-16 -22 38 -12", None, Y, 1.5, 0.45 * alpha)

    # Articulated front legs
    for off in (0.22, 0.72):
        a = sin(phase + off * 2 * pi) * 32 * gallop
        p.push(48, 22, 1.0, a)
        p.p("M-14 -8 Q-10 22 4 40 L16 36 Q18 10 10 -10 Z", coat, I, 1.9, alpha)
        p.l(8, 38, 12, 80, I, 12, alpha)
        p.l(8, 38, 12, 80, coat, 8.0, alpha)
        p.poly([(2, 78), (20, 78), (24, 88), (2, 88)], I, None, 1.0, alpha)
        p.pop()

    # Arched muscular neck, sculpted head, ears & flowing silky mane
    p.push(48, -12, 1.0, -6 + 6 * sin(phase) * gallop)
    p.p("M-16 14 C-14 -24 6 -66 28 -74 C44 -76 50 -58 34 -40 C24 -16 24 8 18 22 Z", coat, I, 2.2, alpha)
    # Flowing scalloped mane
    p.p("M24 -72 C-6 -64 -26 -38 -32 -4 Q-12 -18 -2 -44 Z", mane, I, 1.6, alpha)
    # Refined carved equine head & muzzle
    p.p("M20 -72 C36 -76 62 -56 72 -38 C76 -28 66 -20 56 -24 C42 -30 30 -36 18 -46 Z", coat, I, 2.1, alpha)
    # Alert pointed ears
    p.poly([(20, -68), (18, -94), (32, -74)], coat, I, 1.6, alpha)
    # Expressive eye & golden bridle trim
    p.e(38, -56, 3.6, 3.2, Y, I, 0.8, alpha)
    p.e(39, -56, 1.8, 1.8, I, a=alpha)
    p.l(32, -46, 62, -30, G, 2.4, 0.85 * alpha)
    p.e(62, -30, 3.2, 3.2, G, I, 0.8, alpha)
    p.pop()
    p.pop()


def draw_surya_chariot(p: Pen, cx, cy, s, t, surya_meta: dict):
    p.push(cx, cy + 10 * sin(t * 1.8), s)
    p.glow(0, -40, 440, "ffaa22", 0.36)
    # 7 majestic staggered solar stallions galloping horizontally right
    coats = ["f2d6a2", "e8b068", "d97b38", "f4e2c1", "c95f2c", "f0c378", "e59348"]
    for idx in range(6, -1, -1):
        hx = 215 + idx * 52
        hy = 32 - (idx % 3) * 14 + 6 * sin(t * 4.5 + idx)
        draw_horse(p, hx, hy, 0.72 + (6 - idx) * 0.025, t + idx * 0.22, coat=coats[idx], mane="fff1a8", gallop=1.0, facing=1)
        p.l(-45, -18, hx + 58, hy - 32, "ffd55a", 1.8, 0.60)
    draw_actor(p, "surya", surya_meta, -70, 56, t, scale=0.82, facing=1, action="hold", expr="calm", weapon_glow=0.8)
    p.p("M-185 38 L-160 -42 L48 -42 L74 38 Z", "c93824", I, 3.0)
    p.box(-192, 32, 276, 16, G, I, 2.2)
    p.p("M-160 -42 Q-56 -88 48 -42", None, G, 5.0)
    for k in range(-4, 5):
        p.jewel(-56 + k * 24, -4, 6, Y if k % 2 == 0 else R)
    p.push(-72, 58, 1.0, t * 140.0)
    p.e(0, 0, 74, 74, None, I, 18.0)
    p.e(0, 0, 74, 74, None, G, 11.0)
    for k in range(12):
        ang = 2 * pi * k / 12
        p.l(0, 0, 70 * cos(ang), 70 * sin(ang), G, 4.5)
    p.jewel(0, 0, 16, "ff551f")
    p.pop()
    p.pop()


def draw_scales(p: Pen, x, y, s, t, tilt_deg=0.0, glow=1.0):
    p.push(x, y, s)
    p.glow(0, -10, 150, "ffd452", 0.38 * glow)
    p.l(0, -90, 0, 130, G, 8.0)
    p.e(0, -94, 14, 14, Y, I, 2.0)
    p.box(-46, 128, 92, 16, G, I, 2.0)
    p.push(0, -76, 1.0, tilt_deg)
    p.l(-124, 0, 124, 0, I, 11.0)
    p.l(-124, 0, 124, 0, G, 6.5)
    for sx in (-116, 116):
        p.push(sx, 0, 1.0, -tilt_deg)
        p.l(0, 0, -28, 84, Y, 2.0)
        p.l(0, 0, 28, 84, Y, 2.0)
        p.p("M-40 84 Q0 112 40 84 Z", G, I, 2.2)
        p.glow(0, 88, 36, "ffea96", 0.45 * glow)
        p.pop()
    p.pop()
    p.pop()


def draw_oil_press(p: Pen, x, y, s, t, turn_angle=0.0):
    """2.5D carved stone & wood Indian oil-press (ghani)."""
    p.push(x, y, s)
    p.e(0, 16, 98, 22, I, a=0.35)
    p.p("M-82 14 L-62 -94 L62 -94 L82 14 Z", "5c4e4a", I, 3.0)
    p.box(-74, -102, 148, 16, "7a6860", I, 2.2)
    p.e(0, -96, 52, 13, "d99b26", I, 1.6)
    px_top = 34 * cos(turn_angle)
    p.l(0, -82, px_top, -214, I, 22.0)
    p.l(0, -82, px_top, -214, "7a4b2a", 15.0)
    # Rotating heavy wooden beam extending to walker's side
    bx = 220 * cos(turn_angle)
    by = -132 + 24 * sin(turn_angle)
    p.l(-bx * 0.2, -172, bx, by, I, 20.0)
    p.l(-bx * 0.2, -172, bx, by, "945c32", 13.0)
    p.l(72, -20, 72, 18, "ffbe33", 4.5, 0.85)
    p.p("M52 16 Q72 44 92 16 L88 0 L56 0 Z", "99522a", I, 2.0)
    p.pop()


def draw_saturn(p: Pen, x, y, r, t, glow=1.0):
    p.push(x, y, 1.0, -18.0)
    p.glow(0, 0, r * 2.8, "ffcf66", 0.34 * glow)
    p.c.save()
    p.c.clipRect(sk.Rect.MakeLTRB(-r * 3.0, -r * 3.0, r * 3.0, 0.0))
    for rx, ry, w, c, al in [
        (r * 2.35, r * 0.62, r * 0.26, "d9b26f", 0.78),
        (r * 1.92, r * 0.51, r * 0.14, "fff0b3", 0.70),
        (r * 1.58, r * 0.42, r * 0.18, "9e794c", 0.60),
    ]:
        p.c.drawOval(sk.Rect.MakeLTRB(-rx, -ry, rx, ry), paint(c, w, al))
    p.pop()
    p.e(0, 0, r, r, "c99d56", I, 2.5)
    p.c.save()
    sph = sk.Path()
    sph.addOval(sk.Rect.MakeLTRB(-r, -r, r, r))
    p.c.clipPath(sph, True)
    for dy, h, c, al in [
        (-r * 0.65, r * 0.26, "f5d990", 0.75),
        (-r * 0.25, r * 0.22, "a8793e", 0.65),
        (r * 0.06, r * 0.24, "e8c474", 0.72),
        (r * 0.42, r * 0.28, "8c6132", 0.68),
    ]:
        p.box(-r * 1.2, dy, r * 2.4, h, c, a=al)
    p.glow(-r * 0.35, -r * 0.35, r * 1.3, "fff8d6", 0.38)
    p.e(r * 0.42, r * 0.12, r * 0.85, r * 1.1, "181224", a=0.45)
    p.pop()
    p.c.save()
    p.c.clipRect(sk.Rect.MakeLTRB(-r * 3.0, 0.0, r * 3.0, r * 3.0))
    for rx, ry, w, c, al in [
        (r * 2.35, r * 0.62, r * 0.26, "d9b26f", 0.92),
        (r * 1.92, r * 0.51, r * 0.14, "fff0b3", 0.88),
        (r * 1.58, r * 0.42, r * 0.18, "9e794c", 0.78),
    ]:
        p.c.drawOval(sk.Rect.MakeLTRB(-rx, -ry, rx, ry), paint(c, w, al))
    p.pop()
    p.pop()


def draw_particles(p: Pen, kind: str, t: float, seed: int = 1, count: int = 34, cx: float = 960, cy: float = 540):
    rng = random.Random(seed)
    if kind in ("gold", "sparks", "ember"):
        color = "ffd166" if kind == "gold" else ("ff9f33" if kind == "ember" else "fff2a8")
        for i in range(count):
            spd = rng.uniform(0.08, 0.24)
            ph = (t * spd + i / count + rng.random() * 0.2) % 1.0
            px = cx + rng.uniform(-760, 760) + 32 * sin(t * 1.2 + i)
            py = cy + 320 - ph * 780
            rad = rng.uniform(2.2, 5.2) * sin(pi * ph)
            if rad > 0.6:
                p.glow(px, py, rad * 3.8, color, 0.35)
                p.e(px, py, rad, rad, Y, a=0.88)
    elif kind == "dust":
        for i in range(count):
            ph = (t * rng.uniform(0.04, 0.09) + i / count) % 1.0
            px = rng.uniform(80, 1840) + 24 * sin(t * 0.65 + i)
            py = 1080 - ph * 1080
            p.e(px, py, rng.uniform(1.6, 3.6), rng.uniform(1.6, 3.6), Y, a=0.42)
    elif kind == "mist":
        for i in range(10):
            px = ((i * 250 + t * 28) % 2400) - 240
            py = cy + 40 * sin(t * 0.4 + i)
            p.glow(px, py, 240, "f5e1b8", 0.08)
    elif kind == "petals":
        for i in range(min(count, 26)):
            ph = (t * rng.uniform(0.10, 0.18) + i / 26) % 1.0
            px = cx + rng.uniform(-820, 820) + 46 * sin(t * 0.9 + i * 1.7)
            py = -40 + ph * 1160
            p.push(px, py, 1.0, (t * 45 + i * 31) % 360)
            p.e(0, 0, 8, 4, "ff9e8a", a=0.78)
            p.pop()
    elif kind == "stars":
        for i in range(count):
            sx = rng.uniform(20, 1900)
            sy = rng.uniform(20, 980)
            a = 0.45 + 0.45 * sin(t * 1.8 + i * 1.3)
            p.e(sx, sy, rng.uniform(1.2, 2.8), rng.uniform(1.2, 2.8), Y, a=a)
