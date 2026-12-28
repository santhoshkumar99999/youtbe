"""Articulated Tholu Bommalata / Epic Mythology Animation Studio V2 Puppet & Prop Library
for Shani Saga. Every major figure has a bespoke silhouette, crown, costume, palette, weapon/prop,
expressive animated face (blinking eyelids, gaze tracking, brow, chin tilt, swinging earring),
two-link IK arms, brass pin-joints, and trailing hair/sash physics.
"""
import math
import random
from math import acos, atan2, cos, hypot, pi, sin
import skia as sk
from ink import D, G, I, Pen, R, Y, col, ease, lerp, mix_hex, paint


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
        p.jewel(0, 0, max(3.5, r * 0.62))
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

    p.push(-6, 30, 1.0, tilt)
    p.push(6, -30)

    if is_stranger:
        # Deep mysterious hooded profile
        p.p("M-40 -34 Q-4 -66 28 -26 L38 2 Q28 24 14 38 L-48 48 Q-58 6 -40 -34Z", "243545", I, 2.4)
        p.p("M-12 -18 Q18 -36 28 -10 Q24 18 6 32 L-16 14Z", "12101a", None)
        p.e(14, -4, 4.5, 3.5, "c5b3f2", a=0.75 + 0.25 * sin(t * 2.5))
        p.pop(); p.pop()
        return

    # Hair back & bun
    p.e(-16, -6, 34 if not is_fem else 38, 42 if not is_fem else 46, hair, I, 2.0)
    if not is_shiva and not is_boy:
        p.e(-32, -48, 20, 20, hair, I, 1.8)
        for i in range(3):
            p.e(-32, -48, 6 + 4 * i, 7 + 4 * i, None, D, 0.9)

    if is_shiva:
        # Tall matted jata crown + glowing crescent moon + Ganga trickle
        p.p("M-32 -16 Q-28 -78 2 -96 Q24 -76 22 -18 Z", hair, I, 2.4)
        for i in range(4):
            p.p(f"M{-24+i*12} -24 Q{-16+i*12} -60 {0+i*8} -82", None, "485469", 2.0, 0.7)
        # Crescent moon
        p.p("M-18 -64 Q-32 -52 -16 -38 Q-24 -52 -12 -60 Z", "f4fbff", I, 1.2)
        p.glow(-19, -51, 24, "cceeff", 0.55)
        # Ganga stream
        p.p("M4 -82 Q-28 -55 -48 -18 Q-58 8 -46 38", None, "8ad8ff", 3.5, 0.85)
        p.glow(-32, -38, 18, "8ad8ff", 0.35)

    if is_monkey:
        # Hanuman heroic profile with rounded muzzle & red tilak
        p.p("M-28 -24 Q-2 -52 24 -26 L26 -6 Q46 0 42 18 Q39 30 22 30 L8 34 L-12 24 L-24 6Z", f, I, 2.2)
        p.p("M20 -4 Q42 0 40 16 Q32 22 18 16 Z", "f09c62", I, 1.4)
        p.p("M14 14 Q28 10 38 14 Q26 20 14 14", R, I, 1.0)
    else:
        # Classic sculpted V2 Indian profile head
        jaw = "M-27 -23 Q-4 -49 23 -24 L25 -9 L38 7 Q39 10 27 10 L28 17 Q25 19 28 24 Q26 36 10 33 L-9 26 L-22 6Z"
        p.p(jaw, f, I, 2.1)
        p.p("M-16 2 Q-6 21 22 30 L8 32 L-14 23Z", "70333a", None, a=0.32)
        p.p("M23 -12 L24 -7 L36 7 L28 6", Y, None, 1.0, 0.55)

    # Elder white beard
    if is_elder:
        p.p("M12 20 Q28 22 32 46 Q20 74 4 68 Q-12 58 -4 26 Z", "e8dfd0", I, 1.8)
        for i in range(4):
            p.l(2 + i * 5, 28, 6 + i * 4, 58 - i * 4, "b8ac98", 1.2)
    elif not is_fem and not is_boy and not is_monkey:
        # Regal mustache
        p.p("M27 13 C16 10 7 22 1 12 Q-1 10 3 9 C-4 8 -2 19 7 18 Q22 14 28 16Z", hair, I, 0.9)

    # Hair side lock & ear
    p.p("M-20 -10 Q-14 -1 -17 16 Q-4 14 -8 1 Q-12 -18 5 -23 L-22 -22Z", hair, hair)
    p.e(-18, 7, 7.5, 11, f, I, 1.5)
    p.p("M-20 11 Q-26 -4 -14 4 L-18 8", None, D, 1.2)

    # Tilak / bindi / third eye
    if is_shiva:
        for i in range(3):
            p.l(4, -22 + i * 3.5, 22, -22 + i * 3.5, "e8f3ff", 1.8, 0.9)
        if third_eye:
            p.e(18, -17, 3.0, 5.8, "ff5522", Y, 1.0)
            p.glow(18, -17, 26, "ff8833", 0.72)
    elif is_fem:
        p.e(20, -16, 2.8, 2.8, R, Y, 0.6)
        p.p("M27 8 Q34 15 26 19", None, G, 1.6)  # nose ring
    elif not is_boy:
        p.e(21, -16, 2.1, 5.2, R if not cid == "shani" else "d8e6ff", I, 0.5)
    else:
        p.e(20, -15, 1.8, 4.0, "b8c7ff", I, 0.4)

    # Expressive Eyebrow
    brow_y = -11
    if expr == "anger":
        p.l(0, brow_y - 3, 23, brow_y + 5, I, 2.8)
    elif expr == "grief" or expr == "sad":
        p.l(0, brow_y + 4, 21, brow_y - 4, I, 2.1)
    elif expr == "fear":
        p.l(-1, brow_y - 5, 21, brow_y - 7, I, 2.0)
    else:
        p.p("M-3 -8 Q7 -18 22 -10 Q13 -12 -3 -6", hair, I, 1.0)

    # Expressive Animated Eye (clipped pupil inside eyelid)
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

    # Mouth
    if expr == "anger":
        p.p("M12 22 Q20 18 28 21", None, I, 1.8)
    elif expr == "grief" or expr == "sad":
        p.p("M11 24 Q19 19 27 23", None, I, 1.6)
    elif expr == "smile":
        p.p("M11 20 Q20 26 28 19", None, R, 1.7)
    else:
        p.p("M10 21 Q19 16 28 18 Q22 23 15 21", R, I, 0.85)

    # Bespoke Crowns / Headdresses
    if not is_shiva and not is_boy and cid not in ("devotee", "astronomer"):
        if is_ravana:
            # 10 dramatic fanned crowns / shadowed heads around main head
            for k in range(-4, 5):
                if k == 0:
                    continue
                ang = k * 14.0
                p.push(-6 + k * 23, -10 + abs(k) * 4, 0.55, ang)
                p.e(0, 0, 22, 26, f, I, 2.0)
                p.e(4, -2, 4, 3, "ff6b42")
                p.p("M-20 -12 L-16 -46 L0 -58 L16 -46 L20 -12 Z", m, I, 2.0)
                p.jewel(0, -28, 6, R)
                p.pop()
        if is_yama:
            # Regal horned crown
            p.p("M-46 -18 L-58 -54 L-32 -36 L-18 -72 L0 -46 L18 -74 L28 -36 L44 -48 L28 -22 Z", m, I, 2.2)
            p.jewel(-8, -38, 9, R)
        elif cid == "surya":
            # Tall radiant solar crown
            p.p("M-46 -16 L-48 -56 L-28 -40 L-16 -82 L0 -50 L14 -88 L26 -42 L38 -52 L28 -22 Z", m, I, 2.2)
            p.sun_disc(-6, -42, 18, 12, m, Y, D)
            p.jewel(-6, -42, 9, "ff551f")
        elif is_fem:
            # Delicate arched mukuta / veil crown
            p.p("M-42 -16 L-40 -42 L-22 -30 L-10 -56 L4 -36 L16 -48 L24 -24 Q-12 -28 -42 -16Z", m, I, 2.0)
            p.jewel(-8, -35, 8, "249b94" if cid == "princess" else R)
        else:
            p.p("M-47 -15 L-50 -49 L-30 -37 L-24 -65 L-5 -42 L8 -70 L17 -40 L32 -50 L27 -23 Q-14 -28 -47 -15Z", m, I, 2.1)
            p.sun_disc(-12, -41, 18, 12, m, Y, D)
            p.jewel(-12, -41, 9, "2b7a9e" if cid == "shani" else R)
        p.filigree(-12, -41, 13, 10)
    elif cid == "devotee":
        # Simple knotted hair/turban wrap
        p.p("M-32 -20 Q-8 -44 20 -26 Q4 -20 -32 -20Z", "c77a3e", I, 1.5)
    elif cid == "astronomer":
        p.e(-22, -42, 15, 16, hair, I, 1.4)

    # Swinging gold earring (lags head tilt)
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
):
    """Draw a fully articulated V2 puppet with feet grounded near y."""
    m = meta["palette"]["metal"]
    cloth = meta["palette"]["cloth"]
    sash = meta["palette"]["sash"]
    hair = meta["palette"]["hair"]
    f = meta["skin"]
    if cid == "shani_boy":
        scale *= 0.68
    is_fem = cid in ("sanjna", "chhaya", "princess", "shani_wife")
    is_walk = action in ("walk", "run")
    is_sit = action in ("sit", "meditate", "kneel")
    step = walk_phase if is_walk else t * 2.2
    bob = 2.5 * sin(t * 2.6 + x * 0.01) + (abs(sin(step)) * 9 if is_walk else 0)
    chin = bow_deg * 0.65 + (14 if expr in ("grief", "sad") else -5 + 1.5 * sin(t * 1.9))
    if lid is None:
        lid = 0.0 if action == "meditate" else ease(abs((t + x * 0.013) % 4.2 - 2.1) * 8.0)

    p.push(x, y - 330 * scale, scale * facing, 0.0, scale)

    # Ground contact shadow
    p.e(0, 330, 96, 12, I, a=0.45)

    # Optional Surya divine 24-ray halo behind shoulders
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

    # Shadow Aura rim for Chhaya
    if shadow_rim or cid == "chhaya":
        rc = shadow_rim or "b39ddb"
        p.glow(0, 140, 170, rc, 0.25 + 0.08 * sin(t * 3.5))

    # Optional Hanuman curving animated tail
    if cid == "hanuman":
        if tail_pts is None:
            pts = [(-32, 146)]
            for i in range(1, 14):
                u = i / 13.0
                tx = -32 - u * 165 - 30 * sin(u * pi * 1.4 + t * 2.5)
                ty = 146 - u * 235 + 42 * cos(u * pi * 1.7 + t * 2.0)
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

    # Legs (Standing / Walking / Seated / Kneeling / Kick)
    if is_sit:
        # Crossed lotus meditation legs
        p.e(-22, 294, 72, 34, cloth, I, 2.2)
        p.e(24, 294, 72, 34, cloth, I, 2.2)
        p.l(-68, 304, 68, 304, m, 3.5)
        p.e(-52, 314, 18, 10, f, I, 1.8)
        p.e(52, 314, 18, 10, f, I, 1.8)
        torso_dy = 96 - bob * 0.5
    elif action == "kneel":
        bone(p, -18, 224, -46, 304, 12, f, m)
        bone(p, 24, 224, 58, 302, 12, f, m)
        p.p("M-40 165 Q2 215 62 248 L48 318 L-58 316 Z", cloth, I, 2.2)
        torso_dy = 66 - bob * 0.4
    else:
        torso_dy = -bob
        for side in (-1, 1):
            phase = (step / (2 * pi) + (side < 0) * 0.5) % 1.0
            if is_walk:
                stride = 68 if action == "run" else 48
                fx = side * 8 + stride * (0.5 - 2 * phase if phase < 0.5 else ease(2 * phase - 1) - 0.5)
                fy = 319 - (sin(pi * (phase - 0.5) * 2) * (34 if action == "run" else 20) if phase > 0.5 else 0)
            elif action == "kick" and side == 1:
                fx, fy = 148, 205
            else:
                fx, fy = side * 44, 319
            knee_x = (fx * 0.55 + 16 + (319 - fy) * 0.55) if (is_walk or (action == "kick" and side == 1)) else side * 34 + 12
            knee_y = 240 if not (action == "kick" and side == 1) else 222
            bone(p, knee_x, knee_y, fx, fy - 6, 11.5, f, m)
            p.push(fx, fy)
            p.p("M-11 -12 L10 -12 Q12 -5 30 1 Q37 9 27 11 L-11 11Z", f, I, 2.0)
            p.box(-13, -11, 26, 5.5, m, I, 1.0)
            p.pop()
            if is_fem:
                # Flowing pleated saree skirt covering legs cleanly
                if side == 1:
                    p.p("M-38 148 L38 148 L62 316 L-56 316 Z", cloth, I, 2.2)
                    for k in range(5):
                        p.l(-28 + k * 15, 160, -40 + k * 21, 312, m, 1.6, 0.75)
                    p.l(-54, 304, 60, 304, m, 5.0)
            else:
                p.poly(
                    [(side * 28, 152 - bob), (knee_x + side * 30, knee_y - 6), (knee_x + side * 18, knee_y + 26),
                     (knee_x - side * 20, knee_y + 18), (-side * 12, 174 - bob)],
                    cloth, I, 2.0,
                )
                p.l(knee_x - 16, knee_y + 10, knee_x + 18, knee_y + 14, m, 3.5)

    p.push(0, torso_dy, 1.0, bow_deg)

    # Trailing Hair & Silk Ribbons
    for i in range(4 if is_fem else 3):
        p.push(-26, 2 + i * 9, 1.0, sin(t * 2.3 + i) * 4 + chin * 0.28)
        p.p("M0 -8 C-38 16 -46 64 -102 48 Q-68 82 -14 44 L8 0", hair, D, 1.0)
        p.pop()
    draw_ribbon(p, -20, 56, t, sash, m, 195 if not is_fem else 155, 22, bow_deg * 0.8, 1)
    if not humbled:
        draw_ribbon(p, -22, 154, t, sash, m, 175, 18, bow_deg * 0.5, 3)

    # Torso & Royal Costume
    p.p("M-15 18 L12 22 L13 45 Q54 48 44 87 L28 148 L-32 156 L-50 75 Q-52 50 -19 45Z", f, I, 2.1)
    if humbled:
        # Respectful sculpted draped maroon-ochre shawl with soft curved folds & gold border
        p.p("M-52 48 Q-4 32 46 52 Q64 118 46 196 Q0 218 -54 196 Q-68 122 -52 48 Z", "7a3b34", I, 2.4)
        p.p("M-40 58 Q0 82 38 62", None, G, 3.0, 0.85)
        for fd in (-22, -4, 14, 30):
            p.p(f"M{fd} 64 Q{fd-10} 130 {fd-4} 194", None, "4a1e20", 2.0, 0.65)
        p.p("M-52 184 Q0 206 46 184", None, G, 3.5, 0.85)
        for j in range(9):
            p.e(-42 + j * 10.5, 190 + 10 * sin(j * pi / 8), 2.0, 2.0, Y)
    else:
        p.p("M-48 58 Q0 92 43 60 L27 150 L-31 154Z", cloth, I, 2.1)
        if cid == "shiva":
            # Serpent coiled around neck + rudraksha mala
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
        # Waist belt
        p.box(-36, 143, 72, 18, m, I, 2.0)
        for i in range(-3, 4):
            p.jewel(i * 10, 152, 4, cloth)
        p.jewel(0, 152, 11, R)
        if not is_fem:
            p.p("M-28 152 Q-22 208 -42 248 L10 264 Q28 238 28 154Z", sash, I, 2.0)
            for i in range(4):
                p.l(-16 + i * 10, 168, -32 + i * 12, 242, m, 1.5)

    # Head & Crown
    draw_face_crown(p, "devotee" if humbled else cid, t, f, m, hair, lid, gaze, chin, expr, glow_eye=glow_eye, third_eye=third_eye)

    # Arms (two-link IK with props/gestures)
    if humbled:
        # Humble shawl folds cleanly over shoulders
        p.pop()
        p.pop()
        return

    if far_arm_target is None:
        if action in ("namaskar", "pray", "meditate"):
            ftx, fty = (52, 108) if action != "meditate" else (-48, 224)
        elif action == "shield":
            ftx, fty = (74, 18)
        elif action == "fear":
            ftx, fty = (56, 44)
        elif action == "raise":
            ftx, fty = (-68, 128)
        else:
            ftx, fty = (-46 + 10 * sin(step), 156)
    else:
        ftx, fty = far_arm_target

    fex, fey, fx2, fy2 = solve_ik(-36, 60, ftx, fty, 68, 64, bend=-1)
    bone(p, -36, 60, fex, fey, 13, f, m)
    bone(p, fex, fey, fx2, fy2, 11, f, m)
    p.e(fx2, fy2, 11, 11, f, I, 1.5)

    if arm_target is None:
        if action in ("namaskar", "pray"):
            tx, ty = (56, 104)
        elif action == "meditate":
            tx, ty = (58, 226)
        elif action == "shield":
            tx, ty = (82, 4)
        elif action == "point" or action == "curse":
            tx, ty = (142, 44)
        elif action == "raise" or action == "bless":
            tx, ty = (108, -28)
        elif action == "pour":
            tx, ty = (122, 62)
        elif action == "fear":
            tx, ty = (76, 14)
        else:
            tx, ty = (98 + 10 * sin(t * 2.0), 146)
    else:
        tx, ty = arm_target

    ex, ey, hx, hy = solve_ik(24, 58, tx, ty, 70, 66, bend=1)
    bone(p, 24, 58, ex, ey, 13.5, f, m)
    bone(p, ex, ey, hx, hy, 11.5, f, m)
    p.sun_disc(24, 58, 17, 12, m, Y, D)
    p.jewel(24, 58, 9.5, cloth)
    p.jewel(ex, ey, 5.5, R)

    # Hand Held Signature Weapons & Props
    if cid == "shiva":
        draw_trishula(p, hx, hy, -8 + sin(t * 2) * 2, 1.0, t, max(0.5, weapon_glow))
    elif cid == "shani" and action not in ("pain", "bound", "meditate"):
        draw_iron_danda(p, hx, hy, -6, 1.0, t, max(0.25, weapon_glow))
    elif cid == "hanuman" and action not in ("oil", "gentle", "pour"):
        draw_gada(p, hx, hy, -18 + sin(t * 3) * 4, 1.0, t, max(0.3, weapon_glow))
    elif cid == "yama":
        draw_gada(p, hx, hy, 12, 0.85, t, 0.2)
    elif cid == "vikramaditya" and action not in ("oil_press", "namaskar", "pray", "kneel"):
        draw_sword(p, hx, hy, -28 if action == "raise" else 18, 0.95, t, weapon_glow)
    elif cid == "guard":
        p.l(hx, hy + 160, hx, hy - 220, "6b482e", 7.0)
        p.poly([(hx - 12, hy - 210), (hx, hy - 265), (hx + 12, hy - 210)], "d9d4cc", I, 1.8)
    elif cid == "vishwakarma":
        p.l(hx - 12, hy + 18, hx + 48, hy - 28, m, 8.0)
        p.glow(hx + 52, hy - 32, 34, "ffd452", 0.7)
    elif cid == "shani_wife" and action != "curse":
        draw_lamp(p, hx + 18, hy - 8, 0.55, t, 1.0)
    elif cid == "surya":
        # Golden lotus scepter
        p.l(hx, hy + 20, hx, hy - 95, m, 6.0)
        p.e(hx, hy - 102, 16, 12, "ff80ab", I, 1.6)
        p.glow(hx, hy - 102, 36, "ffd86b", 0.6)

    p.e(hx, hy, 11.5, 11.5, f, I, 1.5)
    p.pop()
    p.pop()


def draw_trishula(p: Pen, x, y, deg, s, t, glow=0.6):
    p.push(x, y, s, deg)
    p.glow(0, -170, 82, "ffdd77", 0.45 * glow)
    p.l(0, 120, 0, -180, I, 11.0)
    p.l(0, 120, 0, -180, G, 6.5)
    p.p("M-42 -192 Q-46 -138 0 -132 Q46 -138 42 -192 Q26 -152 0 -146 Q-26 -152 -42 -192Z", G, I, 2.0)
    p.poly([(-10, -148), (0, -236), (10, -148)], Y, I, 2.0)
    # Damaru drum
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
    p.push(x, y, s, deg)
    p.l(0, 38, 0, -152, I, 13.0)
    p.l(0, 38, 0, -152, G, 8.0)
    p.e(0, -172, 30, 38, G, I, 2.5)
    p.e(0, -172, 16, 28, "ffe282", D, 1.2)
    p.jewel(0, -172, 10, R)
    p.glow(0, -172, 65, "ffbe3b", 0.45 * glow)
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
    # Ornate pedestal
    p.box(-110, -28, 220, 28, "5e4034", I, 2.5)
    p.box(-94, -52, 188, 26, "75513e", I, 2.2)
    p.l(-108, -28, 108, -28, G, 2.5)
    p.l(-92, -52, 92, -52, G, 2.5)
    for k in range(-3, 4):
        p.e(k * 24, -39, 5, 5, G, I, 1.0)
    # Dark granite idol slab
    p.glow(0, -170, 195, "7c88d8", 0.24 + 0.12 * eye_glow)
    p.p("M-64 -52 Q-68 -245 0 -286 Q68 -245 64 -52 Z", "222230", I, 3.0)
    p.p("M-46 -58 Q-48 -225 0 -260 Q48 -225 46 -58 Z", "2e2e40", "45455f", 1.5)
    # Carved serene fierce eyes on stone
    p.p("M-38 -195 Q-20 -208 -6 -195 Q-20 -184 -38 -195Z", Y, I, 1.5, eye_glow)
    p.p("M6 -195 Q20 -208 38 -195 Q20 -184 6 -195Z", Y, I, 1.5, eye_glow)
    p.e(-22, -195, 4.5, 4.5, "ffcf40" if eye_glow > 0.4 else I, a=eye_glow)
    p.e(22, -195, 4.5, 4.5, "ffcf40" if eye_glow > 0.4 else I, a=eye_glow)
    p.glow(-22, -195, 22, "ffbe3b", 0.45 * eye_glow)
    p.glow(22, -195, 22, "ffbe3b", 0.45 * eye_glow)
    # Tilak & marigold garland
    p.l(0, -238, 0, -214, "ffcf40", 3.2)
    for j in range(11):
        ang = pi * (0.12 + 0.76 * j / 10.0)
        p.e(52 * cos(ang), -150 + 52 * sin(ang), 9, 9, "f59e0b" if j % 2 == 0 else "d94e1f", I, 1.2)
    # Animated glistening sesame oil stream
    if oil_flow > 0.02:
        phase = t * 4.0
        for sx in (-12, 0, 14):
            pts = [(sx + 5 * sin(phase + i * 0.6), -260 + i * 19) for i in range(12)]
            for i in range(len(pts) - 1):
                p.l(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], "ffbe33", 4.5 * oil_flow, 0.72)
        p.glow(0, -278, 36, "ffcf40", 0.55 * oil_flow)
    # Glowing brass diya directly in front
    draw_lamp(p, 0, -78, 0.9, t, 1.0)
    p.pop()


def draw_crow(p: Pen, x, y, s, t, wing_speed=6.0, facing=1):
    flap = sin(t * wing_speed)
    p.push(x, y, s * facing, 4.0 * sin(t * 2.5), s)
    # Back wing
    p.push(-10, -8, 1.0, -34 + flap * 32)
    p.p("M0 0 Q-56 -54 -116 -24 Q-82 8 -14 14 Z", "1e1e2e", I, 2.0)
    p.pop()
    # Tail feathers
    p.p("M-42 6 L-112 -4 L-108 12 L-118 22 L-40 18 Z", "1b1a29", I, 2.0)
    # Body
    p.e(0, 4, 48, 22, "232336", I, 2.2)
    p.e(8, -2, 34, 12, "363854", None, a=0.55)
    # Front flapping wing
    p.push(2, -4, 1.0, 26 - flap * 42)
    p.p("M0 0 Q-48 -68 -126 -38 Q-92 -2 -18 14 Z", "2b2c44", I, 2.2)
    for k in range(4):
        p.l(-24 - k * 20, -18 - k * 4, -54 - k * 18, 6 - k * 2, "52587c", 1.5, 0.6)
    p.pop()
    # Head, eye & beak
    p.e(42, -14, 18, 15, "232336", I, 2.0)
    p.poly([(56, -18), (86, -10), (58, -4)], "6a6d85", I, 1.6)
    p.e(46, -17, 3.8, 3.8, "ffcf40")
    p.e(47, -17, 1.7, 1.7, I)
    p.pop()


def draw_horse(p: Pen, x, y, s, t, coat="3c261f", mane="1e1214", gallop=1.0, facing=1, smoke_out=0.0):
    alpha = max(0.0, 1.0 - smoke_out)
    if alpha <= 0.02:
        return
    phase = t * (8.5 if gallop > 0.2 else 1.5)
    p.push(x, y, s * facing, -4.0 * sin(phase) * gallop, s)
    p.e(0, 108, 86, 12, I, a=0.35 * alpha)
    # Back legs
    for i, off in enumerate((0.0, 0.48)):
        a = sin(phase + off * 2 * pi) * 32 * gallop
        p.push(-46, 36, 1.0, a)
        p.l(0, 0, -8, 42, coat, 14, alpha)
        p.l(-8, 42, 4, 78, coat, 10, alpha)
        p.l(4, 74, 10, 80, I, 8, alpha)
        p.pop()
    # Flowing tail
    tw = 14 * sin(t * 6.0)
    p.p(f"M-66 -4 Q-108 {-6+tw} -124 {34+tw} Q-92 {26+tw} -66 10 Z", mane, I, 1.6, alpha)
    # Body
    p.e(0, 12, 74, 30, coat, I, 2.2, alpha)
    # Front legs
    for i, off in enumerate((0.22, 0.72)):
        a = sin(phase + off * 2 * pi) * 38 * gallop
        p.push(48, 34, 1.0, a)
        p.l(0, 0, 14, 42, coat, 14, alpha)
        p.l(14, 42, 2, 78, coat, 10, alpha)
        p.l(2, 74, 10, 80, I, 8, alpha)
        p.pop()
    # Neck & head
    p.push(52, -8, 1.0, -8 + 6 * sin(phase) * gallop)
    p.poly([(-18, 12), (10, -56), (38, -48), (18, 22)], coat, I, 2.2, alpha)
    p.poly([(6, -54), (48, -42), (56, -24), (24, -18), (6, -38)], coat, I, 2.0, alpha)
    p.p("M6 -54 Q-16 -28 -26 -2 Q-12 6 0 -22 Z", mane, I, 1.4, alpha)
    p.poly([(14, -54), (10, -72), (24, -56)], coat, I, 1.4, alpha)
    p.e(28, -42, 3.2, 2.8, Y, I, 0.6, alpha)
    p.pop()
    p.pop()


def draw_surya_chariot(p: Pen, cx, cy, s, t, surya_meta: dict):
    p.push(cx, cy + 12 * sin(t * 1.8), s)
    # Golden celestial speed aura
    p.glow(0, -40, 440, "ffaa22", 0.36)
    # 7 staggered galloping solar horses pulling right
    coats = ["f2d6a2", "e8b068", "d97b38", "f4e2c1", "c95f2c", "f0c378", "e59348"]
    for idx in range(6, -1, -1):
        hx = 185 + idx * 46
        hy = 34 - idx * 14 + 8 * sin(t * 4.5 + idx)
        draw_horse(p, hx, hy, 0.72 + (6 - idx) * 0.03, t + idx * 0.22, coat=coats[idx], mane="fff1a8", gallop=1.0, facing=1)
        # Golden reins
        p.l(-45, -18, hx + 46, hy - 26, "ffd55a", 1.8, 0.65)
    # Chariot body & Surya standing tall inside
    draw_actor(p, "surya", surya_meta, -70, 56, t, scale=0.82, facing=1, action="hold", expr="calm", weapon_glow=0.8)
    p.p("M-185 38 L-160 -42 L48 -42 L74 38 Z", "c93824", I, 3.0)
    p.box(-192, 32, 276, 16, G, I, 2.2)
    p.p("M-160 -42 Q-56 -88 48 -42", None, G, 5.0)
    for k in range(-4, 5):
        p.jewel(-56 + k * 24, -4, 6, Y if k % 2 == 0 else R)
    # Giant rotating 12-spoke solar wheel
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
    p.push(x, y, s)
    # Stone mortar base
    p.p("M-74 20 L-58 -92 L58 -92 L74 20 Z", "544a4c", I, 3.0)
    p.box(-68, -98, 136, 16, "736360", I, 2.2)
    p.e(0, -94, 48, 12, "d99b26", I, 1.6)
    # Central pestle angled inside mortar
    px_top = 42 * cos(turn_angle)
    p.l(0, -82, px_top, -210, I, 22.0)
    p.l(0, -82, px_top, -210, "7a4b2a", 15.0)
    # Horizontal rotating wooden beam
    bx = 225 * cos(turn_angle)
    p.l(-bx * 0.25, -172, bx, -124, I, 20.0)
    p.l(-bx * 0.25, -172, bx, -124, "8f5a30", 13.0)
    # Dripping golden oil into vessel
    p.l(64, -22, 64, 16, "ffbe33", 4.5, 0.85)
    p.p("M44 16 Q64 42 84 16 L80 0 L48 0 Z", "99522a", I, 2.0)
    p.pop()


def draw_saturn(p: Pen, x, y, r, t, glow=1.0):
    p.push(x, y, 1.0, -18.0)
    p.glow(0, 0, r * 2.8, "ffcf66", 0.34 * glow)
    # Back half of rings
    p.c.save()
    p.c.clipRect(sk.Rect.MakeLTRB(-r * 3.0, -r * 3.0, r * 3.0, 0.0))
    for rx, ry, w, c, al in [
        (r * 2.35, r * 0.62, r * 0.26, "d9b26f", 0.78),
        (r * 1.92, r * 0.51, r * 0.14, "fff0b3", 0.70),
        (r * 1.58, r * 0.42, r * 0.18, "9e794c", 0.60),
    ]:
        p.c.drawOval(sk.Rect.MakeLTRB(-rx, -ry, rx, ry), paint(c, w, al))
    p.pop()
    # Planet sphere with golden bands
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
    # Front half of rings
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
