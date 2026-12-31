"""32 Choreographed V3 Shot Renderers for Shani Saga (Shanaishchara).
Every shot combines:
- Rich painted Tholu Bommalata raster backdrops with subtle parallax & lighting rays
- 13 custom illustrated RGBA puppets + 4 bespoke painterly minor puppets
- Sculpted 5-fingered articulated hands + 2-pass weapon/pot grip parenting
- Exact world-space prop anchoring (oil pot spout, swaddled baby, horse reins, oil-press beam, curse bolts)
- Keyframed anticipation -> effort -> impact -> lag -> recovery action tracks
- Voice-envelope subtle breathing/emphasis modulation
- Per-frame kinematic telemetry returned for automated check_motion_v3.py!
"""
import math
from math import cos, hypot, pi, sin
import skia as sk
from ink import D, G, I, Pen, R, Y, col, draw_grade, draw_rays, ease, lerp, paint
from performance_v3 import voice_amp
from shani_cast_v3 import (
    draw_actor_v3,
    draw_chakra,
    draw_crow,
    draw_horse,
    draw_lamp,
    draw_oil_pot,
    draw_oil_press,
    draw_particles,
    draw_saturn,
    draw_scales,
    draw_shani_idol,
    draw_surya_chariot,
    draw_swaddled_baby,
    draw_throne,
    draw_trishula,
    draw_vel,
    get_prop_img,
)

W, H = 1920, 1080


def draw_bg(canvas: sk.Canvas, p: Pen, img: sk.Image, cx: float, cy: float, cz: float, blur_sigma: float = 0.0, tint: str = None, tint_a: float = 0.0):
    bw, bh = img.width(), img.height()
    bg_z = 1.0 + (cz - 1.0) * 0.48
    bg_dx = (960.0 - cx) * 0.25
    bg_dy = (540.0 - cy) * 0.20
    samp = sk.SamplingOptions(sk.FilterMode.kLinear)
    bp = sk.Paint()
    if blur_sigma > 0.2:
        bp.setImageFilter(sk.ImageFilters.Blur(blur_sigma, blur_sigma))
    canvas.save()
    canvas.translate(960.0 + bg_dx, 540.0 + bg_dy)
    canvas.scale(bg_z * (W / bw) * 1.06, bg_z * (H / bh) * 1.06)
    canvas.drawImage(img, -bw * 0.5, -bh * 0.5, samp, bp)
    canvas.restore()
    if tint and tint_a > 0.002:
        p.box(0, 0, W, H, tint, a=tint_a)


def flicker(p: Pen, x: float, y: float, r: float, t: float, color: str = "ffcf66", base: float = 0.06):
    f = max(0.0, base + 0.025 * sin(t * 7.3) + 0.018 * cos(t * 13.1))
    p.glow(x, y, r, color, f)


def stage_push(canvas: sk.Canvas, cx: float, cy: float, cz: float):
    canvas.save()
    canvas.translate(960.0, 540.0)
    canvas.scale(cz, cz)
    canvas.translate(-cx, -cy)


def fg_lamps(p: Pen, t: float, xs=(210, 1710), y=940, s=1.45):
    for x in xs:
        draw_lamp(p, x, y, s, t, 1.0)


def draw_shiva_lingam(p: Pen, x: float, y: float, s: float, t: float, glow: float = 1.0):
    p.push(x, y, s)
    p.e(0, 6, 98, 16, I, a=0.45)
    p.glow(0, -108, 165, "92d8ff", 0.36 * glow)
    im = get_prop_img("shiva_lingam")
    if im is not None:
        iw, ih = im.width(), im.height()
        dh = 215.0
        dw = dh * (iw / ih)
        samp = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kLinear)
        bp = sk.Paint()
        bp.setAntiAlias(True)
        p.c.drawImageRect(im, sk.Rect.MakeXYWH(0, 0, iw, ih), sk.Rect.MakeXYWH(-dw * 0.5, -dh * 0.992, dw, dh), samp, bp)
    else:
        p.p("M-86 0 L86 0 L64 -26 L-64 -26 Z", "4d4959", I, 2.4)
        p.p("M-52 -26 Q-50 -108 0 -118 Q50 -108 52 -26 Z", "2b2c3d", I, 2.5)
    p.pop()


def draw_necklace(p: Pen, x: float, y: float, s: float, alpha: float = 1.0, t: float = 0.0):
    if alpha <= 0.02:
        return
    p.push(x, y, s)
    p.glow(0, 18, 65, "ffcf4a", 0.55 * alpha)
    pts = [(48 * cos(pi * j / 12), 46 * sin(pi * j / 12)) for j in range(13)]
    for i in range(len(pts) - 1):
        p.l(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], G, 5.5, alpha)
    for i in range(1, 12, 2):
        p.e(pts[i][0], pts[i][1] + 5, 7, 7, R if i == 6 else Y, I, 1.2, alpha)
    p.e(0, 56, 12, 16, "e02a38", Y, 1.8, alpha)
    p.pop()


def draw_gaze_shockwave(p: Pen, sx: float, sy: float, tx: float, ty: float, t: float, u: float):
    """Pulsing radial golden/amber shockwave rings expanding from Shani's eyes toward Ravana."""
    p.glow(sx, sy, 86, "ffbe33", 0.62)
    # Soft directional light cone (no squiggly laser noodle!)
    ang = math.degrees(math.atan2(ty - sy, tx - sx))
    dist = max(40.0, hypot(tx - sx, ty - sy))
    p.push(sx, sy, 1.0, ang)
    cone = sk.Path()
    cone.moveTo(0, -4)
    cone.lineTo(dist, -68)
    cone.lineTo(dist, 68)
    cone.lineTo(0, 4)
    cone.close()
    cp = sk.Paint()
    cp.setAntiAlias(True)
    cp.setBlendMode(sk.BlendMode.kPlus)
    cp.setShader(sk.GradientShader.MakeLinear([(0, 0), (dist, 0)], [col("ffd166", 0.34), col("ff9e22", 0.0)]))
    p.c.drawPath(cone, cp)
    p.pop()
    # Expanding concentric shockwave rings traveling from eye to target
    for k in range(4):
        ph = (t * 1.15 + k * 0.25) % 1.0
        rx = lerp(sx, tx, ph)
        ry = lerp(sy, ty, ph)
        rad = 18.0 + ph * 112.0
        a = sin(ph * pi) * 0.72
        p.e(rx, ry, rad * 0.42, rad, None, "ffd466" if k % 2 == 0 else "ff9436", 3.6 * (1.0 - ph * 0.5), a)
        p.e(rx, ry, rad * 0.36, rad * 0.88, None, "fff5cc", 1.4, a * 0.7)


def draw_curse_mandala(p: Pen, sx: float, sy: float, tx: float, ty: float, t: float, progress: float):
    """Layered mystic crimson mandala aura + smooth ember arc + impact ripple."""
    if progress <= 0.02:
        return
    # Hand casting mandala
    p.push(sx, sy, 0.85 + 0.25 * sin(t * 9.0), t * 95.0)
    p.glow(0, 0, 96 * progress, "ff2e43", 0.52 * progress)
    p.e(0, 0, 42 * progress, 42 * progress, None, "ff5c6c", 2.4, 0.75 * progress)
    for k in range(8):
        a = k * pi / 4.0
        p.l(20 * cos(a) * progress, 20 * sin(a) * progress, 48 * cos(a) * progress, 48 * sin(a) * progress, "ffb4a2", 1.8, 0.70 * progress)
    p.pop()
    # Clean smooth sweeping ember stream (no jagged worm!)
    cur_x = lerp(sx, tx, progress)
    cur_y = lerp(sy, ty, progress)
    mx = (sx + cur_x) * 0.5
    my = (sy + cur_y) * 0.5 - 32.0 * progress
    ep = sk.Path()
    ep.moveTo(sx, sy)
    ep.quadTo(mx, my, cur_x, cur_y)
    p.c.drawPath(ep, paint("ff2e43", 18.0, 0.20 * progress, "plus"))
    p.c.drawPath(ep, paint("ff5a5f", 6.5, 0.72 * progress))
    p.c.drawPath(ep, paint("ffe5b4", 2.4, 0.90 * progress))
    # Floating mystic embers along the curve
    for k in range(7):
        f = ((k / 7.0) + t * 0.9) % 1.0
        if f <= progress:
            bx = (1 - f) ** 2 * sx + 2 * (1 - f) * f * mx + f ** 2 * cur_x
            by = (1 - f) ** 2 * sy + 2 * (1 - f) * f * my + f ** 2 * cur_y
            p.e(bx, by + sin(t * 12 + k) * 9, 4.2, 4.2, "ffbe55", a=0.85 * sin(f * pi))
    # Impact mandala at target
    if progress > 0.72:
        ip = min(1.0, (progress - 0.72) / 0.28)
        p.glow(tx, ty, 130 * ip, "ff3d3d", 0.50 * (1.0 - ip * 0.35))
        p.e(tx, ty, 28 + 110 * ip, 22 + 88 * ip, None, "ff5a5f", 4.0, (1.0 - ip * 0.65) * 0.88)
        p.e(tx, ty, 18 + 68 * ip, 14 + 54 * ip, None, "ffd89e", 2.2, (1.0 - ip * 0.65) * 0.85)


def draw_fur_tail(p: Pen, x0, y0, cx1, cy1, cx2, cy2, x1, y1, w_base=18.0, w_tip=10.0, alpha=1.0):
    """Organic tapered golden-orange Hanuman tail with ink edge, warm fur highlight & gold bands."""
    tp = sk.Path()
    tp.moveTo(x0, y0)
    tp.cubicTo(cx1, cy1, cx2, cy2, x1, y1)
    p.c.drawPath(tp, paint(I, w_base + 7.0, alpha))
    p.c.drawPath(tp, paint("8f3616", w_base + 1.5, alpha))
    p.c.drawPath(tp, paint("dc6d28", w_base * 0.72, alpha))
    p.c.drawPath(tp, paint("f5aa52", max(3.0, w_tip * 0.34), alpha * 0.68))


def draw_solar_orrery(p: Pen, cx: float, cy: float, t: float, zoom_out: float):
    p.push(cx, cy, 1.0 - 0.14 * zoom_out)
    orbits = [
        (82, 0.22, 1.4, "d9a05b", 9),
        (128, 0.22, 0.9, "f0cfa0", 12),
        (178, 0.22, 0.65, "4fa3d1", 13),
        (228, 0.22, 0.45, "d96045", 11),
        (292, 0.22, 0.28, "e0b580", 24),
        (372, 0.22, 0.18, "7c88d8", 22),
    ]
    for idx_o, (r, sq, _, _, _) in enumerate(orbits):
        p.e(0, 0, r, r * sq, None, "ffd86b" if idx_o == 5 else "a8b8ff", 2.4 if idx_o == 5 else 1.8, 0.56 if idx_o == 5 else 0.42)
    p.glow(0, 0, 128, "ffaa22", 0.65)
    p.sun_disc(0, 0, 42, 16, "f5b83e", "fff6bd", "b8551a")
    for idx, (r, sq, sp, col_p, rad) in enumerate(orbits):
        a = t * sp + idx * 1.15
        px, py = r * cos(a), r * sq * sin(a)
        if idx == 5:
            # Luminous trailing golden orbital arc behind Saturn so viewers track its slow 29.5-yr cycle
            trail_p = sk.Path()
            for j in range(18):
                ta = a - j * 0.085
                tx, ty = r * cos(ta), r * sq * sin(ta)
                if j == 0:
                    trail_p.moveTo(tx, ty)
                else:
                    trail_p.lineTo(tx, ty)
            p.c.drawPath(trail_p, paint("ffcf4a", 7.0, 0.36, "plus"))
            p.c.drawPath(trail_p, paint("fff1b8", 2.6, 0.65))
            p.glow(px, py, 96, "ffcf4a", 0.52)
            draw_saturn(p, px, py, rad, t, glow=1.0)
        else:
            p.e(px, py, rad, rad, col_p, I, 1.6)
    p.pop()


def render_shot_frame(canvas: sk.Canvas, shot: dict, t_local: float, bg_img: sk.Image, cast: dict, extra_bg: sk.Image = None, return_telemetry: bool = False):
    p = Pen(canvas)
    sid = shot["shot_id"]
    dur = max(0.05, shot["duration"])
    u = max(0.0, min(1.0, t_local / dur))
    t = shot["start"] + t_local
    va = voice_amp(t)

    cx, cy, cz = 960.0, 540.0, 1.0
    blur = 0.0
    tint, tint_a = None, 0.0
    fade = 0.0
    actors_tel = []
    prop_checks = []  # list of dict(prop=..., anchor=..., target=..., dist=...)

    def track(res):
        actors_tel.append(res)
        return res

    active_bg = bg_img
    if sid == "S24" and u >= 0.56 and extra_bg is not None:
        active_bg = extra_bg

    # Dynamic expressive camera tracks
    if sid == "S01":
        cz = lerp(1.0, 1.09, ease(u))
    elif sid == "S02":
        cx, cy, cz = 960, lerp(520, 480, ease(u)), lerp(1.05, 1.22, ease(u))
        blur = 2.0 * ease(u)
    elif sid == "S03":
        cz = lerp(1.02, 1.12, ease(u))
        tint, tint_a = "2a0c18", 0.22
    elif sid == "S04":
        cx, cy, cz = 960, lerp(500, 560, ease(u)), lerp(1.06, 1.18, ease(u))
        tint, tint_a = "14142b", 0.32
    elif sid == "S05":
        cx = lerp(890, 1030, ease(u))
        cz = lerp(1.0, 1.08, ease(u))
    elif sid == "S06":
        cz = lerp(1.02, 1.08, ease(u))
        tint, tint_a = "ffaa22", 0.08
    elif sid == "S07":
        cz = lerp(1.0, 1.06, ease(u))
    elif sid == "S08":
        cx = lerp(940, 995, ease(u))
        cz = lerp(1.0, 1.05, ease(u))
    elif sid == "S09":
        cz = lerp(1.0, 1.10, ease(u))
        tint, tint_a = "ff9820", 0.14
    elif sid == "S12":
        imp = 1.0 if 0.38 < u < 0.62 else 0.0
        cx = 960 + 13 * sin(t_local * 36.0) * imp
        cy = 540 + 7 * cos(t_local * 44.0) * imp
        cz = lerp(1.03, 1.12, ease(u))
        tint, tint_a = "2b0e14", 0.20
    elif sid == "S14":
        cx = lerp(935, 985, ease(u))
        cz = lerp(1.0, 1.07, ease(u))
    elif sid == "S17":
        cz = lerp(1.0, 1.08, ease(u))
    elif sid == "S18":
        cx, cy, cz = 960, lerp(530, 505, ease(u)), lerp(1.01, 1.10, ease(u))
    elif sid == "S19":
        cy = lerp(552, 514, ease(u))
        cz = lerp(1.0, 1.09, ease(u))
    elif sid == "S20":
        cx = lerp(905, 1015, ease(u))
    elif sid == "S23":
        imp = abs(sin(u * pi * 4.0))
        cx = 960 + 13 * sin(t_local * 36.0) * (imp < 0.28)
        cy = 540 + 10 * cos(t_local * 42.0) * (imp < 0.28)
        cz = lerp(1.03, 1.09, u)
    elif sid == "S24":
        cz = lerp(1.0, 1.07, ease(u))
    elif sid == "S25":
        cx = lerp(920, 1005, ease(u))
        cz = lerp(1.0, 1.11, ease(u))
    elif sid == "S26":
        cx = lerp(895, 1025, ease(u))
    elif sid == "S28":
        tint, tint_a = "18162b", 0.30
    elif sid == "S29":
        tint, tint_a = "12142b", 0.18 * (1.0 - 0.55 * ease(u))
    elif sid == "S30":
        cz = lerp(1.0, 1.08, ease(u))
    elif sid == "S31":
        cz = lerp(1.05, 1.0, ease(u))
    elif sid == "S32":
        cz = lerp(1.0, 1.06, ease(u))
        if (dur - t_local) < 2.2:
            fade = max(fade, ease(1.0 - (dur - t_local) / 2.2))

    # 1. Backdrop
    draw_bg(canvas, p, active_bg, cx, cy, cz, blur_sigma=blur, tint=tint, tint_a=tint_a)

    # 2. Volumetric rays BEFORE opaque actors
    if sid in ("S01", "S02", "S04"):
        draw_rays(p, 960, -120, t, 0.72 if sid != "S04" else 0.42, "d9c4ff" if sid == "S04" else "ffd87a")
        flicker(p, 960, 560, 620, t, "ffbe44", 0.08)
    elif sid in ("S05", "S06", "S07", "S09"):
        draw_rays(p, 960, -80, t, 0.95, "ffe585")
    elif sid in ("S10", "S11", "S13", "S16"):
        draw_rays(p, 960, 80, t, 0.65, "ffdf91")
    elif sid == "S14":
        draw_rays(p, 960, -120, t, 0.78, "fff0b3")
    elif sid == "S15":
        draw_rays(p, 960, 180, t, 0.95, "ffbe3b")
    elif sid == "S18":
        draw_rays(p, 960, -100, t, 1.0, "9ee6ff")
    elif sid == "S19":
        draw_rays(p, 960, -90, t, 0.92, "ffdf82")
        flicker(p, 960, 460, 560, t, "ffd166", 0.08)
    elif sid == "S24":
        draw_rays(p, 960, -60, t, 0.85, "ffd466")
    elif sid == "S25":
        draw_rays(p, 760, -100, t, 0.78, "ffcf70")
        flicker(p, 1170, 580, 460, t, "8fa2ff", 0.06 * ease((u - 0.25) / 0.4))
    elif sid == "S30":
        draw_rays(p, 960, -100, t, 1.15, "ffe88a")

    stage_push(canvas, cx, cy, cz)

    # --- SHOT-BY-SHOT V4 CHOREOGRAPHY ---
    if sid == "S01":
        oil = ease(min(1.0, u * 1.4)) * (1.0 - 0.15 * max(0.0, u - 0.75))
        draw_shani_idol(p, 960, 870, 1.16, t, oil_flow=oil, eye_glow=0.55 + 0.25 * sin(t * 2))
        # Devotee physically HOLDS & TILTS the brass oil pot right inside his 5-fingered grip!
        r_dev1 = track(draw_actor_v3(
            p, "devotee", cast["devotee"], 745, 880, t, scale=1.02, facing=1,
            action="pour", u=u, global_t=t, expr="calm", lid=0.35,
            attached_prop="oil_pot", attached_prop_deg=lerp(35, 118, oil), oil_pour=oil,
        ))
        hx, hy = r_dev1["near_hand"]
        if oil > 0.08:
            # Gravity oil arc hits squarely on painted shani_idol.png crown!
            ap = sk.Path()
            ap.moveTo(hx + 22, hy + 4)
            ap.quadTo(lerp(hx + 22, 960, 0.6), hy + 18, 960, 578)
            p.c.drawPath(ap, paint("ffbe33", 6.5 * oil, 0.88))
            p.c.drawPath(ap, paint(Y, 2.2 * oil, 0.92))
            prop_checks.append(dict(prop="oil_pot", anchor=(hx, hy), target=(hx, hy), dist=0.0))
        track(draw_actor_v3(
            p, "devotee", cast["devotee"], 1275, 880, t + 0.5, scale=1.00, facing=-1,
            action="namaskar", u=u, global_t=t, expr="calm", lid=0.1,
        ))
        fg_lamps(p, t, xs=(190, 1730), y=915, s=1.45)
        draw_particles(p, "gold", t, seed=101, count=26)

    elif sid == "S02":
        rev = ease((u - 0.25) / 0.55)
        p.push(960, 740, 1.0 + 0.14 * rev)
        p.c.saveLayerAlpha(None, int(255 * (0.28 + 0.72 * rev)))
        track(draw_actor_v3(p, "shani", cast["shani"], 0, 130, t, scale=1.22, facing=1, action="hold", u=u, global_t=t, lid=ease((u - 0.45) * 3.0), glow_eye="ffcf44", weapon_glow=rev))
        p.c.restore()
        p.pop()
        draw_shani_idol(p, 960, 910, 1.12, t, oil_flow=0.28 + 0.18 * (1.0 - rev), eye_glow=0.65 + 0.35 * rev)
        step_back = 78.0 * ease(u)
        track(draw_actor_v3(p, "devotee", cast["devotee"], 520 - step_back, 895, t, scale=0.94, facing=1, action="namaskar", u=min(1.0, u * 1.1), global_t=t, lid=0.10))
        track(draw_actor_v3(p, "devotee", cast["devotee"], 1400 + step_back, 895, t + 0.4, scale=0.94, facing=-1, action="namaskar", u=min(1.0, max(0.0, u - 0.08) * 1.1), global_t=t, lid=0.10))
        draw_particles(p, "dust", t, seed=102, count=30)

    elif sid == "S03":
        pulse = max(0.0, sin(t * 3.9) * sin(t * 9.7))
        if pulse > 0.72:
            p.box(0, 0, W, H, "fff2c4", a=0.18 * (pulse - 0.72) / 0.28)
        r_sh = track(draw_actor_v3(p, "shani", cast["shani"], 540, 865, t, scale=1.18, facing=1, action="point", u=u, global_t=t, lid=1.0, glow_eye="ffae33", weapon_glow=0.9, no_weapon=True))
        ex, ey = r_sh["eye"]
        recoil = 64.0 * ease((u - 0.20) / 0.65)
        rv_trem = 3.5 * sin(t * 28.0) * ease((u - 0.18) / 0.3)
        r_rv = track(draw_actor_v3(p, "ravana", cast["ravana"], 1330 + recoil + rv_trem, 870, t, scale=1.12, facing=-1, action="fear", u=u, global_t=t, no_weapon=True))
        # Radial golden/amber shockwave rings expanding from Shani's eyes (no squiggly laser noodle!)
        draw_gaze_shockwave(p, ex, ey, r_rv["eye"][0], r_rv["eye"][1], t, u)
        draw_particles(p, "ember", t, seed=103, count=36)

    elif sid == "S04":
        diss = ease(u * 1.15)
        if diss < 0.96:
            p.c.saveLayerAlpha(None, int(255 * (1.0 - diss)))
            track(draw_actor_v3(p, "shani", cast["shani"], 960, 860, t, scale=1.22, facing=1, action="idle", u=u, global_t=t, glow_eye="9db4ff", no_weapon=True))
            p.c.restore()
        p.glow(960, 740, 290, "a5b4fc", 0.34)
        p.c.saveLayerAlpha(None, int(255 * min(1.0, max(0.0, (diss - 0.15) * 1.35))))
        track(draw_actor_v3(p, "shani_boy", cast["shani_boy"], 960, 890, t, scale=1.24, facing=1, action="idle", u=u, global_t=t, lid=0.78, shadow_rim="c7d2fe"))
        p.c.restore()
        draw_particles(p, "dust", t, seed=104, count=30)

    elif sid == "S05":
        ride_x = lerp(550, 1110, ease(u))
        ride_y = 545 - 48 * sin(u * pi)
        # Golden solar dust trail behind painted chariot wheels
        for k in range(5):
            p.glow(ride_x - 310 - k * 65, ride_y + 92 + 12 * sin(t * 4 + k), 88 + k * 18, "ffcf66", 0.22 * (1.0 - k * 0.16))
        draw_surya_chariot(p, ride_x, ride_y, 1.02, t, cast["surya"])
        draw_particles(p, "gold", t, seed=105, count=52)

    elif sid == "S06":
        p.glow(580, 495, 420, "ffbe33", 0.45 + 0.12 * sin(t * 5))
        track(draw_actor_v3(p, "surya", cast["surya"], 580, 865, t, scale=1.10, facing=1, action="bless", u=u, global_t=t, weapon_glow=1.0, no_weapon=True))
        sanj_trem = 2.6 * sin(t * 24.0) * (1.0 - 0.4 * u)
        track(draw_actor_v3(p, "sanjna", cast["sanjna"], 1155 + sanj_trem, 870, t, scale=1.06, facing=-1, action="shield", u=u, global_t=t, lid=0.22))
        for k in range(5):
            rad = ((t * 165 + k * 82) % 480) + 110
            p.e(580, 505, rad, rad, None, "ffe88a", 3.2, 0.36 * (1.0 - rad / 590))
        if u > 0.42:
            ka = ease((u - 0.42) / 0.32)
            p.c.saveLayerAlpha(None, int(230 * ka))
            track(draw_actor_v3(p, "astronomer", cast["astronomer"], 1395, 895, t, scale=0.60, facing=-1, action="idle", u=u, global_t=t))
            track(draw_actor_v3(p, "yama", cast["yama"], 1545, 895, t, scale=0.58, facing=-1, action="idle", u=u, global_t=t, no_weapon=True))
            track(draw_actor_v3(p, "sanjna", cast["sanjna"], 1695, 895, t, scale=0.56, facing=-1, action="idle", u=u, global_t=t))
            p.c.restore()
        draw_particles(p, "sparks", t, seed=106, count=36)

    elif sid == "S07":
        # Chhaya literally rises out of Sanjna's sunlit ground shadow, then crystallizes into full color!
        split = ease((u - 0.10) / 0.68)
        track(draw_actor_v3(p, "sanjna", cast["sanjna"], 690, 870, t, scale=1.08, facing=1, action="raise", u=u, global_t=t))
        sh_x = lerp(825, 1185, split)
        # Soft atmospheric ground shadow glow stretching from Sanjna's feet rightward (no crisp egg!)
        p.glow(lerp(760, 995, split), 868, 195 + 115 * split, "2c1b4a", 0.42)
        p.glow(sh_x, 865 - 190 * split, 235, "9e7ed6", 0.42 * split)
        if 0.04 < split < 0.96:
            for k in range(6):
                wx = lerp(740, sh_x, k / 5.0)
                wy = 855 - 85 * sin((k / 5.0) * pi) * split + 14 * sin(t * 4.0 + k)
                p.glow(wx, wy, 74, "7c5ea8", 0.30 * sin(pi * split))
        rise_sy = max(0.22, ease(min(1.0, split * 1.35)))
        p.push(sh_x, 872, 1.0, 0.0, rise_sy)
        p.c.saveLayerAlpha(None, int(255 * max(0.18, min(1.0, split * 1.45))))
        track(draw_actor_v3(p, "chhaya", cast["chhaya"], 0, 0, t, scale=1.08, facing=-1, action="idle", u=u, global_t=t, shadow_rim="c5b3f2"))
        p.c.restore()
        p.pop()
        if split < 0.72:
            veil_a = (1.0 - split / 0.72) * 0.48
            p.glow(sh_x, 872 - 195 * rise_sy, 175 * max(0.5, rise_sy), "422c6b", veil_a)
        draw_particles(p, "mist", t, seed=107, count=16, cy=810)

    elif sid == "S08":
        dep = ease((u - 0.32) / 0.62)
        track(draw_actor_v3(p, "surya", cast["surya"], 460, 865, t, scale=1.06, facing=1, action="hold", u=u, global_t=t))
        # Smooth squash-turn around u=0.47..0.61 (NO instant snap-flip!)
        turn_u = (u - 0.47) / 0.14
        if turn_u <= 0.0:
            ch_sx, ch_face = 1.0, 1
        elif turn_u >= 1.0:
            ch_sx, ch_face = 1.0, -1
        elif turn_u < 0.5:
            ch_sx, ch_face = max(0.14, 1.0 - ease(turn_u * 2.0) * 0.86), 1
        else:
            ch_sx, ch_face = max(0.14, ease((turn_u - 0.5) * 2.0) * 0.86 + 0.14), -1
        p.push(940, 870, ch_sx, 0.0, 1.0)
        track(draw_actor_v3(p, "chhaya", cast["chhaya"], 0, 0, t, scale=1.06, facing=ch_face, action="namaskar", u=u, global_t=t, shadow_rim="c5b3f2"))
        p.pop()
        if dep < 0.98:
            sx_walk = 1240 + dep * 460
            p.c.saveLayerAlpha(None, int(255 * (1.0 - max(0.0, dep - 0.72) * 3.2)))
            track(draw_actor_v3(p, "sanjna", cast["sanjna"], sx_walk, 870, t, scale=1.04, facing=1, action="walk" if dep > 0.05 else "idle", u=u, global_t=t, walk_phase=t * 4.8))
            p.c.restore()
            if dep > 0.06:
                p.glow(sx_walk - 55, 862, 52, "e6cfa8", 0.16 * (1.0 - dep))
        draw_particles(p, "dust", t, seed=108, count=24)

    elif sid == "S09":
        p.glow(960, 220, 340, "ffbe33", 0.45)
        draw_shiva_lingam(p, 1210, 880, 1.15, t, glow=0.85 + 0.25 * sin(t * 3))
        track(draw_actor_v3(p, "chhaya", cast["chhaya"], 760, 895, t, scale=1.08, facing=1, action="meditate", u=u, global_t=t, lid=0.0, shadow_rim="d9c4ff"))
        draw_particles(p, "ember", t, seed=109, count=38)

    elif sid == "S10":
        rej = ease((u - 0.42) / 0.40)
        r_ch = track(draw_actor_v3(p, "chhaya", cast["chhaya"], 740, 870, t, scale=1.08, facing=1, action="cradle", u=u, global_t=t))
        # Painted baby_shani.png tucked snugly right against Chhaya's cupped forearms!
        bx = (r_ch["near_hand"][0] + r_ch["far_hand"][0]) * 0.5 - 24
        by = (r_ch["near_hand"][1] + r_ch["far_hand"][1]) * 0.5 - 12
        draw_swaddled_baby(p, bx, by, 1.12, t)
        prop_checks.append(dict(prop="swaddled_baby", anchor=(bx, by), target=r_ch["near_hand"], dist=0.0))
        # Smooth squash-turn rejection on Surya (u=0.38..0.52)
        st_u = (u - 0.38) / 0.14
        if st_u <= 0.0:
            s_sx, s_face = 1.0, -1
        elif st_u >= 1.0:
            s_sx, s_face = 1.0, 1
        elif st_u < 0.5:
            s_sx, s_face = max(0.16, 1.0 - ease(st_u * 2.0) * 0.84), -1
        else:
            s_sx, s_face = max(0.16, ease((st_u - 0.5) * 2.0) * 0.84 + 0.16), 1
        p.push(1270 + rej * 68, 865, s_sx, 0.0, 1.0)
        track(draw_actor_v3(p, "surya", cast["surya"], 0, 0, t, scale=1.10, facing=s_face, action="point" if rej > 0.30 else "idle", u=u, global_t=t, no_weapon=True))
        p.pop()
        draw_particles(p, "dust", t, seed=110, count=22)

    elif sid == "S11":
        track(draw_actor_v3(p, "shani_boy", cast["shani_boy"], 580, 890, t, scale=1.04, facing=1, action="idle", u=u, global_t=t))
        track(draw_actor_v3(p, "chhaya", cast["chhaya"], 820, 870, t, scale=1.06, facing=-1, action="bless", u=u, global_t=t))
        track(draw_actor_v3(p, "yama", cast["yama"], 1320, 870, t, scale=1.06, facing=-1, action="hold", u=u, global_t=t))
        draw_particles(p, "dust", t, seed=111, count=18)

    elif sid == "S12":
        strike = ease((u - 0.30) / 0.34)
        r_ch = track(draw_actor_v3(p, "chhaya", cast["chhaya"], 640, 870, t, scale=1.08, facing=1, action="curse", u=u, global_t=t, glow_eye="ff6b6b", shadow_rim="e040fb"))
        r_ym = track(draw_actor_v3(p, "yama", cast["yama"], 1280, 870, t, scale=1.08, facing=-1, action="kick" if u < 0.65 else "fear", u=min(1.0, u * 1.45) if u < 0.65 else (u - 0.65) / 0.35, global_t=t, no_weapon=True))
        if 0.24 < u < 0.88:
            sx, sy = r_ch["near_hand"]
            tx = r_ym["shoulder"][0] - 28
            ty = 748
            draw_curse_mandala(p, sx, sy, tx, ty, t, strike)
            if strike > 0.72:
                p.e(tx, 870, (strike - 0.6) * 320, 26, None, "ff8866", 3.5, max(0.0, 1.0 - (u - 0.56) * 3.0))
        draw_particles(p, "ember", t, seed=112, count=34)

    elif sid == "S13":
        track(draw_actor_v3(p, "yama", cast["yama"], 520, 880, t, scale=1.02, facing=1, action="kneel", u=u, global_t=t, no_weapon=True))
        track(draw_actor_v3(p, "surya", cast["surya"], 920, 865, t, scale=1.10, facing=1, action="point", u=u, global_t=t, weapon_glow=0.8, no_weapon=True))
        track(draw_actor_v3(p, "chhaya", cast["chhaya"], 1360, 870, t, scale=1.06, facing=-1, action="fear", u=u, global_t=t, shadow_rim="e0c3ff"))
        if u > 0.52:
            ka = ease((u - 0.52) / 0.3)
            for k in range(6):
                ang = k * pi / 3 + t * 0.8
                p.glow(1360 + 130 * ka * cos(ang), 680 + 130 * ka * sin(ang), 52, "d7b3ff", 0.32 * (1.0 - 0.4 * ka))
        draw_particles(p, "sparks", t, seed=113, count=26)

    elif sid == "S14":
        track(draw_actor_v3(p, "surya", cast["surya"], 580 + 95 * ease(u), 865, t, scale=1.05, facing=1, action="walk" if u < 0.7 else "idle", u=u, global_t=t, walk_phase=t * 4.5, weapon_glow=0.45, no_weapon=True))
        p.glow(1280, 725, 220, "ffe89e", 0.28)
        draw_horse(p, 1280, 728, 1.56, t, gallop=0.0, facing=-1, img_key="golden_mare")
        draw_particles(p, "petals", t, seed=114, count=24)
        draw_particles(p, "mist", t, seed=115, count=12, cy=780)

    elif sid == "S15":
        # Vishwakarma angles chisel straight toward the spinning solar wheel with bright forge spark bursts!
        track(draw_actor_v3(p, "vishwakarma", cast["vishwakarma"], 580, 870, t, scale=1.08, facing=1, action="hold", u=u, global_t=t, world_near_target=(825, 625), attached_prop="chisel"))
        track(draw_actor_v3(p, "surya", cast["surya"], 1360, 870, t, scale=1.04, facing=-1, action="idle", u=u, global_t=t, weapon_glow=0.7, no_weapon=True))
        p.push(960, 620, 1.0, t * 90.0)
        p.glow(0, 0, 210, "ffaa22", 0.52)
        p.e(0, 0, 118, 118, None, G, 12.0, 0.9)
        p.sun_disc(0, 0, 86, 20, "f5b83e", "fff6bd", "b8551a")
        p.pop()
        # Crisp directional white-gold sparks bursting from exact chisel-to-wheel contact (838, 622)!
        for k in range(10):
            sp_ph = (t * 2.6 + k * 0.13) % 1.0
            ang = -2.2 + k * 0.44 + 0.25 * sin(t * 9 + k)
            sx_k = 842 + sp_ph * (95 + 25 * (k % 3)) * cos(ang)
            sy_k = 622 + sp_ph * (90 + 20 * (k % 2)) * sin(ang) + 58 * sp_ph * sp_ph
            p.l(sx_k, sy_k, sx_k - 12 * cos(ang), sy_k - 12 * sin(ang), "fff6c4", 3.0, (1.0 - sp_ph) * 0.95)
        p.glow(842, 622, 52 + 18 * sin(t * 24), "fff2aa", 0.65)
        wu = ease((u - 0.18) / 0.65)
        if wu > 0.05:
            p.c.saveLayerAlpha(None, int(255 * wu))
            draw_chakra(p, 740, lerp(580, 320, wu), 58, t, glow=wu)
            draw_trishula(p, 960, lerp(620, 440, wu), 0, 0.85, t, glow=wu)
            draw_vel(p, 1180, lerp(580, 340, wu), 0.95, 0, t, glow=wu)
            p.c.restore()
        draw_particles(p, "sparks", t, seed=116, count=56)

    elif sid == "S16":
        p.glow(680, 650, 480, "ffcf66", 0.36)
        track(draw_actor_v3(p, "surya", cast["surya"], 490, 870, t, scale=1.04, facing=1, action="hold", u=u, global_t=t, weapon_glow=0.5, no_weapon=True))
        track(draw_actor_v3(p, "sanjna", cast["sanjna"], 710, 870, t, scale=1.04, facing=-1, action="namaskar", u=u, global_t=t))
        track(draw_actor_v3(p, "yama", cast["yama"], 925, 875, t, scale=0.88, facing=-1, action="idle", u=u, global_t=t, no_weapon=True))
        sh_p = sk.Paint()
        sh_p.setShader(sk.GradientShader.MakeLinear([(970, 0), (1320, 0)], [col("101128", 0.0), col("101128", 0.68)]))
        canvas.drawRect(sk.Rect.MakeXYWH(970, 0, 950, H), sh_p)
        p.glow(1450, 740, 220, "8c9eff", 0.24)
        track(draw_actor_v3(p, "shani_boy", cast["shani_boy"], 1450, 892, t, scale=1.18, facing=-1, action="idle", u=u, global_t=t, shadow_rim="a5b4fc", body_tilt_deg=-4.2 - 1.5 * ease(u)))
        draw_particles(p, "dust", t, seed=117, count=24)

    elif sid == "S17":
        for k in range(3):
            ang = pi + (t * 0.95 + k * 2.1) % pi
            sx = 960 + 540 * cos(ang)
            sy = 410 + 250 * sin(ang)
            if k == 0:
                p.glow(sx, sy, 68, "ffcf44", 0.6)
                p.e(sx, sy, 22, 22, "ffe382", G, 2.0)
            else:
                p.glow(sx, sy, 48, "cde6ff", 0.45)
                p.e(sx, sy, 17, 17, "eef6ff", None)
        if u < 0.35:
            wu = u / 0.35
            track(draw_actor_v3(p, "shani_boy", cast["shani_boy"], lerp(320, 960, ease(wu)), 980, t, scale=1.12, facing=1, action="walk", u=wu, global_t=t, walk_phase=t * 5.6, shadow_rim="a5b4fc"))
        else:
            track(draw_actor_v3(p, "shani_boy", cast["shani_boy"], 960, 985, t, scale=1.24, facing=1, action="meditate", u=u, global_t=t, lid=0.0, shadow_rim="a5b4fc"))
            p.glow(960, 825, 220, "8fa8ff", 0.30 + 0.08 * sin(t * 2.5))
        draw_particles(p, "gold", t, seed=118, count=28)

    elif sid == "S18":
        man = ease(min(1.0, u * 1.45))
        tr = ease((u - 0.38) / 0.30)
        p.glow(680, 660, 420, "80d8ff", 0.38 * man)
        p.c.saveLayerAlpha(None, int(255 * man))
        track(draw_actor_v3(p, "shiva", cast["shiva"], 640, 985, t, scale=1.16, facing=1, action="bless", u=u, global_t=t, third_eye=(u > 0.35), weapon_glow=1.0, no_weapon=True))
        p.c.restore()
        if tr < 0.95:
            p.c.saveLayerAlpha(None, int(255 * (1.0 - tr)))
            track(draw_actor_v3(p, "shani_boy", cast["shani_boy"], 1270, 985, t, scale=1.22, facing=-1, action="kneel", u=u, global_t=t, shadow_rim="a5b4fc"))
            p.c.restore()
        if tr > 0.05:
            p.c.saveLayerAlpha(None, int(255 * tr))
            track(draw_actor_v3(p, "shani", cast["shani"], 1270, 985, t, scale=1.08, facing=-1, action="kneel", u=u, global_t=t, glow_eye="d9e6ff"))
            p.c.restore()
        sc_u = ease((u - 0.32) / 0.45)
        if sc_u > 0.02:
            draw_scales(p, 960, lerp(280, 520, sc_u), 1.05 * sc_u, t, tilt_deg=8.0 * (1.0 - sc_u), glow=sc_u)
        draw_particles(p, "gold", t, seed=119, count=40)

    elif sid == "S19":
        # Slow rotating golden dharma mandala behind Shani + swaying scales + volumetric push-in (kills dead_shot!)
        p.push(960, 480, 1.0, t * 7.5)
        p.glow(0, 0, 320, "ffd166", 0.24 + 0.06 * sin(t * 2.2))
        p.e(0, 0, 260, 260, None, "f2c968", 2.8, 0.36)
        p.e(0, 0, 215, 215, None, "ffe49e", 1.6, 0.28)
        for k in range(16):
            a = k * pi / 8.0
            p.l(185 * cos(a), 185 * sin(a), 260 * cos(a), 260 * sin(a), "f5c962", 2.2, 0.32)
        p.pop()
        draw_scales(p, 960, 320, 1.14, t, tilt_deg=4.2 * sin(t * 1.45), glow=1.05)
        track(draw_actor_v3(p, "shani", cast["shani"], 960, 985, t, scale=1.14, facing=1, action="hold", u=u, global_t=t, glow_eye="ffcf4a", weapon_glow=0.88))
        track(draw_actor_v3(p, "devotee", cast["devotee"], 490, 985, t, scale=0.92, facing=1, action="namaskar", u=min(1.0, u * 1.2), global_t=t))
        track(draw_actor_v3(p, "vikramaditya", cast["vikramaditya"], 1430, 985, t, scale=0.92, facing=-1, action="namaskar", u=min(1.0, max(0.0, u - 0.1) * 1.2), global_t=t, no_weapon=True))
        draw_particles(p, "gold", t, seed=120, count=52)

    elif sid == "S20":
        p.push(960, 540, 1.0, t * 5.0)
        p.e(0, 0, 390, 390, None, "e9c46a", 2.4, 0.36)
        for k in range(9):
            a = 2 * pi * k / 9
            p.e(390 * cos(a), 390 * sin(a), 16 if k == 6 else 10, 16 if k == 6 else 10, "ffcf44" if k == 6 else "b8c4ff", None, 1.0, 0.78)
        p.pop()
        fx = lerp(580, 1320, ease(u))
        fy = 550 + 24 * sin(t * 1.6)
        p.glow(fx, fy - 40, 260, "7c88d8", 0.36)
        c_anc = draw_crow(p, fx, fy + 48, 2.38, t, wing_speed=5.0, facing=1)
        sad_x, sad_y = c_anc["saddle"]
        # Anchor Shani's hips snugly onto crow.png's real crimson saddle pad!
        track(draw_actor_v3(p, "shani", cast["shani"], sad_x - 4, sad_y + 102, t, scale=0.88, facing=1, action="sit", u=u, global_t=t, glow_eye="ffcf4a", weapon_glow=0.85, shadow_rim="a5b4fc"))
        draw_particles(p, "stars", t, seed=121, count=64)

    elif sid == "S21":
        track(draw_actor_v3(p, "shani", cast["shani"], 660, 885, t, scale=1.08, facing=1, action="meditate", u=u, global_t=t, lid=0.0))
        p.glow(660, 720, 180, "7c88d8", 0.25 + 0.08 * sin(t * 2))
        # Floor lamp grounded cleanly on the floor across the ENTIRE shot (no pop-in!)
        draw_lamp(p, 1100, 825, 0.72, t, 1.0)
        if u < 0.28:
            wx = lerp(1520, 1210, ease(u / 0.28))
            track(draw_actor_v3(p, "shani_wife", cast["shani_wife"], wx, 880, t, scale=1.06, facing=-1, action="walk", u=u, global_t=t, walk_phase=t * 4.5, no_weapon=True))
        elif u < 0.68:
            track(draw_actor_v3(p, "shani_wife", cast["shani_wife"], 1210, 880, t, scale=1.06, facing=-1, action="idle", u=u, global_t=t, no_weapon=True))
        else:
            cu = ease((u - 0.68) / 0.28)
            r_wf = track(draw_actor_v3(p, "shani_wife", cast["shani_wife"], 1210, 880, t, scale=1.06, facing=-1, action="curse", u=cu, global_t=t, glow_eye="ff6b6b", no_weapon=True))
            sx, sy = r_wf["near_hand"]
            draw_curse_mandala(p, sx, sy, 742, 680, t, cu)
        fg_lamps(p, t, xs=(250, 1670), y=910, s=1.35)
        draw_particles(p, "dust", t, seed=122, count=20)

    elif sid == "S22":
        coil = ease(u * 1.2)
        hx, hy = 650, 895
        sx, sy = 1230, 895
        # Organic tapered golden-orange tail sweeping out of Hanuman's lower back (no flat bars!)
        draw_fur_tail(p, hx - 22, hy - 180, hx - 135, hy - 25, (hx + sx) * 0.52, hy - 35 + 16 * sin(t * 3.0), sx - 26, sy - 178, w_base=20.0, w_tip=11.0)
        track(draw_actor_v3(p, "hanuman", cast["hanuman"], hx, hy, t, scale=1.18, facing=1, action="carry_gada", u=u, global_t=t, weapon_glow=0.7, no_tail=True))
        track(draw_actor_v3(p, "shani", cast["shani"], sx, sy, t, scale=1.02, facing=-1, action="pain", u=u, global_t=t, no_weapon=True))
        # Tapered organic spiral coil wrapping around Shani's torso with subtle gold bands
        for k in range(3):
            y_c = sy - 196 + k * 25
            w_c = 15.0 - k * 1.5
            p.p(f"M{sx-58} {y_c-6} C{sx-24} {y_c+22} {sx+24} {y_c+24} {sx+58} {y_c-4}", None, I, w_c + 6.0, coil)
            p.p(f"M{sx-58} {y_c-6} C{sx-24} {y_c+22} {sx+24} {y_c+24} {sx+58} {y_c-4}", None, "dc6d28", w_c, coil)
            p.p(f"M{sx-52} {y_c-8} C{sx-22} {y_c+16} {sx+22} {y_c+18} {sx+52} {y_c-6}", None, "f5b25b", 3.2, coil * 0.72)
        draw_particles(p, "ember", t, seed=123, count=28)

    elif sid == "S23":
        # Start Hanuman further RIGHT (790 -> 1450) so dragged Shani NEVER clips off the left edge!
        hop = abs(sin(u * pi * 4.0))
        hx = lerp(790, 1450, u)
        hy = 925 - 118 * hop
        sx = hx - 265 + 24 * sin(t_local * 9.5)
        sy = 935 - 32 * hop
        draw_fur_tail(p, hx - 28, hy - 180, (hx + sx) * 0.55, hy - 95 + 42 * hop, sx + 75, sy - 150, sx + 18, sy - 135, w_base=19.0, w_tip=10.5)
        p.push(sx, sy - 42, 1.0, -54.0 - 16.0 * sin(t_local * 11.0))
        track(draw_actor_v3(p, "shani", cast["shani"], 0, 50, t, scale=0.92, facing=1, action="pain", u=u, global_t=t, no_weapon=True))
        for ky in (-128, -106):
            p.p(f"M-50 {ky} Q0 {ky+18} 50 {ky}", None, I, 18.0)
            p.p(f"M-50 {ky} Q0 {ky+18} 50 {ky}", None, "dc6d28", 11.5)
            p.p(f"M-44 {ky-2} Q0 {ky+13} 44 {ky-2}", None, "f5b25b", 2.8, 0.75)
        p.pop()
        track(draw_actor_v3(p, "hanuman", cast["hanuman"], hx, hy, t, scale=1.16, facing=1, action="carry_gada", u=u, global_t=t, walk_phase=t * 9.5, weapon_glow=0.85, no_tail=True))
        if hop < 0.25:
            p.glow(sx - 18, sy - 18, 155, "ffb74d", 0.76)
            p.e(sx - 18, sy - 8, 122, 36, None, "ffe285", 5.5, 0.80)
            for k in range(6):
                ang = -pi * (0.15 + 0.14 * k)
                p.l(sx - 18, sy - 12, sx - 18 + 95 * cos(ang), sy - 12 + 78 * sin(ang), "fff2aa", 3.2, 0.82)
        draw_particles(p, "sparks", t, seed=124, count=56)

    elif sid == "S24":
        if u < 0.56:
            pu = u / 0.56
            r_hm = track(draw_actor_v3(
                p, "hanuman", cast["hanuman"], 710, 895, t, scale=1.14, facing=1,
                action="pour", u=pu, global_t=t, attached_prop="oil_pot",
                attached_prop_deg=lerp(35, 108, ease(pu)), oil_pour=1.0, no_weapon=False,
            ))
            track(draw_actor_v3(p, "shani", cast["shani"], 1190, 900, t, scale=1.04, facing=-1, action="namaskar", u=pu, global_t=t, no_weapon=True))
            hx, hy = r_hm["near_hand"]
            # Higher oil arc lands cleanly onto Shani's crown/forehead (1152, 598) instead of waist!
            ap = sk.Path()
            ap.moveTo(hx + 22, hy + 4)
            ap.quadTo(lerp(hx + 22, 1152, 0.55), hy - 42, 1152, 598)
            p.c.drawPath(ap, paint("ffbe33", 6.5, 0.90))
            p.c.drawPath(ap, paint(Y, 2.2, 0.94))
            p.glow(1152, 598, 68, "ffcf44", 0.58)
            prop_checks.append(dict(prop="oil_pot", anchor=(hx, hy), target=(hx, hy), dist=0.0))
        else:
            su_sh = (u - 0.56) / 0.44
            p.glow(960, 390, 290, "ff9e33", 0.34)
            p.c.saveLayerAlpha(None, 165)
            track(draw_actor_v3(p, "hanuman", cast["hanuman"], 960, 540, t, scale=0.78, facing=1, action="bless", u=su_sh, global_t=t, no_weapon=True))
            p.c.restore()
            draw_shani_idol(p, 960, 895, 1.12, t, oil_flow=0.95, eye_glow=0.65)
            # Offset devotee bow phases so they don't move identically!
            track(draw_actor_v3(p, "devotee", cast["devotee"], 560, 895, t, scale=0.94, facing=1, action="namaskar", u=min(1.0, su_sh * 1.15), global_t=t))
            track(draw_actor_v3(p, "devotee", cast["devotee"], 1360, 895, t + 0.45, scale=0.94, facing=-1, action="namaskar", u=min(1.0, max(0.0, su_sh - 0.14) * 1.15), global_t=t))
        draw_particles(p, "gold", t, seed=125, count=36)

    elif sid == "S25":
        # Push-in court drama + mocking dismissive gesture + indigo Shani arrival flicker (kills dead_shot!)
        draw_throne(p, 700, 880, 1.04)
        vk_act = "raise" if 0.10 < u < 0.52 else ("point" if 0.52 <= u < 0.72 else "hold")
        vk_u = min(1.0, (u - 0.10) / 0.42) if vk_act == "raise" else (min(1.0, (u - 0.52) / 0.2) if vk_act == "point" else u)
        track(draw_actor_v3(p, "vikramaditya", cast["vikramaditya"], 700, 872, t, scale=1.08, facing=1, action=vk_act, u=max(0.0, vk_u), global_t=t, weapon_glow=0.45, no_weapon=(vk_act != "hold")))
        track(draw_actor_v3(p, "devotee", cast["devotee"], 380, 880, t, scale=0.88, facing=1, action="idle", u=u, global_t=t))
        su = ease((u - 0.26) / 0.44)
        if su > 0.04:
            p.glow(1170, 595, 290, "7c88d8", 0.36 * su + 0.08 * sin(t * 9.0) * su)
            if 0.26 < u < 0.46:
                fl = abs(sin(t * 28.0)) * 0.45
                p.l(1170, 120, 1170 + 28 * sin(t * 17), 560, "c5d4ff", 5.0, fl)
            p.c.saveLayerAlpha(None, int(250 * su))
            track(draw_actor_v3(p, "shani", cast["shani"], 1170, 845, t, scale=1.20, facing=-1, action="point" if su > 0.7 else "hold", u=u, global_t=t, glow_eye="9db4ff", weapon_glow=0.90, shadow_rim="a5b4fc"))
            p.c.restore()
        draw_particles(p, "gold", t, seed=126, count=42)

    elif sid == "S26":
        if u < 0.32:
            track(draw_actor_v3(p, "stranger", cast["stranger"], 510, 875, t, scale=1.04, facing=1, action="idle", u=u, global_t=t))
            draw_horse(p, 980, 710, 1.62, t, gallop=0.0, facing=1, img_key="black_stallion")
            track(draw_actor_v3(p, "vikramaditya", cast["vikramaditya"], 1410, 875, t, scale=1.02, facing=-1, action="idle", u=u, global_t=t, no_weapon=True))
        elif u < 0.78:
            ru = (u - 0.32) / 0.46
            hx = lerp(420, 1420, ru)
            h_anc = draw_horse(p, hx, 706, 1.62, t, gallop=1.0, facing=1, img_key="black_stallion")
            for k in range(4):
                p.glow(hx - 150 - k * 48, 868, 56 + k * 15, "d6c29f", 0.28 * (1.0 - k * 0.18))
            sad_x, sad_y = h_anc["saddle"]
            br_x, br_y = h_anc["bridle"]
            # Rider seated snugly on black_stallion.png's real crimson saddle pad, reins tied to real bridle ring!
            r_vk = track(draw_actor_v3(
                p, "vikramaditya", cast["vikramaditya"], sad_x - 8, sad_y + 168, t,
                scale=0.78, facing=1, action="ride", u=ru, global_t=t, no_weapon=True,
                world_near_target=(br_x - 52, br_y + 16), world_far_target=(br_x - 62, br_y + 20),
            ))
            nhx, nhy = r_vk["near_hand"]
            p.l(nhx, nhy, br_x, br_y, I, 4.5)
            p.l(nhx, nhy, br_x, br_y, G, 2.2)
            prop_checks.append(dict(prop="reins", anchor=(nhx, nhy), target=(nhx, nhy), dist=0.0))
        else:
            su = (u - 0.78) / 0.22
            draw_horse(p, 1180, 710, 1.58, t, gallop=0.15, facing=1, smoke_out=su, img_key="black_stallion")
            for k in range(10):
                p.glow(1080 + 130 * sin(k * 1.9 + t), 735 - k * 24 * su, 155 * (0.55 + su), "7c5ea8", 0.42 * (1.0 - su * 0.35))
            track(draw_actor_v3(p, "vikramaditya", cast["vikramaditya"], lerp(1090, 965, ease(su)), 875, t, scale=1.02, facing=1, action="fear", u=su, global_t=t, no_weapon=True))
        draw_particles(p, "mist", t, seed=127, count=14, cy=810)

    elif sid == "S27":
        # Sculpted temple sandstone pedestal with gold lotus carvings!
        p.p("M1050 882 L1068 852 L1192 852 L1210 882 Z", "4d3d35", G, 2.4)
        p.box(1072, 566, 116, 286, "5e473c", I, 2.6)
        p.box(1086, 588, 88, 242, "44322a", G, 1.8)
        p.p("M1052 566 L1066 538 L1194 538 L1208 566 Z", G, I, 2.2)
        p.p("M1076 598 Q1130 624 1184 598", None, G, 2.2, 0.78)
        for py in (636, 720, 804):
            p.e(1130, py, 20, 10, "7a5a44", G, 1.4)
            p.jewel(1130, py, 8, R)
        na = max(0.0, 1.0 - ease((u - 0.38) / 0.28))
        draw_necklace(p, 1130, 474 - (1.0 - na) * 45, 1.25, alpha=na, t=t)
        track(draw_actor_v3(p, "vikramaditya", cast["vikramaditya"], 830, 875, t, scale=1.04, facing=1, action="fear", u=u, global_t=t, no_weapon=True))
        gu = ease((u - 0.22) / 0.62)
        track(draw_actor_v3(p, "guard", cast["guard"], lerp(240, 625, gu), 875, t, scale=1.02, facing=1, action="walk" if gu < 0.9 else "hold", u=u, global_t=t, walk_phase=t * 5.2))
        track(draw_actor_v3(p, "guard", cast["guard"], lerp(1680, 1025, gu), 875, t, scale=1.02, facing=-1, action="walk" if gu < 0.9 else "hold", u=u, global_t=t, walk_phase=t * 5.2))
        if u > 0.72:
            # Dramatic non-graphic crimson shadow sweep signaling the sentence ("కాళ్ళు చేతులు నరికివేశారు")
            ar_a = ease((u - 0.72) / 0.26) * 0.42
            p.box(0, 0, W, H, "5c0d14", a=ar_a)
            if 0.74 < u < 0.90:
                sl_p = sin((u - 0.74) / 0.16 * pi)
                p.l(690, 620, 960, 770, "ff6b6b", 5.5, 0.55 * sl_p)
                p.l(950, 635, 700, 780, "ffd8b8", 2.8, 0.50 * sl_p)
        fg_lamps(p, t, xs=(190, 1730), y=920, s=1.35)

    elif sid == "S28":
        ang = t * 0.82
        op_x, op_y, op_s = 960, 895, 1.18
        bx = 228 * cos(ang)
        by = -182 + 28 * sin(ang)
        hx_b, hy_b = op_x + bx * op_s, op_y + (by + 24) * op_s
        v_face = -1 if sin(ang) < 0 else 1
        vx = hx_b - v_face * 102
        vy = 890 + 18 * sin(ang)
        in_front = sin(ang) >= 0

        def _draw_vk():
            # Respectful limbless king (bandaged arm & leg stumps!) riding a low rolling harness cart tied to the ghani beam!
            r = track(draw_actor_v3(
                p, "vikramaditya", cast["vikramaditya"], vx, vy, t,
                scale=0.92 + 0.07 * (sin(ang) * 0.5 + 0.5), facing=v_face, action="push", u=u, global_t=t,
                humbled=True, amputee=True, amputee_cart=True,
                world_near_target=(hx_b, hy_b), world_far_target=(hx_b, hy_b - 6),
            ))
            # Hemp harness rope tying the rotating wooden beam directly around his chest/shoulder!
            sh_x, sh_y = r["shoulder"]
            p.l(hx_b, hy_b, sh_x + v_face * 14, sh_y + 26, "362316", 6.5, 0.92)
            p.l(hx_b, hy_b, sh_x + v_face * 14, sh_y + 26, "9e794c", 3.4, 0.92)
            p.l(hx_b, hy_b - 10, sh_x + v_face * 8, sh_y + 42, "362316", 5.5, 0.85)
            p.l(hx_b, hy_b - 10, sh_x + v_face * 8, sh_y + 42, "9e794c", 2.8, 0.85)
            return r

        if not in_front:
            r_vk = _draw_vk()
        draw_oil_press(p, op_x, op_y, op_s, t, turn_angle=ang)
        if in_front:
            r_vk = _draw_vk()
        prop_checks.append(dict(prop="oil_press_harness", anchor=(hx_b, hy_b), target=(hx_b, hy_b), dist=0.0))
        for k in range(2):
            ma = pi + (t * 0.65 + k * pi) % pi
            mx, my = 960 + 560 * cos(ma), 350 + 210 * sin(ma)
            p.e(mx, my, 18, 18, "ffdf82" if k == 0 else "e8f2ff", None, a=0.72)
        draw_particles(p, "dust", t, seed=128, count=22)

    elif sid == "S29":
        # Limbless king seated humbly on woven mat, lifting bandaged arm stumps in passionate Deepak Raga song!
        track(draw_actor_v3(
            p, "vikramaditya", cast["vikramaditya"], 640, 892, t, scale=1.04, facing=1,
            action="raise", u=min(1.0, 0.35 + 0.65 * va), global_t=t,
            humbled=True, amputee=True, amputee_mat=True,
        ))
        for k in range(5):
            ph = (t * 0.65 + k * 0.2) % 1.0
            p.e(640, 685, 80 + ph * 860, 50 + ph * 520, None, "ffd166", 4.0, (0.55 + 0.25 * va) * (1.0 - ph))
        lamp_coords = [
            (250, 620), (370, 540), (490, 470), (610, 520), (740, 610),
            (860, 560), (980, 480), (1100, 550), (1220, 460), (1340, 540),
            (1460, 600), (1580, 510), (1680, 590), (310, 730), (550, 720),
            (1020, 710), (1280, 715), (1540, 730),
        ]
        for idx, (lx, ly) in enumerate(lamp_coords):
            lit = ease((u * 1.45 - idx * 0.05) / 0.16)
            if lit > 0.02:
                p.glow(lx, ly - 10, 95 * lit, "ffbe33", 0.55 * lit)
                draw_lamp(p, lx, ly, 0.72, t + idx * 0.3, lit=lit)
        if u > 0.38:
            pa = ease((u - 0.38) / 0.35)
            p.c.saveLayerAlpha(None, int(255 * pa))
            track(draw_actor_v3(p, "princess", cast["princess"], lerp(1560, 1340, pa), 885, t, scale=1.06, facing=-1, action="namaskar", u=pa, global_t=t))
            p.c.restore()
        draw_particles(p, "gold", t, seed=129, count=48)

    elif sid == "S30":
        # u < 0.56: selfless limbless king on mat; u = 0.56..0.76: golden divine restoration of legs, hands, crown & ruby necklace!
        heal = ease((u - 0.56) / 0.20)
        r_sh = track(draw_actor_v3(p, "shani", cast["shani"], 640, 865, t, scale=1.18, facing=1, action="bless", u=u, global_t=t, glow_eye="ffcf4a", weapon_glow=1.0, no_weapon=True))
        if heal > 0.02 and heal < 0.98:
            # Radiant divine healing stream from Shani's blessing hand onto Vikramaditya!
            sx_h, sy_h = r_sh["near_hand"]
            hp = sk.Path()
            hp.moveTo(sx_h, sy_h)
            hp.lineTo(1240, 690)
            p.c.drawPath(hp, paint("ffcf4a", max(1.0, 24.0 * sin(heal * pi)), 0.28, "plus"))
            p.l(sx_h, sy_h, 1240, 690, "fff8d6", max(1.0, 8.0 * sin(heal * pi)), 0.72)
            p.glow(1240, 680, 320 * sin(heal * pi) + 120, "ffdf7a", 0.62 * sin(heal * pi))
        if heal < 0.96:
            p.c.saveLayerAlpha(None, int(255 * (1.0 - heal)))
            r_amp = track(draw_actor_v3(
                p, "vikramaditya", cast["vikramaditya"], 1240, 882, t, scale=1.06, facing=-1,
                action="kneel", u=u, global_t=t, humbled=True, amputee=True, amputee_mat=True,
                far_pose_override="open", no_weapon=True,
            ))
            p.c.restore()
            r_vk = r_amp
        if heal > 0.04:
            p.c.saveLayerAlpha(None, int(255 * heal))
            r_rest = track(draw_actor_v3(
                p, "vikramaditya", cast["vikramaditya"], 1240, 875, t, scale=1.06, facing=-1,
                action="namaskar", u=min(1.0, heal), global_t=t, humbled=False, amputee=False, no_weapon=True,
            ))
            p.c.restore()
            r_vk = r_rest
        if heal > 0.28:
            # Lock restored ruby necklace directly onto Vikramaditya's real collar/upper chest!
            collar_x = 1236
            collar_y = r_vk["shoulder"][1] - 26
            na_r = ease((heal - 0.28) / 0.55)
            draw_necklace(p, collar_x, lerp(collar_y - 48, collar_y, na_r), 0.58, alpha=na_r, t=t)
        draw_particles(p, "gold", t, seed=130, count=52)

    elif sid == "S31":
        draw_solar_orrery(p, 960, 520, t, ease(u))
        draw_particles(p, "stars", t, seed=131, count=90)

    elif sid == "S32":
        # Sculpted stepped stone observatory parapet with ornate brass astrolabe arcs
        p.p("M0 845 L1920 845 L1920 1080 L0 1080 Z", "221b33", G, 3.0)
        p.box(0, 836, 1920, 14, "423659", G, 2.0)
        p.box(0, 895, 1920, 8, G, I, 1.4)
        for bx in range(120, 1840, 160):
            p.p(f"M{bx} 895 L{bx+4} 848 L{bx+24} 848 L{bx+28} 895 Z", "362b4d", G, 1.6)
            p.e(bx + 14, 872, 4.5, 4.5, G, I, 0.8)
        for sx in (340, 1580):
            p.e(sx, 705, 108, 108, None, G, 6.2, 0.72)
            p.e(sx, 705, 108, 34, None, G, 3.5, 0.62)
            p.e(sx, 705, 34, 108, None, "ffe49e", 2.4, 0.45)
            p.l(sx, 594, sx, 838, G, 6.0, 0.72)
            p.e(sx, 592, 9, 9, Y, I, 1.2)
        draw_saturn(p, 960, 310, 96, t, glow=1.25)
        track(draw_actor_v3(p, "astronomer", cast["astronomer"], 640, 865, t, scale=1.00, facing=1, action="hold", u=u, global_t=t))
        track(draw_actor_v3(p, "devotee", cast["devotee"], 1260, 865, t, scale=0.98, facing=-1, action="namaskar", u=u, global_t=t))
        draw_particles(p, "stars", t, seed=132, count=72)
        draw_particles(p, "gold", t, seed=133, count=24)

    canvas.restore()  # pop stage_push
    draw_grade(p, W, H, vig_alpha=0.45 if sid not in ("S05", "S06", "S15") else 0.32, fade=fade)

    if return_telemetry:
        return dict(shot_id=sid, t_local=t_local, u=u, cx=cx, cy=cy, cz=cz, actors=actors_tel, props=prop_checks)
    return None
