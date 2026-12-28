"""32 Bespoke Choreographed Shot Renderers for Shani Saga (Telugu narration, NO subtitles).
Each shot combines a cohesive 1920x1080 Tholu Bommalata backdrop with articulated V2 Skia
characters, custom animated rigs/props, parallax camera movement, volumetric rays, particles,
live oil-lamp flicker, and cinematic film grading.
"""
import math
import random
from math import cos, pi, sin
import skia as sk
from ink import D, G, I, Pen, R, Y, col, draw_grade, draw_rays, ease, ease_in_out, ease_out, lerp, paint
from shani_cast import (
    draw_actor,
    draw_chakra,
    draw_crow,
    draw_horse,
    draw_lamp,
    draw_oil_press,
    draw_particles,
    draw_saturn,
    draw_scales,
    draw_shani_idol,
    draw_surya_chariot,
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


def draw_solar_orrery(p: Pen, cx: float, cy: float, t: float, zoom_out: float):
    # Slowly orbiting planets showing Saturn's vast 29.5-year slow revolution
    p.push(cx, cy, lerp(1.8, 0.92, zoom_out))
    p.glow(0, 0, 210, "ffbe33", 0.65)
    p.sun_disc(0, 0, 68, 24, "f5b83e", "fff6bd", "b8551a")
    orbits = [
        (140, 58, 1.9, "c4a484", 10),
        (210, 88, 1.35, "e6c38d", 14),
        (290, 122, 1.0, "4a90b8", 16),
        (375, 158, 0.72, "cf5c36", 13),
        (485, 206, 0.36, "d9aa73", 28),
        (650, 272, 0.14, "e8c474", 42),  # Saturn — majestically slow!
    ]
    for rx, ry, spd, col_p, pr in orbits:
        p.e(0, 0, rx, ry, None, "f5d990", 1.8, 0.34 if rx < 600 else 0.72)
        ang = t * spd + rx * 0.015
        px, py = rx * cos(ang), ry * sin(ang)
        if rx == 650:
            draw_saturn(p, px, py, pr, t, glow=1.15)
        else:
            p.e(px, py, pr, pr, col_p, I, 1.5)
    p.pop()


def render_shot_frame(canvas: sk.Canvas, shot: dict, t_local: float, bg_img: sk.Image, cast: dict):
    sid = shot["shot_id"]
    dur = max(0.1, shot["duration"])
    u = max(0.0, min(1.0, t_local / dur))
    t = shot["start"] + t_local
    p = Pen(canvas)

    # Default camera
    cx = lerp(960, 960, u)
    cy = lerp(540, 520, u)
    cz = lerp(1.0, 1.07, ease(u))
    blur = 0.0
    tint, tint_a = None, 0.0
    fade = 0.0

    # Smooth act fade-in / fade-out
    if sid == "S01":
        fade = max(0.0, 1.0 - t_local / 0.85)
    elif shot.get("transition") == "fade" and (dur - t_local) < 0.75:
        fade = ease(1.0 - (dur - t_local) / 0.75)
    if t_local < 0.35 and sid != "S01":
        fade = max(fade, 1.0 - t_local / 0.35)

    # Per-shot camera & atmosphere tuning
    if sid == "S01":
        cz = lerp(1.0, 1.09, ease(u))
    elif sid == "S02":
        cx, cy, cz = 960, lerp(520, 480, ease(u)), lerp(1.06, 1.24, ease(u))
        blur = 2.0 * ease(u)
    elif sid == "S03":
        cz = lerp(1.02, 1.12, ease(u))
        tint, tint_a = "2a0c18", 0.22
    elif sid == "S04":
        cx, cy, cz = 960, lerp(500, 560, ease(u)), lerp(1.06, 1.18, ease(u))
        tint, tint_a = "14142b", 0.32
    elif sid == "S05":
        cx = lerp(900, 1020, ease(u))
        cz = lerp(1.0, 1.08, ease(u))
    elif sid == "S06":
        cz = lerp(1.02, 1.10, ease(u))
        tint, tint_a = "ffaa22", 0.08
    elif sid == "S07":
        cz = lerp(1.02, 1.10, ease(u))
    elif sid == "S09":
        cz = lerp(1.0, 1.10, ease(u))
        tint, tint_a = "ff9820", 0.14
    elif sid == "S12":
        cz = lerp(1.03, 1.12, ease(u))
        tint, tint_a = "2b0e14", 0.18
    elif sid == "S15":
        cz = lerp(1.0, 1.09, ease(u))
    elif sid == "S17":
        cz = lerp(1.0, 1.12, ease(u))
    elif sid == "S18":
        cx, cy, cz = 960, lerp(530, 495, ease(u)), lerp(1.02, 1.14, ease(u))
    elif sid == "S20":
        cx = lerp(900, 1010, ease(u))
    elif sid == "S23":
        # Dynamic action shake on boulder impacts
        imp = abs(sin(u * pi * 5.0))
        cx = 960 + 14 * sin(t_local * 38.0) * (imp > 0.78)
        cy = 540 + 10 * cos(t_local * 44.0) * (imp > 0.78)
        cz = lerp(1.04, 1.10, u)
    elif sid == "S25":
        cz = lerp(1.0, 1.09, ease(u))
    elif sid == "S26":
        cx = lerp(890, 1040, ease(u))
    elif sid == "S28":
        tint, tint_a = "18162b", 0.30
    elif sid == "S29":
        tint, tint_a = "12142b", 0.18 * (1.0 - 0.55 * ease(u))
    elif sid == "S31":
        cz = lerp(1.06, 1.0, ease(u))
    elif sid == "S32":
        cz = lerp(1.0, 1.06, ease(u))
        if (dur - t_local) < 2.2:
            fade = max(fade, ease(1.0 - (dur - t_local) / 2.2))

    # 1. Backdrop layer with parallax
    draw_bg(canvas, p, bg_img, cx, cy, cz, blur_sigma=blur, tint=tint, tint_a=tint_a)

    # 2. Volumetric rays & screen glow BEFORE opaque characters (authentic V2 rule!)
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

    # 3. Foreground stage transform
    stage_push(canvas, cx, cy, cz)

    # --- SHOT-BY-SHOT CHOREOGRAPHY ---
    if sid == "S01":
        # Devotees pouring sesame oil on Shani's black stone idol & bowing with averted eyes
        oil = ease(min(1.0, u * 1.4)) * (1.0 - 0.15 * max(0.0, u - 0.75))
        draw_shani_idol(p, 960, 860, 1.18, t, oil_flow=oil, eye_glow=0.55 + 0.25 * sin(t * 2))
        bow = 16.0 * ease(u * 1.2)
        draw_actor(p, "devotee", cast["devotee"], 610, 875, t, scale=0.92, facing=1, action="pour", expr="calm", gaze=-0.8, lid=0.25, bow_deg=bow * 0.5, arm_target=(146, 56))
        # Animated pouring oil pot in devotee's hand
        p.push(792, 578 + 8 * sin(t * 2), 0.75, 42 * ease(u * 2))
        p.e(0, 0, 26, 20, "c78533", I, 2.0)
        p.pop()
        if oil > 0.1:
            p.l(816, 588, 956, 558, "ffbe33", 5.5, 0.82)
        draw_actor(p, "devotee", cast["devotee"], 1310, 875, t + 0.5, scale=0.90, facing=-1, action="namaskar", expr="calm", gaze=-1.0, lid=0.0, bow_deg=bow)
        fg_lamps(p, t, xs=(190, 1730), y=915, s=1.45)
        draw_particles(p, "gold", t, seed=101, count=26)

    elif sid == "S02":
        # Close-up of Shani idol & towering apparition of Lord Shani revealing
        rev = ease((u - 0.25) / 0.55)
        p.push(960, 740, 1.0 + 0.14 * rev)
        p.c.saveLayerAlpha(None, int(255 * (0.25 + 0.75 * rev)))
        draw_actor(p, "shani", cast["shani"], 0, 120, t, scale=1.22, facing=1, action="idle", expr="calm", gaze=1.0, lid=ease((u - 0.45) * 3.0), glow_eye="ffcf44", weapon_glow=rev)
        p.c.restore()
        p.pop()
        draw_shani_idol(p, 960, 910, 1.12, t, oil_flow=0.2, eye_glow=0.65 + 0.35 * rev)
        step_back = 70.0 * ease(u)
        draw_actor(p, "devotee", cast["devotee"], 520 - step_back, 895, t, scale=0.86, facing=1, action="namaskar", expr="fear", gaze=-1.0, lid=0.1, bow_deg=14)
        draw_actor(p, "devotee", cast["devotee"], 1400 + step_back, 895, t + 0.4, scale=0.86, facing=-1, action="namaskar", expr="fear", gaze=-1.0, lid=0.1, bow_deg=14)
        draw_particles(p, "dust", t, seed=102, count=30)

    elif sid == "S03":
        # Kings tremble, Ravana recoils before Shani's cosmic gaze
        pulse = max(0.0, sin(t * 3.9) * sin(t * 9.7))
        if pulse > 0.72:
            p.box(0, 0, W, H, "fff2c4", a=0.18 * (pulse - 0.72) / 0.28)
        draw_actor(p, "shani", cast["shani"], 540, 860, t, scale=1.18, facing=1, action="point", expr="anger", gaze=1.0, lid=1.0, glow_eye="ffae33", weapon_glow=0.9)
        # Dramatic gaze beam arcing toward Ravana
        beam_u = ease(u * 1.35)
        bx = lerp(615, 1280, beam_u)
        p.glow(600, 505, 80, "ffbe33", 0.5)
        p.l(600, 505, bx, 515, "ffcf44", 12.0, 0.32)
        p.l(600, 505, bx, 515, "fff8cc", 3.5, 0.75)
        # Recoiling ten-headed Ravana
        recoil = 45.0 * ease((u - 0.25) / 0.6)
        draw_actor(p, "ravana", cast["ravana"], 1340 + recoil, 865, t, scale=1.12, facing=-1, action="fear", expr="fear", gaze=-1.0, bow_deg=-8 * ease(u))
        draw_particles(p, "ember", t, seed=103, count=36)

    elif sid == "S04":
        # Fierce Shani dissolves softly into lonely rejected child Shani
        diss = ease(u * 1.15)
        if diss < 0.96:
            p.c.saveLayerAlpha(None, int(255 * (1.0 - diss)))
            draw_actor(p, "shani", cast["shani"], 960, 855, t, scale=1.22, facing=1, action="idle", expr="sad", glow_eye="9db4ff")
            p.c.restore()
        # Lonely child emerges clearly in luminous cool moonlight
        p.glow(960, 740, 290, "a5b4fc", 0.34)
        p.c.saveLayerAlpha(None, int(255 * min(1.0, 0.25 + diss * 1.1)))
        draw_actor(p, "shani_boy", cast["shani_boy"], 960, 885, t, scale=1.18, facing=1, action="idle", expr="sad", gaze=0.2, lid=0.78, bow_deg=12, shadow_rim="c7d2fe")
        p.c.restore()
        draw_particles(p, "dust", t, seed=104, count=30)

    elif sid == "S05":
        # Lord Surya rides his Golden Chariot pulled by 7 galloping horses across golden sky
        ride_x = lerp(520, 1180, ease(u))
        ride_y = 535 - 55 * sin(u * pi)
        draw_surya_chariot(p, ride_x, ride_y, 1.08, t, cast["surya"])
        draw_particles(p, "gold", t, seed=105, count=48)

    elif sid == "S06":
        # Surya blazing left, Sanjna shielding her burning eyes right
        p.glow(580, 495, 420, "ffbe33", 0.45 + 0.1 * sin(t * 5))
        draw_actor(p, "surya", cast["surya"], 580, 860, t, scale=1.10, facing=1, action="idle", expr="calm", weapon_glow=1.0)
        draw_actor(p, "sanjna", cast["sanjna"], 1240, 865, t, scale=1.02, facing=-1, action="shield", expr="grief", gaze=-1.0, lid=0.18, bow_deg=-8)
        for k in range(4):
            rad = ((t * 140 + k * 90) % 440) + 120
            p.e(580, 505, rad, rad, None, "ffe88a", 3.0, 0.35 * (1.0 - rad / 560))
        if u > 0.48:
            ka = ease((u - 0.48) / 0.35)
            p.c.saveLayerAlpha(None, int(190 * ka))
            draw_actor(p, "yama", cast["yama"], 1540, 895, t, scale=0.62, facing=-1, action="idle", expr="calm")
            draw_actor(p, "sanjna", cast["sanjna"], 1660, 895, t, scale=0.58, facing=-1, action="idle", expr="calm")
            p.c.restore()
        draw_particles(p, "sparks", t, seed=106, count=30)

    elif sid == "S07":
        # Sanjna brings her shadow to life — shadow peels off and rises into Chhaya Devi!
        split = ease((u - 0.12) / 0.65)
        draw_actor(p, "sanjna", cast["sanjna"], 720, 865, t, scale=1.05, facing=1, action="raise", expr="calm", gaze=1.0)
        sh_x = lerp(740, 1180, split)
        p.glow(sh_x, 650, 220, "9e7ed6", 0.36 * split)
        p.c.saveLayerAlpha(None, int(255 * max(0.05, split)))
        draw_actor(p, "chhaya", cast["chhaya"], sh_x, 865 + (1.0 - split) * 140, t, scale=1.05 * (0.4 + 0.6 * split), facing=-1, action="idle", expr="calm", shadow_rim="c5b3f2")
        p.c.restore()
        if 0.05 < split < 0.95:
            for k in range(5):
                p.l(720 + k * 24, 830, sh_x - 30 + k * 18, 660 + 20 * sin(t * 6 + k), "b39ddb", 4.0, 0.55 * sin(pi * split))
        draw_particles(p, "mist", t, seed=107, count=12, cy=780)

    elif sid == "S08":
        # Sanjna entrusts children to Chhaya, turns and departs unseen by Surya
        dep = ease((u - 0.32) / 0.62)
        draw_actor(p, "surya", cast["surya"], 460, 860, t, scale=1.06, facing=1, action="idle", expr="calm", gaze=1.0)
        draw_actor(p, "chhaya", cast["chhaya"], 940, 865, t, scale=1.02, facing=-1, action="namaskar", expr="calm", shadow_rim="c5b3f2")
        if dep < 0.98:
            p.c.saveLayerAlpha(None, int(255 * (1.0 - max(0.0, dep - 0.72) * 3.2)))
            draw_actor(p, "sanjna", cast["sanjna"], 1220 + dep * 460, 865, t, scale=1.0, facing=1, action="walk" if dep > 0.05 else "idle", expr="sad", walk_phase=t * 5.2)
            p.c.restore()
        draw_particles(p, "dust", t, seed=108, count=24)

    elif sid == "S09":
        # Chhaya performs fierce penance in blazing sun praying before radiant Shiva Lingam
        p.glow(960, 220, 340, "ffbe33", 0.45)
        draw_shiva_lingam(p, 1210, 880, 1.15, t, glow=0.85 + 0.25 * sin(t * 3))
        draw_actor(p, "chhaya", cast["chhaya"], 760, 900, t, scale=1.06, facing=1, action="meditate", expr="calm", lid=0.0, shadow_rim="d9c4ff")
        draw_particles(p, "ember", t, seed=109, count=38)

    elif sid == "S10":
        # Baby Shani born dark as amavasya night; Surya rejects him sharply!
        rej = ease((u - 0.35) / 0.45)
        draw_actor(p, "chhaya", cast["chhaya"], 700, 865, t, scale=1.02, facing=1, action="idle", expr="sad", gaze=1.0)
        draw_actor(p, "shani_boy", cast["shani_boy"], 910, 885, t, scale=0.88, facing=1, action="idle", expr="sad", gaze=1.0, bow_deg=8, shadow_rim="9fa8da")
        draw_actor(p, "surya", cast["surya"], 1290 + rej * 55, 860, t, scale=1.10, facing=1 if rej > 0.45 else -1, action="point" if rej > 0.3 else "idle", expr="anger", gaze=1.0)
        p.glow(910, 740, 160, "241c38", 0.42)
        draw_particles(p, "dust", t, seed=110, count=22)

    elif sid == "S11":
        # Chhaya favors Shani warmly, turns cold toward Yama
        draw_actor(p, "shani_boy", cast["shani_boy"], 580, 885, t, scale=0.92, facing=1, action="idle", expr="calm")
        draw_actor(p, "chhaya", cast["chhaya"], 820, 865, t, scale=1.02, facing=-1, action="bless", expr="smile")
        draw_actor(p, "yama", cast["yama"], 1320, 865, t, scale=1.06, facing=-1, action="idle", expr="anger", gaze=-1.0)
        draw_particles(p, "dust", t, seed=111, count=18)

    elif sid == "S12":
        # Yama raises foot in anger; Chhaya casts crimson curse bolt!
        strike = ease((u - 0.32) / 0.30)
        draw_actor(p, "chhaya", cast["chhaya"], 640, 865, t, scale=1.04, facing=1, action="curse", expr="anger", glow_eye="ff6b6b", shadow_rim="e040fb")
        draw_actor(p, "yama", cast["yama"], 1280, 865, t, scale=1.08, facing=-1, action="kick" if u < 0.65 else "fear", expr="anger" if u < 0.5 else "grief")
        if 0.25 < u < 0.85:
            bx = lerp(795, 1185, strike)
            by = lerp(615, 765, strike)
            p.glow(bx, by, 76, "ff3d3d", 0.72)
            p.l(795, 615, bx, by, "ff4242", 12.0, 0.78)
            p.l(795, 615, bx, by, "fff2b8", 4.0, 0.92)
            if strike > 0.85:
                p.e(1185, 765, (u - 0.6) * 420, (u - 0.6) * 280, None, "ff5533", 5.0, max(0.0, 1.0 - (u - 0.6) * 3.5))
        draw_particles(p, "ember", t, seed=112, count=30)

    elif sid == "S13":
        # Weeping Yama kneels before Surya; Surya confronts Chhaya — shadow cracks revealing truth
        draw_actor(p, "yama", cast["yama"], 520, 875, t, scale=0.98, facing=1, action="kneel", expr="grief")
        draw_actor(p, "surya", cast["surya"], 920, 860, t, scale=1.10, facing=1, action="point", expr="anger", weapon_glow=0.8)
        draw_actor(p, "chhaya", cast["chhaya"], 1360, 865, t, scale=1.02, facing=-1, action="fear", expr="fear", shadow_rim="e0c3ff")
        if u > 0.52:
            ka = ease((u - 0.52) / 0.3)
            for k in range(6):
                ang = k * pi / 3 + t * 0.8
                p.l(1360, 680, 1360 + 180 * ka * cos(ang), 680 + 180 * ka * sin(ang), "d7b3ff", 3.5, 0.72 * (1.0 - 0.4 * ka))
        draw_particles(p, "sparks", t, seed=113, count=26)

    elif sid == "S14":
        # Surya finds Sanjna disguised as a graceful golden-brown Mare in misty forest
        draw_actor(p, "surya", cast["surya"], 580 + 90 * ease(u), 860, t, scale=1.05, facing=1, action="walk" if u < 0.7 else "idle", expr="calm", walk_phase=t * 4.5, weapon_glow=0.45)
        draw_horse(p, 1270, 755, 1.38, t, coat="d9a86c", mane="f2d399", gallop=0.0, facing=-1)
        p.glow(1270, 740, 180, "ffe89e", 0.25)
        draw_particles(p, "petals", t, seed=114, count=22)
        draw_particles(p, "mist", t, seed=115, count=10, cy=780)

    elif sid == "S15":
        # Vishwakarma trims Surya's radiance on cosmic wheel -> Sudarshana Chakra, Trishula, Vel!
        draw_actor(p, "vishwakarma", cast["vishwakarma"], 560, 865, t, scale=1.08, facing=1, action="raise", expr="calm")
        draw_actor(p, "surya", cast["surya"], 1360, 865, t, scale=1.04, facing=-1, action="idle", expr="calm", weapon_glow=0.7)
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
        # Joyful warm reunion left; smooth cool shadow gradient isolates lonely Young Shani right!
        p.glow(680, 680, 440, "ffcf66", 0.28)
        draw_actor(p, "surya", cast["surya"], 490, 865, t, scale=1.04, facing=1, action="idle", expr="smile", weapon_glow=0.5)
        draw_actor(p, "sanjna", cast["sanjna"], 710, 865, t, scale=1.00, facing=-1, action="namaskar", expr="smile")
        draw_actor(p, "yama", cast["yama"], 900, 875, t, scale=0.88, facing=-1, action="idle", expr="smile")
        # Soft horizontal shadow gradient veil (no hard seam!)
        sh_p = sk.Paint()
        sh_p.setShader(sk.GradientShader.MakeLinear(
            [(980, 0), (1320, 0)], [col("14142b", 0.0), col("14142b", 0.62)]
        ))
        canvas.drawRect(sk.Rect.MakeXYWH(980, 0, 940, H), sh_p)
        p.glow(1450, 740, 210, "8c9eff", 0.26)
        draw_actor(p, "shani_boy", cast["shani_boy"], 1450, 885, t, scale=1.04, facing=-1, action="idle", expr="sad", gaze=-1.0, bow_deg=14, shadow_rim="a5b4fc")
        draw_particles(p, "dust", t, seed=117, count=24)

    elif sid == "S17":
        # Young Shani walks onto Kashi stone terrace & meditates through rapid sun/moon year cycles
        for k in range(3):
            ang = pi + (t * 0.95 + k * 2.1) % pi
            sx = 960 + 540 * cos(ang)
            sy = 420 + 260 * sin(ang)
            if k == 0:
                p.glow(sx, sy, 68, "ffcf44", 0.6)
                p.e(sx, sy, 22, 22, "ffe382", G, 2.0)
            else:
                p.glow(sx, sy, 48, "cde6ff", 0.45)
                p.e(sx, sy, 17, 17, "eef6ff", None)
        if u < 0.35:
            wu = u / 0.35
            draw_actor(p, "shani_boy", cast["shani_boy"], lerp(320, 960, ease(wu)), 855, t, scale=0.98, facing=1, action="walk", expr="calm", walk_phase=t * 5.6, shadow_rim="a5b4fc")
        else:
            draw_actor(p, "shani_boy", cast["shani_boy"], 960, 865, t, scale=1.08, facing=1, action="meditate", expr="calm", lid=0.0, shadow_rim="a5b4fc")
            p.glow(960, 710, 220, "8fa8ff", 0.30 + 0.08 * sin(t * 2.5))
        draw_particles(p, "gold", t, seed=118, count=28)

    elif sid == "S18":
        # Lord Shiva manifests in radiant cyan-gold light & bestows golden Scales of Justice!
        man = ease(min(1.0, u * 1.45))
        p.glow(680, 560, 420, "80d8ff", 0.38 * man)
        p.c.saveLayerAlpha(None, int(255 * man))
        draw_actor(p, "shiva", cast["shiva"], 640, 865, t, scale=1.18, facing=1, action="bless", expr="calm", third_eye=(u > 0.35), weapon_glow=1.0)
        p.c.restore()
        draw_actor(p, "shani", cast["shani"], 1270, 875, t, scale=1.06, facing=-1, action="kneel", expr="calm", bow_deg=12, glow_eye="d9e6ff")
        sc_u = ease((u - 0.30) / 0.50)
        if sc_u > 0.02:
            draw_scales(p, 960, lerp(280, 505, sc_u), 1.05 * sc_u, t, tilt_deg=8.0 * (1.0 - sc_u), glow=sc_u)
        draw_particles(p, "gold", t, seed=119, count=40)

    elif sid == "S19":
        # Impartial Lord of Justice Shani balanced beneath the golden Scales
        draw_scales(p, 960, 315, 1.12, t, tilt_deg=1.5 * sin(t * 1.2), glow=1.0)
        draw_actor(p, "shani", cast["shani"], 960, 870, t, scale=1.16, facing=1, action="hold", expr="calm", glow_eye="ffcf4a", weapon_glow=0.85)
        draw_actor(p, "devotee", cast["devotee"], 490, 885, t, scale=0.86, facing=1, action="namaskar", expr="calm")
        draw_actor(p, "vikramaditya", cast["vikramaditya"], 1430, 880, t, scale=0.86, facing=-1, action="namaskar", expr="calm")
        draw_particles(p, "gold", t, seed=120, count=34)

    elif sid == "S20":
        # Shanaishchara enthroned among Navagrahas, riding his flapping Crow slowly across cosmos!
        p.push(960, 540, 1.0, t * 5.0)
        p.e(0, 0, 390, 390, None, "e9c46a", 2.4, 0.36)
        for k in range(9):
            a = 2 * pi * k / 9
            p.e(390 * cos(a), 390 * sin(a), 16 if k == 6 else 10, 16 if k == 6 else 10, "ffcf44" if k == 6 else "b8c4ff", None, 1.0, 0.78)
        p.pop()
        fx = lerp(580, 1320, ease(u))
        fy = 550 + 24 * sin(t * 1.6)
        p.glow(fx, fy - 40, 260, "7c88d8", 0.36)
        draw_crow(p, fx, fy + 48, 2.2, t, wing_speed=5.2, facing=1)
        draw_actor(p, "shani", cast["shani"], fx - 12, fy + 25, t, scale=0.96, facing=1, action="sit", expr="calm", glow_eye="ffcf4a", weapon_glow=0.85, shadow_rim="a5b4fc")
        draw_particles(p, "stars", t, seed=121, count=64)

    elif sid == "S21":
        # Night meditation chamber: Shani eyes shut; wife approaches, waits, raises arm in angry curse!
        draw_actor(p, "shani", cast["shani"], 660, 885, t, scale=1.08, facing=1, action="meditate", expr="calm", lid=0.0)
        p.glow(660, 720, 180, "7c88d8", 0.25 + 0.08 * sin(t * 2))
        if u < 0.28:
            wx = lerp(1520, 1210, ease(u / 0.28))
            draw_actor(p, "shani_wife", cast["shani_wife"], wx, 875, t, scale=1.02, facing=-1, action="walk", expr="calm", walk_phase=t * 4.5)
        elif u < 0.68:
            draw_actor(p, "shani_wife", cast["shani_wife"], 1210, 875, t, scale=1.02, facing=-1, action="idle", expr="sad", gaze=-1.0)
        else:
            cu = ease((u - 0.68) / 0.28)
            draw_actor(p, "shani_wife", cast["shani_wife"], 1210, 875, t, scale=1.02, facing=-1, action="curse", expr="anger", glow_eye="ff6b6b")
            p.glow(1065, 620, 120 * cu, "ff4242", 0.55 * cu)
            p.l(1065, 620, lerp(1065, 740, cu), 670, "ff5533", 8.0, 0.68 * cu)
        fg_lamps(p, t, xs=(250, 1670), y=910, s=1.35)
        draw_particles(p, "dust", t, seed=122, count=20)

    elif sid == "S22":
        # Mighty Hanuman wraps his long curling tail tightly around Shani at Ram Setu
        coil = ease(u * 1.25)
        tail_pts = [(-32, 146)]
        for i in range(1, 18):
            f = i / 17.0
            if f < 0.55:
                ff = f / 0.55
                tx = lerp(-32, 470, ff)
                ty = 146 + 90 * sin(ff * pi)
            else:
                ff = (f - 0.55) / 0.45
                ang = ff * pi * 3.5 * coil
                tx = 470 + 72 * cos(ang)
                ty = 115 + 72 * sin(ang)
            tail_pts.append((tx, ty))
        draw_actor(p, "hanuman", cast["hanuman"], 680, 895, t, scale=1.18, facing=1, action="hold", expr="anger", tail_pts=tail_pts, weapon_glow=0.8)
        draw_actor(p, "shani", cast["shani"], 1220, 895, t, scale=1.02, facing=-1, action="pain", expr="fear")
        for k in range(3):
            p.e(1220, 710 + k * 28, 62, 12, None, "d96832", 14.0, coil)
            p.e(1220, 710 + k * 28, 62, 12, None, I, 2.5, coil)
        draw_particles(p, "ember", t, seed=123, count=28)

    elif sid == "S23":
        # Dynamic kinetic action: Hanuman leaps along shore slamming Shani (ONE continuous tail!)
        hop = abs(sin(u * pi * 4.0))
        hx = lerp(450, 1260, u)
        hy = 925 - 125 * hop
        sx = hx - 255 + 48 * sin(t_local * 9.0)
        sy = 925 - 48 * hop
        # Single continuous curved orange tail connecting Hanuman's hip directly to Shani's waist coil
        tp = sk.Path()
        tp.moveTo(hx - 28, hy - 185)
        tp.quadTo((hx + sx) * 0.5, hy - 95 + 40 * hop, sx + 12, sy - 165)
        p.c.drawPath(tp, paint(I, 21.0, 1.0))
        p.c.drawPath(tp, paint("d96832", 14.0, 1.0))
        draw_actor(p, "shani", cast["shani"], sx, sy, t, scale=0.95, facing=1, action="pain", expr="grief", bow_deg=-26 - 14 * sin(t_local * 8.0))
        for k in range(2):
            p.e(sx + 4, sy - 175 + k * 22, 54, 10, None, "d96832", 12.0, 1.0)
            p.e(sx + 4, sy - 175 + k * 22, 54, 10, None, I, 2.2, 1.0)
        draw_actor(p, "hanuman", cast["hanuman"], hx, hy, t, scale=1.16, facing=1, action="run", expr="anger", walk_phase=t * 9.5, weapon_glow=0.9, tail_pts=[])
        if hop < 0.25:
            p.glow(sx, sy - 30, 145, "ffb74d", 0.72)
            p.e(sx, sy - 20, 105, 38, None, "ffe285", 5.5, 0.78)
        draw_particles(p, "sparks", t, seed=124, count=52)

    elif sid == "S24":
        # Hanuman gently pours soothing golden sesame oil; Shani vows; devotees worship Hanuman & offer oil!
        if u < 0.56:
            draw_actor(p, "hanuman", cast["hanuman"], 710, 895, t, scale=1.14, facing=1, action="pour", expr="smile", arm_target=(138, 66))
            draw_actor(p, "shani", cast["shani"], 1190, 900, t, scale=1.02, facing=-1, action="namaskar", expr="calm", bow_deg=12)
            p.l(882, 608, 1140, 652, "ffbe33", 6.5, 0.85)
            p.glow(1140, 652, 65, "ffcf44", 0.55)
        else:
            # Radiant Hanuman emblem behind the idol showing why Saturday devotees pray to Hanuman!
            p.glow(960, 420, 250, "ff9e33", 0.34)
            p.c.saveLayerAlpha(None, 165)
            draw_actor(p, "hanuman", cast["hanuman"], 960, 640, t, scale=0.88, facing=1, action="bless", expr="smile", weapon_glow=0.9)
            p.c.restore()
            draw_shani_idol(p, 960, 905, 1.12, t, oil_flow=0.95, eye_glow=0.65)
            draw_actor(p, "devotee", cast["devotee"], 560, 895, t, scale=0.90, facing=1, action="namaskar", expr="calm")
            draw_actor(p, "devotee", cast["devotee"], 1360, 895, t, scale=0.90, facing=-1, action="namaskar", expr="calm")
        draw_particles(p, "gold", t, seed=125, count=36)

    elif sid == "S25":
        # Grand court of Ujjain — proud King Vikramaditya mocks Shani under Shani's cold gaze
        draw_actor(p, "vikramaditya", cast["vikramaditya"], 700, 865, t, scale=1.10, facing=1, action="raise", expr="smile", weapon_glow=0.45)
        draw_actor(p, "devotee", cast["devotee"], 390, 875, t, scale=0.84, facing=1, action="idle", expr="calm")
        su = ease((u - 0.30) / 0.45)
        if su > 0.04:
            p.glow(1170, 610, 260, "7c88d8", 0.32 * su)
            p.c.saveLayerAlpha(None, int(245 * su))
            draw_actor(p, "shani", cast["shani"], 1170, 840, t, scale=1.22, facing=-1, action="idle", expr="anger", glow_eye="9db4ff", weapon_glow=0.85, shadow_rim="a5b4fc")
            p.c.restore()
        draw_particles(p, "dust", t, seed=126, count=24)

    elif sid == "S26":
        # Stranger brings wild black horse; Vikramaditya rides furiously & horse vanishes in violet smoke!
        if u < 0.32:
            draw_actor(p, "stranger", cast["stranger"], 560, 865, t, scale=1.04, facing=1, action="idle", expr="calm")
            draw_horse(p, 1020, 748, 1.32, t, coat="1f1c2b", mane="0f0c18", gallop=0.0, facing=1)
            draw_actor(p, "vikramaditya", cast["vikramaditya"], 1360, 865, t, scale=1.02, facing=-1, action="idle", expr="smile")
        elif u < 0.78:
            ru = (u - 0.32) / 0.46
            hx = lerp(420, 1480, ru)
            draw_horse(p, hx, 740, 1.35, t, coat="1f1c2b", mane="0f0c18", gallop=1.0, facing=1)
            draw_actor(p, "vikramaditya", cast["vikramaditya"], hx - 12, 708, t, scale=0.78, facing=1, action="sit", expr="fear")
        else:
            su = (u - 0.78) / 0.22
            draw_horse(p, 1280, 745, 1.32, t, coat="1f1c2b", mane="0f0c18", gallop=0.2, facing=1, smoke_out=su)
            for k in range(8):
                p.glow(1280 + 70 * sin(k * 1.9 + t), 720 - k * 25 * su, 140 * (0.5 + su), "7c5ea8", 0.32 * (1.0 - su * 0.4))
            draw_actor(p, "vikramaditya", cast["vikramaditya"], 880, 875, t, scale=1.02, facing=1, action="fear", expr="fear")
        draw_particles(p, "mist", t, seed=127, count=14, cy=810)

    elif sid == "S27":
        # Ruby necklace vanishes mysteriously; royal guards seize shocked Vikramaditya
        na = max(0.0, 1.0 - ease((u - 0.14) / 0.36))
        draw_necklace(p, 960, 425 - (1.0 - na) * 40, 1.48, alpha=na, t=t)
        draw_actor(p, "vikramaditya", cast["vikramaditya"], 960, 875, t, scale=1.05, facing=1, action="fear", expr="fear")
        gu = ease((u - 0.28) / 0.55)
        draw_actor(p, "guard", cast["guard"], lerp(280, 650, gu), 875, t, scale=1.02, facing=1, action="walk" if gu < 0.9 else "idle", expr="anger", walk_phase=t * 5.0)
        draw_actor(p, "guard", cast["guard"], lerp(1640, 1270, gu), 875, t, scale=1.02, facing=-1, action="walk" if gu < 0.9 else "idle", expr="anger", walk_phase=t * 5.0)
        fg_lamps(p, t, xs=(190, 1730), y=920, s=1.35)

    elif sid == "S28":
        # Humbled Vikramaditya (no crown, draped shawl) turns the giant oil-press wheel!
        ang = t * 1.45
        draw_oil_press(p, 960, 890, 1.18, t, turn_angle=ang)
        vx = 960 + 255 * cos(ang)
        draw_actor(p, "vikramaditya", cast["vikramaditya"], vx, 896, t, scale=0.94, facing=-1 if sin(ang) < 0 else 1, action="idle", expr="sad", humbled=True, bow_deg=12)
        for k in range(2):
            ma = pi + (t * 0.8 + k * pi) % pi
            mx, my = 960 + 560 * cos(ma), 350 + 210 * sin(ma)
            p.e(mx, my, 18, 18, "ffdf82" if k == 0 else "e8f2ff", None, a=0.72)
        draw_particles(p, "dust", t, seed=128, count=22)

    elif sid == "S29":
        # Magical midnight song: golden sound waves ripple & bright oil lamps ignite across Ujjain!
        draw_actor(p, "vikramaditya", cast["vikramaditya"], 640, 885, t, scale=0.98, facing=1, action="idle", expr="calm", humbled=True, bow_deg=-6)
        for k in range(5):
            ph = (t * 0.65 + k * 0.2) % 1.0
            p.e(640, 620, 80 + ph * 860, 50 + ph * 520, None, "ffd166", 4.0, 0.65 * (1.0 - ph))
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
            draw_actor(p, "princess", cast["princess"], lerp(1520, 1280, pa), 875, t, scale=1.04, facing=-1, action="namaskar", expr="smile")
            p.c.restore()
        draw_particles(p, "gold", t, seed=129, count=48)

    elif sid == "S30":
        # Selfless king prays for others -> Shani blesses & restores crown, necklace & kingdom!
        rest = ease((u - 0.42) / 0.38)
        draw_actor(p, "shani", cast["shani"], 640, 860, t, scale=1.18, facing=1, action="bless", expr="smile", glow_eye="ffcf4a", weapon_glow=1.0)
        draw_actor(p, "vikramaditya", cast["vikramaditya"], 1240, 875, t, scale=1.06, facing=-1, action="kneel" if rest < 0.7 else "namaskar", expr="smile" if rest > 0.5 else "calm", humbled=(rest < 0.45))
        if 0.25 < u < 0.9:
            p.glow(1240, 680, 260 * rest, "ffcf44", 0.55 * rest)
            draw_necklace(p, 1240, lerp(300, 610, rest), 0.98, alpha=rest, t=t)
        draw_particles(p, "gold", t, seed=130, count=52)

    elif sid == "S31":
        # Golden-ringed Saturn -> smooth pull-out showing slow 29.5-year solar orbit!
        draw_particles(p, "stars", t, seed=131, count=90)
        if u < 0.38:
            su = ease(u / 0.38)
            draw_saturn(p, 960, 520, lerp(165, 195, su), t, glow=1.2)
        else:
            zu = ease((u - 0.38) / 0.55)
            draw_solar_orrery(p, 960, 540, t, zu)

    elif sid == "S32":
        # Ancient Indian astronomers at stone observatory terrace gazing up at Saturn!
        draw_particles(p, "stars", t, seed=132, count=95)
        draw_saturn(p, 960, 310, 96, t, glow=1.3)
        p.box(0, 825, W, 260, "1c1524", I, 2.0)
        p.l(0, 825, W, 825, G, 3.5, 0.85)
        p.l(0, 845, W, 845, G, 1.5, 0.45)
        p.e(960, 820, 420, 120, None, G, 4.0, 0.32)
        for sx in (340, 1580):
            p.e(sx, 710, 105, 105, None, G, 6.0, 0.65)
            p.e(sx, 710, 105, 34, None, G, 3.5, 0.55)
            p.l(sx, 600, sx, 825, G, 6.0, 0.65)
        draw_actor(p, "astronomer", cast["astronomer"], 640, 845, t, scale=0.96, facing=1, action="raise", expr="calm", gaze=1.0, arm_target=(102, -32))
        draw_actor(p, "devotee", cast["devotee"], 1280, 845, t, scale=0.94, facing=-1, action="namaskar", expr="calm", gaze=-1.0)
        draw_particles(p, "gold", t, seed=133, count=28)

    canvas.restore()

    # 4. Fixed-seed film grain, cinematic vignette & fade
    draw_grade(p, W, H, vig_alpha=0.45 if sid not in ("S05", "S06", "S15") else 0.32, fade=fade)
