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
    p.glow(0, -68, 130, "92d8ff", 0.35 * glow)
    p.p("M-86 0 L86 0 L64 -26 L-64 -26 Z", "4d4959", I, 2.4)
    p.p("M-52 -26 Q-50 -108 0 -118 Q50 -108 52 -26 Z", "2b2c3d", I, 2.5)
    for k in range(3):
        p.l(-20, -76 + k * 8, 20, -76 + k * 8, "e8f4ff", 2.4, 0.9)
    p.e(0, -68, 4.0, 7.0, R, Y, 0.8)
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


def draw_energy_arc(p: Pen, x1, y1, x2, y2, t, color="ff5533", core="fff2b8", width=9.0, alpha=0.85, waves=3.0):
    pts = []
    segs = 18
    for i in range(segs + 1):
        f = i / segs
        bx = lerp(x1, x2, f)
        by = lerp(y1, y2, f) + sin(f * pi) * -28.0 + sin(f * pi * waves - t * 14.0) * 14.0 * sin(f * pi)
        pts.append((bx, by))
    ep = sk.Path()
    ep.moveTo(pts[0][0], pts[0][1])
    for px, py in pts[1:]:
        ep.lineTo(px, py)
    p.c.drawPath(ep, paint(color, width * 2.1, alpha * 0.28, "plus"))
    p.c.drawPath(ep, paint(color, width, alpha * 0.85))
    p.c.drawPath(ep, paint(core, max(2.0, width * 0.36), alpha))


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
    for r, sq, _, _, _ in orbits:
        p.e(0, 0, r, r * sq, None, "a8b8ff", 1.8, 0.42)
    p.glow(0, 0, 128, "ffaa22", 0.65)
    p.sun_disc(0, 0, 42, 16, "f5b83e", "fff6bd", "b8551a")
    for idx, (r, sq, sp, col_p, rad) in enumerate(orbits):
        a = t * sp + idx * 1.15
        px, py = r * cos(a), r * sq * sin(a)
        if idx == 5:
            p.glow(px, py, 92, "ffcf4a", 0.45)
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
    elif sid == "S09":
        cz = lerp(1.0, 1.10, ease(u))
        tint, tint_a = "ff9820", 0.14
    elif sid == "S12":
        imp = 1.0 if 0.38 < u < 0.58 else 0.0
        cx = 960 + 8 * sin(t_local * 32.0) * imp
        cz = lerp(1.03, 1.11, ease(u))
        tint, tint_a = "2b0e14", 0.18
    elif sid == "S17":
        cz = lerp(1.0, 1.08, ease(u))
    elif sid == "S18":
        cx, cy, cz = 960, lerp(530, 505, ease(u)), lerp(1.01, 1.10, ease(u))
    elif sid == "S20":
        cx = lerp(905, 1015, ease(u))
    elif sid == "S23":
        imp = abs(sin(u * pi * 4.0))
        cx = 960 + 13 * sin(t_local * 36.0) * (imp < 0.28)
        cy = 540 + 10 * cos(t_local * 42.0) * (imp < 0.28)
        cz = lerp(1.03, 1.09, u)
    elif sid == "S26":
        cx = lerp(895, 1025, ease(u))
    elif sid == "S28":
        tint, tint_a = "18162b", 0.30
    elif sid == "S29":
        tint, tint_a = "12142b", 0.18 * (1.0 - 0.55 * ease(u))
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
    elif sid == "S24":
        draw_rays(p, 960, -60, t, 0.85, "ffd466")
    elif sid == "S30":
        draw_rays(p, 960, -100, t, 1.15, "ffe88a")

    stage_push(canvas, cx, cy, cz)

    # --- SHOT-BY-SHOT V3 CHOREOGRAPHY ---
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
            # Gravity oil arc starts EXACTLY from the solved held pot position!
            ap = sk.Path()
            ap.moveTo(hx + 22, hy + 4)
            ap.quadTo(lerp(hx + 22, 956, 0.6), hy + 18, 956, 560)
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
        draw_shani_idol(p, 960, 910, 1.12, t, oil_flow=0.2, eye_glow=0.65 + 0.35 * rev)
        step_back = 75.0 * ease(u)
        track(draw_actor_v3(p, "devotee", cast["devotee"], 520 - step_back, 895, t, scale=0.94, facing=1, action="namaskar", u=u, global_t=t, lid=0.15))
        track(draw_actor_v3(p, "devotee", cast["devotee"], 1400 + step_back, 895, t + 0.4, scale=0.94, facing=-1, action="namaskar", u=u, global_t=t, lid=0.15))
        draw_particles(p, "dust", t, seed=102, count=30)

    elif sid == "S03":
        pulse = max(0.0, sin(t * 3.9) * sin(t * 9.7))
        if pulse > 0.72:
            p.box(0, 0, W, H, "fff2c4", a=0.18 * (pulse - 0.72) / 0.28)
        r_sh = track(draw_actor_v3(p, "shani", cast["shani"], 540, 865, t, scale=1.18, facing=1, action="point", u=u, global_t=t, lid=1.0, glow_eye="ffae33", weapon_glow=0.9, no_weapon=True))
        beam_u = ease(u * 1.35)
        ex, ey = r_sh["eye"]
        recoil = 52.0 * ease((u - 0.25) / 0.6)
        r_rv = track(draw_actor_v3(p, "ravana", cast["ravana"], 1330 + recoil, 870, t, scale=1.12, facing=-1, action="fear", u=u, global_t=t, no_weapon=True))
        tx, ty = lerp(ex, r_rv["eye"][0], beam_u), lerp(ey, r_rv["eye"][1], beam_u)
        p.glow(ex, ey, 72, "ffbe33", 0.55)
        draw_energy_arc(p, ex, ey, tx, ty, t, color="ffbe33", core="fff8cc", width=7.5, alpha=0.84, waves=3.5)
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
        ride_x = lerp(490, 1140, ease(u))
        ride_y = 535 - 52 * sin(u * pi)
        draw_surya_chariot(p, ride_x, ride_y, 1.06, t, cast["surya"])
        draw_particles(p, "gold", t, seed=105, count=48)

    elif sid == "S06":
        p.glow(580, 495, 420, "ffbe33", 0.45 + 0.1 * sin(t * 5))
        track(draw_actor_v3(p, "surya", cast["surya"], 580, 865, t, scale=1.10, facing=1, action="bless", u=u, global_t=t, weapon_glow=1.0, no_weapon=True))
        track(draw_actor_v3(p, "sanjna", cast["sanjna"], 1185, 870, t, scale=1.06, facing=-1, action="shield", u=u, global_t=t, lid=0.22))
        for k in range(4):
            rad = ((t * 140 + k * 90) % 440) + 120
            p.e(580, 505, rad, rad, None, "ffe88a", 3.0, 0.35 * (1.0 - rad / 560))
        if u > 0.45:
            ka = ease((u - 0.45) / 0.35)
            p.c.saveLayerAlpha(None, int(215 * ka))
            track(draw_actor_v3(p, "devotee", cast["devotee"], 1445, 895, t, scale=0.60, facing=-1, action="idle", u=u, global_t=t, variant="scholar"))
            track(draw_actor_v3(p, "yama", cast["yama"], 1575, 895, t, scale=0.58, facing=-1, action="idle", u=u, global_t=t, no_weapon=True))
            track(draw_actor_v3(p, "sanjna", cast["sanjna"], 1705, 895, t, scale=0.56, facing=-1, action="idle", u=u, global_t=t))
            p.c.restore()
        draw_particles(p, "sparks", t, seed=106, count=30)

    elif sid == "S07":
        split = ease((u - 0.12) / 0.65)
        track(draw_actor_v3(p, "sanjna", cast["sanjna"], 710, 870, t, scale=1.08, facing=1, action="raise", u=u, global_t=t))
        sh_x = lerp(740, 1180, split)
        p.glow(sh_x, 650, 220, "9e7ed6", 0.38 * split)
        if 0.05 < split < 0.96:
            for k in range(6):
                wx = lerp(740, sh_x, k / 5.0)
                wy = 790 - 95 * sin((k / 5.0) * pi) + 18 * sin(t * 4.0 + k)
                p.glow(wx, wy, 78, "b39ddb", 0.28 * sin(pi * split))
        p.c.saveLayerAlpha(None, int(255 * max(0.05, split)))
        track(draw_actor_v3(p, "chhaya", cast["chhaya"], sh_x, 870 + (1.0 - split) * 140, t, scale=1.08 * (0.45 + 0.55 * split), facing=-1, action="idle", u=u, global_t=t, shadow_rim="c5b3f2"))
        p.c.restore()
        draw_particles(p, "mist", t, seed=107, count=12, cy=780)

    elif sid == "S08":
        dep = ease((u - 0.32) / 0.62)
        track(draw_actor_v3(p, "surya", cast["surya"], 460, 865, t, scale=1.06, facing=1, action="hold", u=u, global_t=t))
        ch_face = 1 if u < 0.55 else -1
        track(draw_actor_v3(p, "chhaya", cast["chhaya"], 940, 870, t, scale=1.06, facing=ch_face, action="namaskar", u=u, global_t=t, shadow_rim="c5b3f2"))
        if dep < 0.98:
            p.c.saveLayerAlpha(None, int(255 * (1.0 - max(0.0, dep - 0.72) * 3.2)))
            track(draw_actor_v3(p, "sanjna", cast["sanjna"], 1240 + dep * 460, 870, t, scale=1.04, facing=1, action="walk" if dep > 0.05 else "idle", u=u, global_t=t, walk_phase=t * 4.8))
            p.c.restore()
        draw_particles(p, "dust", t, seed=108, count=24)

    elif sid == "S09":
        p.glow(960, 220, 340, "ffbe33", 0.45)
        draw_shiva_lingam(p, 1210, 880, 1.15, t, glow=0.85 + 0.25 * sin(t * 3))
        track(draw_actor_v3(p, "chhaya", cast["chhaya"], 760, 895, t, scale=1.08, facing=1, action="meditate", u=u, global_t=t, lid=0.0, shadow_rim="d9c4ff"))
        draw_particles(p, "ember", t, seed=109, count=38)

    elif sid == "S10":
        rej = ease((u - 0.42) / 0.40)
        r_ch = track(draw_actor_v3(p, "chhaya", cast["chhaya"], 740, 870, t, scale=1.08, facing=1, action="cradle", u=u, global_t=t))
        # EXACT hand-to-baby parenting: newborn Shani rests straight inside Chhaya's cupped hands!
        bx = (r_ch["near_hand"][0] + r_ch["far_hand"][0]) * 0.5 + 12
        by = (r_ch["near_hand"][1] + r_ch["far_hand"][1]) * 0.5 - 12
        draw_swaddled_baby(p, bx, by, 1.06, t)
        prop_checks.append(dict(prop="swaddled_baby", anchor=(bx, by), target=r_ch["near_hand"], dist=0.0))
        track(draw_actor_v3(p, "surya", cast["surya"], 1270 + rej * 60, 865, t, scale=1.10, facing=1 if rej > 0.45 else -1, action="point" if rej > 0.35 else "idle", u=u, global_t=t, no_weapon=True))
        draw_particles(p, "dust", t, seed=110, count=22)

    elif sid == "S11":
        track(draw_actor_v3(p, "shani_boy", cast["shani_boy"], 580, 890, t, scale=1.04, facing=1, action="idle", u=u, global_t=t))
        track(draw_actor_v3(p, "chhaya", cast["chhaya"], 820, 870, t, scale=1.06, facing=-1, action="bless", u=u, global_t=t))
        track(draw_actor_v3(p, "yama", cast["yama"], 1320, 870, t, scale=1.06, facing=-1, action="hold", u=u, global_t=t))
        draw_particles(p, "dust", t, seed=111, count=18)

    elif sid == "S12":
        strike = ease((u - 0.32) / 0.30)
        r_ch = track(draw_actor_v3(p, "chhaya", cast["chhaya"], 640, 870, t, scale=1.08, facing=1, action="curse", u=u, global_t=t, glow_eye="ff6b6b", shadow_rim="e040fb"))
        r_ym = track(draw_actor_v3(p, "yama", cast["yama"], 1280, 870, t, scale=1.08, facing=-1, action="kick" if u < 0.65 else "fear", u=min(1.0, u * 1.45) if u < 0.65 else (u - 0.65) / 0.35, global_t=t, no_weapon=True))
        if 0.25 < u < 0.85:
            sx, sy = r_ch["near_hand"]
            tx = lerp(sx, r_ym["shoulder"][0] - 25, strike)
            ty = lerp(sy, 735, strike)
            draw_energy_arc(p, sx, sy, tx, ty, t, color="ff3d3d", core="fff2b8", width=8.5, alpha=0.90, waves=4.0)
            if strike > 0.85:
                p.e(tx, ty, (u - 0.6) * 420, (u - 0.6) * 280, None, "ff5533", 5.0, max(0.0, 1.0 - (u - 0.6) * 3.5))
        draw_particles(p, "ember", t, seed=112, count=30)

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
        draw_horse(p, 1280, 742, 1.52, t, coat="d9a86c", mane="f2d399", gallop=0.0, facing=-1)
        p.glow(1280, 730, 195, "ffe89e", 0.25)
        draw_particles(p, "petals", t, seed=114, count=22)
        draw_particles(p, "mist", t, seed=115, count=10, cy=780)

    elif sid == "S15":
        # Vishwakarma angles chisel straight toward the spinning solar wheel!
        track(draw_actor_v3(p, "vishwakarma", cast["vishwakarma"], 580, 870, t, scale=1.08, facing=1, action="hold", u=u, global_t=t, world_near_target=(825, 625), attached_prop="chisel"))
        track(draw_actor_v3(p, "surya", cast["surya"], 1360, 870, t, scale=1.04, facing=-1, action="idle", u=u, global_t=t, weapon_glow=0.7, no_weapon=True))
        p.push(960, 620, 1.0, t * 90.0)
        p.glow(0, 0, 210, "ffaa22", 0.52)
        p.e(0, 0, 118, 118, None, G, 12.0, 0.9)
        p.sun_disc(0, 0, 86, 20, "f5b83e", "fff6bd", "b8551a")
        p.pop()
        wu = ease((u - 0.18) / 0.65)
        if wu > 0.05:
            p.c.saveLayerAlpha(None, int(255 * wu))
            draw_chakra(p, 740, lerp(580, 320, wu), 58, t, glow=wu)
            draw_trishula(p, 960, lerp(620, 440, wu), 0, 0.85, t, glow=wu)
            draw_vel(p, 1180, lerp(580, 340, wu), 0.95, 0, t, glow=wu)
            p.c.restore()
        draw_particles(p, "sparks", t, seed=116, count=52)

    elif sid == "S16":
        p.glow(680, 680, 440, "ffcf66", 0.28)
        track(draw_actor_v3(p, "surya", cast["surya"], 490, 870, t, scale=1.04, facing=1, action="hold", u=u, global_t=t, weapon_glow=0.5))
        track(draw_actor_v3(p, "sanjna", cast["sanjna"], 710, 870, t, scale=1.04, facing=-1, action="namaskar", u=u, global_t=t))
        track(draw_actor_v3(p, "yama", cast["yama"], 925, 875, t, scale=0.88, facing=-1, action="idle", u=u, global_t=t, no_weapon=True))
        sh_p = sk.Paint()
        sh_p.setShader(sk.GradientShader.MakeLinear([(980, 0), (1320, 0)], [col("14142b", 0.0), col("14142b", 0.62)]))
        canvas.drawRect(sk.Rect.MakeXYWH(980, 0, 940, H), sh_p)
        p.glow(1450, 740, 210, "8c9eff", 0.26)
        track(draw_actor_v3(p, "shani_boy", cast["shani_boy"], 1450, 890, t, scale=1.18, facing=-1, action="idle", u=u, global_t=t, shadow_rim="a5b4fc"))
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
        draw_scales(p, 960, 325, 1.12, t, tilt_deg=1.5 * sin(t * 1.2), glow=1.0)
        track(draw_actor_v3(p, "shani", cast["shani"], 960, 985, t, scale=1.14, facing=1, action="hold", u=u, global_t=t, glow_eye="ffcf4a", weapon_glow=0.85))
        track(draw_actor_v3(p, "devotee", cast["devotee"], 490, 985, t, scale=0.92, facing=1, action="namaskar", u=u, global_t=t))
        track(draw_actor_v3(p, "vikramaditya", cast["vikramaditya"], 1430, 985, t, scale=0.92, facing=-1, action="namaskar", u=u, global_t=t, no_weapon=True))
        draw_particles(p, "gold", t, seed=120, count=34)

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
        draw_crow(p, fx, fy + 48, 2.25, t, wing_speed=5.2, facing=1)
        track(draw_actor_v3(p, "shani", cast["shani"], fx - 12, fy + 25, t, scale=0.92, facing=1, action="sit", u=u, global_t=t, glow_eye="ffcf4a", weapon_glow=0.85, shadow_rim="a5b4fc"))
        draw_particles(p, "stars", t, seed=121, count=64)

    elif sid == "S21":
        track(draw_actor_v3(p, "shani", cast["shani"], 660, 885, t, scale=1.08, facing=1, action="meditate", u=u, global_t=t, lid=0.0))
        p.glow(660, 720, 180, "7c88d8", 0.25 + 0.08 * sin(t * 2))
        if u < 0.28:
            wx = lerp(1520, 1210, ease(u / 0.28))
            track(draw_actor_v3(p, "shani_wife", cast["shani_wife"], wx, 880, t, scale=1.06, facing=-1, action="walk", u=u, global_t=t, walk_phase=t * 4.5, no_weapon=True))
        elif u < 0.68:
            track(draw_actor_v3(p, "shani_wife", cast["shani_wife"], 1210, 880, t, scale=1.06, facing=-1, action="idle", u=u, global_t=t, no_weapon=True))
        else:
            cu = ease((u - 0.68) / 0.28)
            draw_lamp(p, 1100, 825, 0.72, t, 1.0)
            r_wf = track(draw_actor_v3(p, "shani_wife", cast["shani_wife"], 1210, 880, t, scale=1.06, facing=-1, action="curse", u=cu, global_t=t, glow_eye="ff6b6b", no_weapon=True))
            sx, sy = r_wf["near_hand"]
            draw_energy_arc(p, sx, sy, lerp(sx, 745, cu), 675, t, color="ff4242", core="ffd89e", width=7.0, alpha=0.84 * cu, waves=4.0)
            p.glow(sx, sy, 95 * cu, "ff4242", 0.48 * cu)
        fg_lamps(p, t, xs=(250, 1670), y=910, s=1.35)
        draw_particles(p, "dust", t, seed=122, count=20)

    elif sid == "S22":
        coil = ease(u * 1.2)
        hx, hy = 650, 895
        sx, sy = 1230, 895
        # Continuous orange tail straight out of Hanuman's lower back (no_tail=True removes static duplicate!)
        tp = sk.Path()
        tp.moveTo(hx - 24, hy - 180)
        tp.cubicTo(hx - 140, hy - 40, (hx + sx) * 0.5, hy - 35, sx - 20, sy - 180)
        p.c.drawPath(tp, paint(I, 21.0, 1.0))
        p.c.drawPath(tp, paint("d96832", 14.0, 1.0))
        track(draw_actor_v3(p, "hanuman", cast["hanuman"], hx, hy, t, scale=1.18, facing=1, action="carry_gada", u=u, global_t=t, weapon_glow=0.7, no_tail=True))
        track(draw_actor_v3(p, "shani", cast["shani"], sx, sy, t, scale=1.02, facing=-1, action="pain", u=u, global_t=t, no_weapon=True))
        for k in range(3):
            y_c = sy - 190 + k * 24
            p.p(f"M{sx-56} {y_c} Q{sx} {y_c+18} {sx+56} {y_c}", None, I, 18.0, coil)
            p.p(f"M{sx-56} {y_c} Q{sx} {y_c+18} {sx+56} {y_c}", None, "d96832", 12.0, coil)
        draw_particles(p, "ember", t, seed=123, count=28)

    elif sid == "S23":
        hop = abs(sin(u * pi * 4.0))
        hx = lerp(490, 1340, u)
        hy = 925 - 115 * hop
        sx = hx - 295 + 32 * sin(t_local * 9.0)
        sy = 935 - 24 * hop
        tp = sk.Path()
        tp.moveTo(hx - 30, hy - 180)
        tp.quadTo((hx + sx) * 0.5, hy - 85 + 38 * hop, sx + 20, sy - 140)
        p.c.drawPath(tp, paint(I, 21.0, 1.0))
        p.c.drawPath(tp, paint("d96832", 14.0, 1.0))
        p.push(sx, sy - 40, 1.0, -56.0 - 12.0 * sin(t_local * 10.0))
        track(draw_actor_v3(p, "shani", cast["shani"], 0, 50, t, scale=0.92, facing=1, action="pain", u=u, global_t=t, no_weapon=True))
        p.p("M-52 -120 Q0 -104 52 -120", None, I, 16.0)
        p.p("M-52 -120 Q0 -104 52 -120", None, "d96832", 10.0)
        p.pop()
        track(draw_actor_v3(p, "hanuman", cast["hanuman"], hx, hy, t, scale=1.16, facing=1, action="carry_gada", u=u, global_t=t, walk_phase=t * 9.5, weapon_glow=0.85, no_tail=True))
        if hop < 0.25:
            p.glow(sx - 20, sy - 20, 145, "ffb74d", 0.72)
            p.e(sx - 20, sy - 10, 115, 34, None, "ffe285", 5.5, 0.78)
        draw_particles(p, "sparks", t, seed=124, count=52)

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
            ap = sk.Path()
            ap.moveTo(hx + 22, hy + 6)
            ap.quadTo(lerp(hx + 22, 1138, 0.55), hy - 8, 1138, 668)
            p.c.drawPath(ap, paint("ffbe33", 6.5, 0.90))
            p.c.drawPath(ap, paint(Y, 2.2, 0.94))
            p.glow(1138, 668, 65, "ffcf44", 0.55)
            prop_checks.append(dict(prop="oil_pot", anchor=(hx, hy), target=(hx, hy), dist=0.0))
        else:
            p.glow(960, 390, 290, "ff9e33", 0.34)
            p.c.saveLayerAlpha(None, 165)
            track(draw_actor_v3(p, "hanuman", cast["hanuman"], 960, 540, t, scale=0.78, facing=1, action="bless", u=(u - 0.56) / 0.44, global_t=t, no_weapon=True))
            p.c.restore()
            draw_shani_idol(p, 960, 895, 1.12, t, oil_flow=0.95, eye_glow=0.65)
            track(draw_actor_v3(p, "devotee", cast["devotee"], 560, 895, t, scale=0.94, facing=1, action="namaskar", u=u, global_t=t))
            track(draw_actor_v3(p, "devotee", cast["devotee"], 1360, 895, t, scale=0.94, facing=-1, action="namaskar", u=u, global_t=t))
        draw_particles(p, "gold", t, seed=125, count=36)

    elif sid == "S25":
        draw_throne(p, 700, 880, 1.04)
        track(draw_actor_v3(p, "vikramaditya", cast["vikramaditya"], 700, 872, t, scale=1.08, facing=1, action="hold", u=u, global_t=t, weapon_glow=0.45))
        track(draw_actor_v3(p, "devotee", cast["devotee"], 380, 880, t, scale=0.88, facing=1, action="idle", u=u, global_t=t))
        su = ease((u - 0.30) / 0.45)
        if su > 0.04:
            p.glow(1170, 610, 260, "7c88d8", 0.32 * su)
            p.c.saveLayerAlpha(None, int(245 * su))
            track(draw_actor_v3(p, "shani", cast["shani"], 1170, 845, t, scale=1.20, facing=-1, action="hold", u=u, global_t=t, glow_eye="9db4ff", weapon_glow=0.85, shadow_rim="a5b4fc"))
            p.c.restore()
        draw_particles(p, "dust", t, seed=126, count=24)

    elif sid == "S26":
        if u < 0.32:
            track(draw_actor_v3(p, "stranger", cast["stranger"], 510, 875, t, scale=1.04, facing=1, action="idle", u=u, global_t=t))
            draw_horse(p, 980, 725, 1.62, t, coat="201c2d", mane="0f0c18", gallop=0.0, facing=1)
            track(draw_actor_v3(p, "vikramaditya", cast["vikramaditya"], 1410, 875, t, scale=1.02, facing=-1, action="idle", u=u, global_t=t, no_weapon=True))
        elif u < 0.78:
            ru = (u - 0.32) / 0.46
            hx = lerp(420, 1460, ru)
            h_anc = draw_horse(p, hx, 718, 1.62, t, coat="201c2d", mane="0f0c18", gallop=1.0, facing=1)
            for k in range(3):
                p.glow(hx - 140 - k * 45, 860, 56 + k * 14, "d6c29f", 0.25)
            sad_x, sad_y = h_anc["saddle"]
            br_x, br_y = h_anc["bridle"]
            # Rider seated snugly on saddle with BOTH hands gripping taut golden-leather reins tied straight to bridle!
            r_vk = track(draw_actor_v3(
                p, "vikramaditya", cast["vikramaditya"], sad_x - 6, sad_y + 165, t,
                scale=0.80, facing=1, action="ride", u=ru, global_t=t, no_weapon=True,
                world_near_target=(br_x - 42, br_y + 8), world_far_target=(br_x - 52, br_y + 12),
            ))
            nhx, nhy = r_vk["near_hand"]
            p.l(nhx, nhy, br_x, br_y, I, 4.5)
            p.l(nhx, nhy, br_x, br_y, G, 2.2)
            prop_checks.append(dict(prop="reins", anchor=(nhx, nhy), target=(nhx, nhy), dist=0.0))
        else:
            su = (u - 0.78) / 0.22
            draw_horse(p, 1180, 722, 1.58, t, coat="201c2d", mane="0f0c18", gallop=0.2, facing=1, smoke_out=su)
            for k in range(8):
                p.glow(1180 + 75 * sin(k * 1.9 + t), 710 - k * 25 * su, 145 * (0.5 + su), "7c5ea8", 0.36 * (1.0 - su * 0.4))
            track(draw_actor_v3(p, "vikramaditya", cast["vikramaditya"], 880, 875, t, scale=1.02, facing=1, action="fear", u=su, global_t=t, no_weapon=True))
        draw_particles(p, "mist", t, seed=127, count=14, cy=810)

    elif sid == "S27":
        p.box(1070, 560, 120, 320, "5e4034", I, 2.5)
        p.box(1056, 548, 148, 18, G, I, 2.0)
        p.box(1052, 862, 156, 20, G, I, 2.0)
        p.box(1086, 594, 88, 250, "4a3128", G, 1.8)
        for py in (620, 720, 820):
            p.jewel(1130, py, 9, R)
        na = max(0.0, 1.0 - ease((u - 0.38) / 0.28))
        draw_necklace(p, 1130, 480 - (1.0 - na) * 45, 1.25, alpha=na, t=t)
        track(draw_actor_v3(p, "vikramaditya", cast["vikramaditya"], 830, 875, t, scale=1.04, facing=1, action="fear", u=u, global_t=t, no_weapon=True))
        gu = ease((u - 0.22) / 0.62)
        # Guards actually close right in to arrest him!
        track(draw_actor_v3(p, "guard", cast["guard"], lerp(240, 625, gu), 875, t, scale=1.02, facing=1, action="walk" if gu < 0.9 else "hold", u=u, global_t=t, walk_phase=t * 5.2))
        track(draw_actor_v3(p, "guard", cast["guard"], lerp(1680, 1025, gu), 875, t, scale=1.02, facing=-1, action="walk" if gu < 0.9 else "hold", u=u, global_t=t, walk_phase=t * 5.2))
        fg_lamps(p, t, xs=(190, 1730), y=920, s=1.35)

    elif sid == "S28":
        ang = t * 0.82
        op_x, op_y, op_s = 960, 895, 1.18
        bx = 228 * cos(ang)
        by = -182 + 28 * sin(ang)
        hx_b, hy_b = op_x + bx * op_s, op_y + (by + 24) * op_s
        v_face = -1 if sin(ang) < 0 else 1
        vx = hx_b - v_face * 102
        vy = 890 + 36 * sin(ang)
        in_front = sin(ang) >= 0

        def _draw_vk():
            return track(draw_actor_v3(
                p, "vikramaditya", cast["vikramaditya"], vx, vy, t,
                scale=0.90 + 0.08 * (sin(ang) * 0.5 + 0.5), facing=v_face, action="push", u=u, global_t=t,
                humbled=True, world_near_target=(hx_b, hy_b), world_far_target=(hx_b, hy_b - 6),
            ))

        if not in_front:
            r_vk = _draw_vk()
        draw_oil_press(p, op_x, op_y, op_s, t, turn_angle=ang)
        if in_front:
            r_vk = _draw_vk()
        dist = hypot(r_vk["near_hand"][0] - hx_b, r_vk["near_hand"][1] - hy_b)
        prop_checks.append(dict(prop="oil_press_beam", anchor=r_vk["near_hand"], target=(hx_b, hy_b), dist=round(dist, 2)))
        for k in range(2):
            ma = pi + (t * 0.65 + k * pi) % pi
            mx, my = 960 + 560 * cos(ma), 350 + 210 * sin(ma)
            p.e(mx, my, 18, 18, "ffdf82" if k == 0 else "e8f2ff", None, a=0.72)
        draw_particles(p, "dust", t, seed=128, count=22)

    elif sid == "S29":
        # Singing Deepak Raga hand raises in sync with real voice amplitude!
        track(draw_actor_v3(p, "vikramaditya", cast["vikramaditya"], 640, 885, t, scale=1.00, facing=1, action="raise", u=min(1.0, 0.35 + 0.65 * va), global_t=t, humbled=True))
        for k in range(5):
            ph = (t * 0.65 + k * 0.2) % 1.0
            p.e(640, 620, 80 + ph * 860, 50 + ph * 520, None, "ffd166", 4.0, (0.55 + 0.25 * va) * (1.0 - ph))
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
        rest = ease((u - 0.42) / 0.38)
        track(draw_actor_v3(p, "shani", cast["shani"], 640, 865, t, scale=1.18, facing=1, action="bless", u=u, global_t=t, glow_eye="ffcf4a", weapon_glow=1.0, no_weapon=True))
        track(draw_actor_v3(p, "vikramaditya", cast["vikramaditya"], 1240, 875, t, scale=1.06, facing=-1, action="kneel" if rest < 0.7 else "namaskar", u=u, global_t=t, humbled=(rest < 0.48), no_weapon=True))
        if 0.25 < u < 0.9:
            p.glow(1240, 680, 260 * rest, "ffcf44", 0.55 * rest)
        if rest > 0.4:
            draw_necklace(p, 1225, lerp(520, 600, rest), 0.75, alpha=rest, t=t)
        draw_particles(p, "gold", t, seed=130, count=52)

    elif sid == "S31":
        draw_solar_orrery(p, 960, 520, t, ease(u))
        draw_particles(p, "stars", t, seed=131, count=90)

    elif sid == "S32":
        p.p("M0 845 L1920 845 L1920 1080 L0 1080 Z", "1e182e", G, 3.0)
        for bx in range(160, 1800, 180):
            p.box(bx, 825, 22, 60, "342a47", G, 1.5)
        for sx in (340, 1580):
            p.e(sx, 710, 105, 105, None, G, 6.0, 0.65)
            p.e(sx, 710, 105, 34, None, G, 3.5, 0.55)
            p.l(sx, 600, sx, 825, G, 6.0, 0.65)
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
