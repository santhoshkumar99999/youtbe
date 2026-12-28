"""32 Bespoke Choreographed Shot Renderers for Shani Saga (v2 — video-review polish pass).
All bugs identified during full video playback have been fixed:
- S01: Proper brass oil pot above idol pouring curved gravity-fed oil arc
- S03: Mythic crackling gaze wave (no laser) + trembling Ravana crowns
- S05: 7 majestic sculpted solar stallions pulling golden chariot
- S06: Natural curved brow-shield pose + ALL 3 children (Manu, Yama, Yamuna)
- S07: Soft swirling violet shadow mist wisps (no scratch lines)
- S08: Chhaya faces Sanjna during handoff, turns to Surya after departure
- S10: Chhaya cradles NEWBORN swaddled baby Shani (not an 8-year-old boy)
- S12: Articulated Yama kick leg + curved crimson curse bolt
- S14: Graceful sculpted golden-brown Mare in misty forest
- S15: Vishwakarma chisel angled into spinning solar wheel
- S17-S19: Grounded on Kashi stone terrace foreground (NOT standing on river water!)
- S18: Begins with Boy Shani transforming into Adult Shani on Shiva's boon
- S20: Luminous slate-indigo feathered Crow wings with gold rim highlights
- S21: Swirling crimson curse aura (no laser into face) + lamp resting cleanly
- S22: Single continuous orange tail wrapping Shani (no floating hoops, clean mace)
- S23: Shani tilted ~60 deg & dragged low across boulders with sparks + shoulder mace
- S24: Ornate brass oil pot in Hanuman's hand; second half cuts cleanly to bg_shani_shrine!
- S25: Carved golden royal throne behind Vikramaditya
- S26: Full-sized black stallion, leaning rider gripping reins (no sword!), smoke vanish
- S27: Gleaming ruby necklace on side pedestal (visible until vanish); bronze-helmet guards
- S28: 2.5D depth-sorted elliptical oil-press walk at dignified 7.5-year pace
- S29: Expressive draped shawl with raised singing arm (no barrel) + clean Princess framing
- S30: Dignified kneeling posture with visible legs -> golden restoration + crown + necklace
- S31: Tighter solar system orrery scale so Saturn & rings never clip frame edges
- S32: Distinct white-turban scholar with scroll + gentle fade to black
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
    """Mythic crackling curved energy wave (replaces stiff laser straight lines!)."""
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
    # Pulled cleanly inside 1920x1080 so Saturn + rings NEVER clip the right edge!
    p.push(cx, cy, lerp(1.45, 0.78, zoom_out))
    p.glow(0, 0, 210, "ffbe33", 0.65)
    p.sun_disc(0, 0, 68, 24, "f5b83e", "fff6bd", "b8551a")
    orbits = [
        (135, 56, 1.9, "c4a484", 10),
        (205, 86, 1.35, "e6c38d", 14),
        (285, 118, 1.0, "4a90b8", 16),
        (365, 152, 0.72, "cf5c36", 13),
        (465, 198, 0.36, "d9aa73", 28),
        (600, 250, 0.14, "e8c474", 40),  # Saturn — majestically slow, always inside frame!
    ]
    for rx, ry, spd, col_p, pr in orbits:
        p.e(0, 0, rx, ry, None, "f5d990", 1.8, 0.34 if rx < 580 else 0.75)
        ang = t * spd + rx * 0.015
        px, py = rx * cos(ang), ry * sin(ang)
        if rx == 600:
            draw_saturn(p, px, py, pr, t, glow=1.18)
        else:
            p.e(px, py, pr, pr, col_p, I, 1.5)
    p.pop()


def render_shot_frame(canvas: sk.Canvas, shot: dict, t_local: float, bg_img: sk.Image, cast: dict, extra_bg: sk.Image = None):
    sid = shot["shot_id"]
    dur = max(0.1, shot["duration"])
    u = max(0.0, min(1.0, t_local / dur))
    t = shot["start"] + t_local
    p = Pen(canvas)

    cx = 960.0
    cy = lerp(540, 520, u)
    cz = lerp(1.0, 1.06, ease(u))
    blur = 0.0
    tint, tint_a = None, 0.0
    fade = 0.0

    if sid == "S01":
        fade = max(0.0, 1.0 - t_local / 0.85)
    elif shot.get("transition") == "fade" and (dur - t_local) < 0.75:
        fade = ease(1.0 - (dur - t_local) / 0.75)
    if t_local < 0.35 and sid != "S01":
        fade = max(fade, 1.0 - t_local / 0.35)

    # Active backdrop switching for S24 (Ram Setu -> Shani Shrine!)
    active_bg = bg_img
    if sid == "S24" and u >= 0.56 and extra_bg is not None:
        active_bg = extra_bg

    if sid == "S01":
        cz = lerp(1.0, 1.08, ease(u))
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
        cx = lerp(900, 1020, ease(u))
        cz = lerp(1.0, 1.07, ease(u))
    elif sid == "S06":
        cz = lerp(1.02, 1.08, ease(u))
        tint, tint_a = "ffaa22", 0.08
    elif sid == "S09":
        cz = lerp(1.0, 1.09, ease(u))
        tint, tint_a = "ff9820", 0.14
    elif sid == "S12":
        cz = lerp(1.03, 1.10, ease(u))
        tint, tint_a = "2b0e14", 0.18
    elif sid == "S17":
        cz = lerp(1.0, 1.08, ease(u))
    elif sid == "S18":
        cx, cy, cz = 960, lerp(530, 505, ease(u)), lerp(1.01, 1.10, ease(u))
    elif sid == "S20":
        cx = lerp(910, 1010, ease(u))
    elif sid == "S23":
        imp = abs(sin(u * pi * 4.0))
        cx = 960 + 12 * sin(t_local * 34.0) * (imp < 0.28)
        cy = 540 + 9 * cos(t_local * 40.0) * (imp < 0.28)
        cz = lerp(1.03, 1.08, u)
    elif sid == "S26":
        cx = lerp(900, 1020, ease(u))
    elif sid == "S28":
        tint, tint_a = "18162b", 0.30
    elif sid == "S29":
        tint, tint_a = "12142b", 0.18 * (1.0 - 0.55 * ease(u))
    elif sid == "S31":
        cz = lerp(1.05, 1.0, ease(u))
    elif sid == "S32":
        cz = lerp(1.0, 1.05, ease(u))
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

    # --- SHOT-BY-SHOT V2 CHOREOGRAPHY ---
    if sid == "S01":
        oil = ease(min(1.0, u * 1.4)) * (1.0 - 0.15 * max(0.0, u - 0.75))
        draw_shani_idol(p, 960, 870, 1.16, t, oil_flow=oil, eye_glow=0.55 + 0.25 * sin(t * 2))
        bow = 14.0 * ease(u * 1.2)
        draw_actor(p, "devotee", cast["devotee"], 745, 880, t, scale=0.92, facing=1, action="raise", expr="calm", gaze=-0.8, lid=0.25, bow_deg=bow * 0.4, arm_target=(128, -4))
        # Ornate brass oil kalasha tilted cleanly ABOVE the stone idol, pouring straight DOWN!
        pot_x, pot_y = 875, 515 + 6 * sin(t * 2)
        draw_oil_pot(p, pot_x, pot_y, 0.78, tilt_deg=118.0, pour=oil, t=t)
        if oil > 0.08:
            # Curved gravity-fed oil arc into the top of Shani's stone!
            ap = sk.Path()
            ap.moveTo(pot_x + 28, pot_y + 12)
            ap.quadTo(935, 520, 956, 565)
            p.c.drawPath(ap, paint("ffbe33", 6.5 * oil, 0.85))
            p.c.drawPath(ap, paint(Y, 2.2 * oil, 0.9))
        draw_actor(p, "devotee", cast["devotee"], 1275, 880, t + 0.5, scale=0.90, facing=-1, action="namaskar", expr="calm", gaze=-1.0, lid=0.0, bow_deg=bow)
        fg_lamps(p, t, xs=(190, 1730), y=915, s=1.45)
        draw_particles(p, "gold", t, seed=101, count=26)

    elif sid == "S02":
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
        pulse = max(0.0, sin(t * 3.9) * sin(t * 9.7))
        if pulse > 0.72:
            p.box(0, 0, W, H, "fff2c4", a=0.18 * (pulse - 0.72) / 0.28)
        draw_actor(p, "shani", cast["shani"], 540, 860, t, scale=1.18, facing=1, action="point", expr="anger", gaze=1.0, lid=1.0, glow_eye="ffae33", weapon_glow=0.9)
        beam_u = ease(u * 1.35)
        bx = lerp(615, 1260, beam_u)
        p.glow(600, 505, 85, "ffbe33", 0.55)
        draw_energy_arc(p, 600, 505, bx, 515, t, color="ffbe33", core="fff8cc", width=7.5, alpha=0.82, waves=3.5)
        recoil = 48.0 * ease((u - 0.25) / 0.6)
        draw_actor(p, "ravana", cast["ravana"], 1340 + recoil, 865, t, scale=1.12, facing=-1, action="fear", expr="fear", gaze=-1.0, bow_deg=-8 * ease(u))
        draw_particles(p, "ember", t, seed=103, count=36)

    elif sid == "S04":
        diss = ease(u * 1.15)
        if diss < 0.96:
            p.c.saveLayerAlpha(None, int(255 * (1.0 - diss)))
            draw_actor(p, "shani", cast["shani"], 960, 855, t, scale=1.22, facing=1, action="idle", expr="sad", glow_eye="9db4ff")
            p.c.restore()
        p.glow(960, 740, 290, "a5b4fc", 0.34)
        p.c.saveLayerAlpha(None, int(255 * min(1.0, max(0.0, (diss - 0.15) * 1.35))))
        draw_actor(p, "shani_boy", cast["shani_boy"], 960, 885, t, scale=1.18, facing=1, action="idle", expr="sad", gaze=0.2, lid=0.78, bow_deg=12, shadow_rim="c7d2fe")
        p.c.restore()
        draw_particles(p, "dust", t, seed=104, count=30)

    elif sid == "S05":
        ride_x = lerp(490, 1140, ease(u))
        ride_y = 535 - 52 * sin(u * pi)
        draw_surya_chariot(p, ride_x, ride_y, 1.06, t, cast["surya"])
        draw_particles(p, "gold", t, seed=105, count=48)

    elif sid == "S06":
        p.glow(580, 495, 420, "ffbe33", 0.45 + 0.1 * sin(t * 5))
        draw_actor(p, "surya", cast["surya"], 580, 860, t, scale=1.10, facing=1, action="idle", expr="calm", weapon_glow=1.0)
        draw_actor(p, "sanjna", cast["sanjna"], 1190, 865, t, scale=1.02, facing=-1, action="shield", expr="grief", gaze=-1.0, lid=0.18, bow_deg=-6)
        for k in range(4):
            rad = ((t * 140 + k * 90) % 440) + 120
            p.e(580, 505, rad, rad, None, "ffe88a", 3.0, 0.35 * (1.0 - rad / 560))
        # ALL 3 children (Vaivasvata Manu, Yama, Yamuna) appearing softly!
        if u > 0.45:
            ka = ease((u - 0.45) / 0.35)
            p.c.saveLayerAlpha(None, int(205 * ka))
            draw_actor(p, "devotee", cast["devotee"], 1445, 895, t, scale=0.58, facing=-1, action="idle", expr="calm", variant="scholar")
            draw_actor(p, "yama", cast["yama"], 1565, 895, t, scale=0.60, facing=-1, action="idle", expr="calm", no_weapon=True)
            draw_actor(p, "sanjna", cast["sanjna"], 1690, 895, t, scale=0.56, facing=-1, action="idle", expr="calm")
            p.c.restore()
        draw_particles(p, "sparks", t, seed=106, count=30)

    elif sid == "S07":
        split = ease((u - 0.12) / 0.65)
        draw_actor(p, "sanjna", cast["sanjna"], 720, 865, t, scale=1.05, facing=1, action="raise", expr="calm", gaze=1.0)
        sh_x = lerp(740, 1180, split)
        p.glow(sh_x, 650, 220, "9e7ed6", 0.38 * split)
        # Soft swirling violet shadow mist wisps (replacing scratch lines!)
        if 0.05 < split < 0.96:
            for k in range(6):
                wx = lerp(740, sh_x, k / 5.0)
                wy = 790 - 95 * sin((k / 5.0) * pi) + 18 * sin(t * 4.0 + k)
                p.glow(wx, wy, 78, "b39ddb", 0.28 * sin(pi * split))
        p.c.saveLayerAlpha(None, int(255 * max(0.05, split)))
        draw_actor(p, "chhaya", cast["chhaya"], sh_x, 865 + (1.0 - split) * 140, t, scale=1.05 * (0.4 + 0.6 * split), facing=-1, action="idle", expr="calm", shadow_rim="c5b3f2")
        p.c.restore()
        draw_particles(p, "mist", t, seed=107, count=12, cy=780)

    elif sid == "S08":
        dep = ease((u - 0.32) / 0.62)
        draw_actor(p, "surya", cast["surya"], 460, 860, t, scale=1.06, facing=1, action="idle", expr="calm", gaze=1.0)
        # Chhaya faces Sanjna while receiving vow, then turns smoothly left toward Surya!
        ch_face = 1 if u < 0.55 else -1
        draw_actor(p, "chhaya", cast["chhaya"], 940, 865, t, scale=1.02, facing=ch_face, action="namaskar", expr="calm", shadow_rim="c5b3f2")
        if dep < 0.98:
            p.c.saveLayerAlpha(None, int(255 * (1.0 - max(0.0, dep - 0.72) * 3.2)))
            draw_actor(p, "sanjna", cast["sanjna"], 1240 + dep * 460, 865, t, scale=1.0, facing=1, action="walk" if dep > 0.05 else "idle", expr="sad", walk_phase=t * 4.6)
            p.c.restore()
        draw_particles(p, "dust", t, seed=108, count=24)

    elif sid == "S09":
        p.glow(960, 220, 340, "ffbe33", 0.45)
        draw_shiva_lingam(p, 1210, 880, 1.15, t, glow=0.85 + 0.25 * sin(t * 3))
        draw_actor(p, "chhaya", cast["chhaya"], 760, 900, t, scale=1.06, facing=1, action="meditate", expr="calm", lid=0.0, shadow_rim="d9c4ff")
        draw_particles(p, "ember", t, seed=109, count=38)

    elif sid == "S10":
        # Chhaya cradles NEWBORN dark-as-amavasya baby Shani while Surya turns away rejecting!
        rej = ease((u - 0.42) / 0.40)
        draw_actor(p, "chhaya", cast["chhaya"], 740, 865, t, scale=1.04, facing=1, action="cradle", expr="sad", gaze=1.0)
        draw_swaddled_baby(p, 825, 650, 1.08, t)
        draw_actor(p, "surya", cast["surya"], 1270 + rej * 60, 860, t, scale=1.10, facing=1 if rej > 0.45 else -1, action="point" if rej > 0.35 else "idle", expr="anger", gaze=1.0)
        draw_particles(p, "dust", t, seed=110, count=22)

    elif sid == "S11":
        draw_actor(p, "shani_boy", cast["shani_boy"], 580, 885, t, scale=0.92, facing=1, action="idle", expr="calm")
        draw_actor(p, "chhaya", cast["chhaya"], 820, 865, t, scale=1.02, facing=-1, action="bless", expr="smile")
        draw_actor(p, "yama", cast["yama"], 1320, 865, t, scale=1.06, facing=-1, action="idle", expr="anger", gaze=-1.0)
        draw_particles(p, "dust", t, seed=111, count=18)

    elif sid == "S12":
        strike = ease((u - 0.32) / 0.30)
        draw_actor(p, "chhaya", cast["chhaya"], 640, 865, t, scale=1.04, facing=1, action="curse", expr="anger", glow_eye="ff6b6b", shadow_rim="e040fb")
        draw_actor(p, "yama", cast["yama"], 1280, 865, t, scale=1.08, facing=-1, action="kick" if u < 0.65 else "fear", expr="anger" if u < 0.5 else "grief")
        if 0.25 < u < 0.85:
            bx = lerp(795, 1185, strike)
            by = lerp(615, 760, strike)
            draw_energy_arc(p, 795, 615, bx, by, t, color="ff3d3d", core="fff2b8", width=8.5, alpha=0.88, waves=4.0)
            if strike > 0.85:
                p.e(1185, 760, (u - 0.6) * 420, (u - 0.6) * 280, None, "ff5533", 5.0, max(0.0, 1.0 - (u - 0.6) * 3.5))
        draw_particles(p, "ember", t, seed=112, count=30)

    elif sid == "S13":
        draw_actor(p, "yama", cast["yama"], 520, 875, t, scale=0.98, facing=1, action="kneel", expr="grief")
        draw_actor(p, "surya", cast["surya"], 920, 860, t, scale=1.10, facing=1, action="point", expr="anger", weapon_glow=0.8)
        draw_actor(p, "chhaya", cast["chhaya"], 1360, 865, t, scale=1.02, facing=-1, action="fear", expr="fear", shadow_rim="e0c3ff")
        if u > 0.52:
            ka = ease((u - 0.52) / 0.3)
            for k in range(6):
                ang = k * pi / 3 + t * 0.8
                p.glow(1360 + 130 * ka * cos(ang), 680 + 130 * ka * sin(ang), 52, "d7b3ff", 0.32 * (1.0 - 0.4 * ka))
        draw_particles(p, "sparks", t, seed=113, count=26)

    elif sid == "S14":
        draw_actor(p, "surya", cast["surya"], 580 + 90 * ease(u), 860, t, scale=1.05, facing=1, action="walk" if u < 0.7 else "idle", expr="calm", walk_phase=t * 4.5, weapon_glow=0.45)
        draw_horse(p, 1280, 742, 1.52, t, coat="d9a86c", mane="f2d399", gallop=0.0, facing=-1)
        p.glow(1280, 730, 195, "ffe89e", 0.25)
        draw_particles(p, "petals", t, seed=114, count=22)
        draw_particles(p, "mist", t, seed=115, count=10, cy=780)

    elif sid == "S15":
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
        p.glow(680, 680, 440, "ffcf66", 0.28)
        draw_actor(p, "surya", cast["surya"], 490, 865, t, scale=1.04, facing=1, action="idle", expr="smile", weapon_glow=0.5)
        draw_actor(p, "sanjna", cast["sanjna"], 710, 865, t, scale=1.00, facing=-1, action="namaskar", expr="smile")
        draw_actor(p, "yama", cast["yama"], 925, 875, t, scale=0.88, facing=-1, action="idle", expr="smile", no_weapon=True)
        sh_p = sk.Paint()
        sh_p.setShader(sk.GradientShader.MakeLinear(
            [(980, 0), (1320, 0)], [col("14142b", 0.0), col("14142b", 0.62)]
        ))
        canvas.drawRect(sk.Rect.MakeXYWH(980, 0, 940, H), sh_p)
        p.glow(1450, 740, 210, "8c9eff", 0.26)
        draw_actor(p, "shani_boy", cast["shani_boy"], 1450, 885, t, scale=1.04, facing=-1, action="idle", expr="sad", gaze=-1.0, bow_deg=14, shadow_rim="a5b4fc")
        draw_particles(p, "dust", t, seed=117, count=24)

    elif sid == "S17":
        # GROUNDED on Kashi stone terrace foreground (y=985)!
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
            draw_actor(p, "shani_boy", cast["shani_boy"], lerp(320, 960, ease(wu)), 980, t, scale=0.98, facing=1, action="walk", expr="calm", walk_phase=t * 5.6, shadow_rim="a5b4fc")
        else:
            draw_actor(p, "shani_boy", cast["shani_boy"], 960, 985, t, scale=1.08, facing=1, action="meditate", expr="calm", lid=0.0, shadow_rim="a5b4fc")
            p.glow(960, 825, 220, "8fa8ff", 0.30 + 0.08 * sin(t * 2.5))
        draw_particles(p, "gold", t, seed=118, count=28)

    elif sid == "S18":
        # GROUNDED on stone terrace (y=985)! Boy Shani transforms into Adult Shani on Shiva's boon!
        man = ease(min(1.0, u * 1.45))
        tr = ease((u - 0.38) / 0.30)
        p.glow(680, 660, 420, "80d8ff", 0.38 * man)
        p.c.saveLayerAlpha(None, int(255 * man))
        draw_actor(p, "shiva", cast["shiva"], 640, 985, t, scale=1.14, facing=1, action="bless", expr="calm", third_eye=(u > 0.35), weapon_glow=1.0)
        p.c.restore()
        if tr < 0.95:
            p.c.saveLayerAlpha(None, int(255 * (1.0 - tr)))
            draw_actor(p, "shani_boy", cast["shani_boy"], 1270, 985, t, scale=1.04, facing=-1, action="kneel", expr="calm", bow_deg=12, shadow_rim="a5b4fc")
            p.c.restore()
        if tr > 0.05:
            p.c.saveLayerAlpha(None, int(255 * tr))
            draw_actor(p, "shani", cast["shani"], 1270, 985, t, scale=1.04, facing=-1, action="kneel", expr="calm", bow_deg=12, glow_eye="d9e6ff")
            p.c.restore()
        sc_u = ease((u - 0.32) / 0.45)
        if sc_u > 0.02:
            draw_scales(p, 960, lerp(280, 520, sc_u), 1.05 * sc_u, t, tilt_deg=8.0 * (1.0 - sc_u), glow=sc_u)
        draw_particles(p, "gold", t, seed=119, count=40)

    elif sid == "S19":
        # GROUNDED on stone terrace foreground (y=985)!
        draw_scales(p, 960, 325, 1.12, t, tilt_deg=1.5 * sin(t * 1.2), glow=1.0)
        draw_actor(p, "shani", cast["shani"], 960, 985, t, scale=1.12, facing=1, action="hold", expr="calm", glow_eye="ffcf4a", weapon_glow=0.85)
        draw_actor(p, "devotee", cast["devotee"], 490, 985, t, scale=0.86, facing=1, action="namaskar", expr="calm")
        draw_actor(p, "vikramaditya", cast["vikramaditya"], 1430, 985, t, scale=0.86, facing=-1, action="namaskar", expr="calm", no_weapon=True)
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
        draw_actor(p, "shani", cast["shani"], fx - 12, fy + 25, t, scale=0.96, facing=1, action="sit", expr="calm", glow_eye="ffcf4a", weapon_glow=0.85, shadow_rim="a5b4fc")
        draw_particles(p, "stars", t, seed=121, count=64)

    elif sid == "S21":
        draw_actor(p, "shani", cast["shani"], 660, 885, t, scale=1.08, facing=1, action="meditate", expr="calm", lid=0.0)
        p.glow(660, 720, 180, "7c88d8", 0.25 + 0.08 * sin(t * 2))
        if u < 0.28:
            wx = lerp(1520, 1210, ease(u / 0.28))
            draw_actor(p, "shani_wife", cast["shani_wife"], wx, 875, t, scale=1.02, facing=-1, action="walk", expr="calm", walk_phase=t * 4.5)
        elif u < 0.68:
            draw_actor(p, "shani_wife", cast["shani_wife"], 1210, 875, t, scale=1.02, facing=-1, action="idle", expr="sad", gaze=-1.0)
        else:
            cu = ease((u - 0.68) / 0.28)
            draw_lamp(p, 1100, 825, 0.72, t, 1.0)
            draw_actor(p, "shani_wife", cast["shani_wife"], 1210, 875, t, scale=1.02, facing=-1, action="curse", expr="anger", glow_eye="ff6b6b")
            # Swirling mythic crimson curse energy (NOT a red laser into his face!)
            draw_energy_arc(p, 1068, 635, lerp(1068, 760, cu), 675, t, color="ff4242", core="ffd89e", width=7.0, alpha=0.82 * cu, waves=4.0)
            p.glow(1068, 635, 95 * cu, "ff4242", 0.45 * cu)
        fg_lamps(p, t, xs=(250, 1670), y=910, s=1.35)
        draw_particles(p, "dust", t, seed=122, count=20)

    elif sid == "S22":
        # ONE continuous orange tail wrapping seamlessly around Shani; mace resting on Hanuman's shoulder!
        coil = ease(u * 1.2)
        hx, hy = 650, 895
        sx, sy = 1230, 895
        # Back loop + continuous tether drawn cleanly behind Shani
        tp = sk.Path()
        tp.moveTo(hx - 24, hy - 180)
        tp.cubicTo(hx - 140, hy - 40, (hx + sx) * 0.5, hy - 35, sx - 20, sy - 180)
        p.c.drawPath(tp, paint(I, 21.0, 1.0))
        p.c.drawPath(tp, paint("d96832", 14.0, 1.0))
        draw_actor(p, "hanuman", cast["hanuman"], hx, hy, t, scale=1.18, facing=1, action="carry_gada", expr="anger", tail_pts=[], weapon_glow=0.7)
        draw_actor(p, "shani", cast["shani"], sx, sy, t, scale=1.02, facing=-1, action="pain", expr="fear")
        # Front tight coils wrapping across Shani's waist
        for k in range(3):
            y_c = sy - 190 + k * 24
            p.p(f"M{sx-56} {y_c} Q{sx} {y_c+18} {sx+56} {y_c}", None, I, 18.0, coil)
            p.p(f"M{sx-56} {y_c} Q{sx} {y_c+18} {sx+56} {y_c}", None, "d96832", 12.0, coil)
        draw_particles(p, "ember", t, seed=123, count=28)

    elif sid == "S23":
        # Dramatic boulder-dragging kinetic action: Shani tilted ~60 deg backward dragged low!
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
        # Tilt Shani nearly horizontal so he looks genuinely DRAGGED along rocks!
        p.push(sx, sy - 40, 1.0, -56.0 - 12.0 * sin(t_local * 10.0))
        draw_actor(p, "shani", cast["shani"], 0, 50, t, scale=0.92, facing=1, action="pain", expr="grief")
        p.p("M-52 -120 Q0 -104 52 -120", None, I, 16.0)
        p.p("M-52 -120 Q0 -104 52 -120", None, "d96832", 10.0)
        p.pop()
        draw_actor(p, "hanuman", cast["hanuman"], hx, hy, t, scale=1.16, facing=1, action="carry_gada", expr="anger", walk_phase=t * 9.5, weapon_glow=0.85, tail_pts=[])
        if hop < 0.25:
            p.glow(sx - 20, sy - 20, 145, "ffb74d", 0.72)
            p.e(sx - 20, sy - 10, 115, 34, None, "ffe285", 5.5, 0.78)
        draw_particles(p, "sparks", t, seed=124, count=52)

    elif sid == "S24":
        if u < 0.56:
            draw_actor(p, "hanuman", cast["hanuman"], 710, 895, t, scale=1.14, facing=1, action="pour", expr="smile", arm_target=(132, 48))
            draw_actor(p, "shani", cast["shani"], 1190, 900, t, scale=1.02, facing=-1, action="namaskar", expr="calm", bow_deg=12)
            # Ornate brass oil pot in Hanuman's hand pouring soothing arc!
            draw_oil_pot(p, 875, 575, 0.72, tilt_deg=92.0, pour=1.0, t=t)
            ap = sk.Path()
            ap.moveTo(900, 588)
            ap.quadTo(1030, 582, 1138, 668)
            p.c.drawPath(ap, paint("ffbe33", 6.5, 0.88))
            p.c.drawPath(ap, paint(Y, 2.2, 0.92))
            p.glow(1138, 668, 65, "ffcf44", 0.55)
        else:
            # Clean cut to bg_shani_shrine.jpg! Radiant Hanuman blessing aura high behind idol!
            p.glow(960, 390, 290, "ff9e33", 0.34)
            p.c.saveLayerAlpha(None, 160)
            draw_actor(p, "hanuman", cast["hanuman"], 960, 540, t, scale=0.78, facing=1, action="bless", expr="smile", no_weapon=True)
            p.c.restore()
            draw_shani_idol(p, 960, 895, 1.12, t, oil_flow=0.95, eye_glow=0.65)
            draw_actor(p, "devotee", cast["devotee"], 560, 895, t, scale=0.90, facing=1, action="namaskar", expr="calm")
            draw_actor(p, "devotee", cast["devotee"], 1360, 895, t, scale=0.90, facing=-1, action="namaskar", expr="calm")
        draw_particles(p, "gold", t, seed=125, count=36)

    elif sid == "S25":
        # Carved golden royal throne behind proud King Vikramaditya + Shani looming inside rear arch!
        draw_throne(p, 700, 880, 1.04)
        draw_actor(p, "vikramaditya", cast["vikramaditya"], 700, 872, t, scale=1.08, facing=1, action="raise", expr="smile", weapon_glow=0.45)
        draw_actor(p, "devotee", cast["devotee"], 380, 880, t, scale=0.84, facing=1, action="idle", expr="calm")
        su = ease((u - 0.30) / 0.45)
        if su > 0.04:
            p.glow(1170, 610, 260, "7c88d8", 0.32 * su)
            p.c.saveLayerAlpha(None, int(245 * su))
            draw_actor(p, "shani", cast["shani"], 1170, 845, t, scale=1.20, facing=-1, action="idle", expr="anger", glow_eye="9db4ff", weapon_glow=0.85, shadow_rim="a5b4fc")
            p.c.restore()
        draw_particles(p, "dust", t, seed=126, count=24)

    elif sid == "S26":
        # Full-sized majestic wild black stallion! Seated leaning rider gripping reins (NO sword!).
        if u < 0.32:
            draw_actor(p, "stranger", cast["stranger"], 510, 875, t, scale=1.04, facing=1, action="idle", expr="calm")
            draw_horse(p, 980, 725, 1.62, t, coat="201c2d", mane="0f0c18", gallop=0.0, facing=1)
            draw_actor(p, "vikramaditya", cast["vikramaditya"], 1410, 875, t, scale=1.02, facing=-1, action="idle", expr="smile", no_weapon=True)
        elif u < 0.78:
            ru = (u - 0.32) / 0.46
            hx = lerp(420, 1460, ru)
            draw_horse(p, hx, 718, 1.62, t, coat="201c2d", mane="0f0c18", gallop=1.0, facing=1)
            for k in range(3):
                p.glow(hx - 140 - k * 45, 860, 56 + k * 14, "d6c29f", 0.25)
            # Properly seated astride saddle with slight leaning riding motion
            draw_actor(p, "vikramaditya", cast["vikramaditya"], hx - 8, 728 + 5 * sin(t * 8.5), t, scale=0.80, facing=1, action="sit", expr="fear", bow_deg=14, no_weapon=True, arm_target=(88, 118), far_arm_target=(76, 124))
        else:
            su = (u - 0.78) / 0.22
            draw_horse(p, 1180, 722, 1.58, t, coat="201c2d", mane="0f0c18", gallop=0.2, facing=1, smoke_out=su)
            for k in range(8):
                p.glow(1180 + 75 * sin(k * 1.9 + t), 710 - k * 25 * su, 145 * (0.5 + su), "7c5ea8", 0.36 * (1.0 - su * 0.4))
            draw_actor(p, "vikramaditya", cast["vikramaditya"], 880, 875, t, scale=1.02, facing=1, action="fear", expr="fear", no_weapon=True)
        draw_particles(p, "mist", t, seed=127, count=14, cy=810)

    elif sid == "S27":
        # Ornate carved wooden pedestal with gold trim bands
        p.box(1070, 560, 120, 320, "5e4034", I, 2.5)
        p.box(1056, 548, 148, 18, G, I, 2.0)
        p.box(1052, 862, 156, 20, G, I, 2.0)
        p.box(1086, 594, 88, 250, "4a3128", G, 1.8)
        for py in (620, 720, 820):
            p.jewel(1130, py, 9, R)
        na = max(0.0, 1.0 - ease((u - 0.38) / 0.28))
        draw_necklace(p, 1130, 480 - (1.0 - na) * 45, 1.25, alpha=na, t=t)
        draw_actor(p, "vikramaditya", cast["vikramaditya"], 830, 875, t, scale=1.04, facing=1, action="fear", expr="fear", no_weapon=True)
        gu = ease((u - 0.28) / 0.55)
        draw_actor(p, "guard", cast["guard"], lerp(240, 530, gu), 875, t, scale=1.02, facing=1, action="walk" if gu < 0.9 else "idle", expr="anger", walk_phase=t * 5.0)
        draw_actor(p, "guard", cast["guard"], lerp(1680, 1380, gu), 875, t, scale=1.02, facing=-1, action="walk" if gu < 0.9 else "idle", expr="anger", walk_phase=t * 5.0)
        fg_lamps(p, t, xs=(190, 1730), y=920, s=1.35)

    elif sid == "S28":
        # True 2.5D depth-sorted elliptical walk around oil press at dignified heavy pace!
        ang = t * 0.82
        vx = 960 + 255 * cos(ang)
        vy = 890 + 36 * sin(ang)
        v_face = -1 if sin(ang) < 0 else 1
        in_front = sin(ang) >= 0
        if not in_front:
            draw_actor(p, "vikramaditya", cast["vikramaditya"], vx, vy, t, scale=0.88, facing=v_face, action="push", expr="sad", humbled=True, bow_deg=14)
        draw_oil_press(p, 960, 895, 1.18, t, turn_angle=ang)
        if in_front:
            draw_actor(p, "vikramaditya", cast["vikramaditya"], vx, vy, t, scale=0.96, facing=v_face, action="push", expr="sad", humbled=True, bow_deg=14)
        for k in range(2):
            ma = pi + (t * 0.65 + k * pi) % pi
            mx, my = 960 + 560 * cos(ma), 350 + 210 * sin(ma)
            p.e(mx, my, 18, 18, "ffdf82" if k == 0 else "e8f2ff", None, a=0.72)
        draw_particles(p, "dust", t, seed=128, count=22)

    elif sid == "S29":
        draw_actor(p, "vikramaditya", cast["vikramaditya"], 640, 885, t, scale=0.98, facing=1, action="raise", expr="calm", humbled=True, bow_deg=-4)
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
            draw_actor(p, "princess", cast["princess"], lerp(1560, 1340, pa), 885, t, scale=1.04, facing=-1, action="namaskar", expr="smile")
            p.c.restore()
        draw_particles(p, "gold", t, seed=129, count=48)

    elif sid == "S30":
        rest = ease((u - 0.42) / 0.38)
        draw_actor(p, "shani", cast["shani"], 640, 860, t, scale=1.18, facing=1, action="bless", expr="smile", glow_eye="ffcf4a", weapon_glow=1.0)
        draw_actor(p, "vikramaditya", cast["vikramaditya"], 1240, 875, t, scale=1.06, facing=-1, action="kneel" if rest < 0.7 else "namaskar", expr="smile" if rest > 0.5 else "calm", humbled=(rest < 0.45), no_weapon=True)
        if 0.25 < u < 0.9:
            p.glow(1240, 680, 260 * rest, "ffcf44", 0.55 * rest)
            draw_necklace(p, 1240, lerp(300, 610, rest), 0.98, alpha=rest, t=t)
        draw_particles(p, "gold", t, seed=130, count=52)

    elif sid == "S31":
        draw_particles(p, "stars", t, seed=131, count=90)
        if u < 0.38:
            su = ease(u / 0.38)
            draw_saturn(p, 960, 520, lerp(165, 195, su), t, glow=1.2)
        else:
            zu = ease((u - 0.38) / 0.55)
            draw_solar_orrery(p, 960, 540, t, zu)

    elif sid == "S32":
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
        draw_actor(p, "devotee", cast["devotee"], 1280, 845, t, scale=0.94, facing=-1, action="namaskar", expr="calm", gaze=-1.0, variant="scholar", humbled=True)
        draw_particles(p, "gold", t, seed=133, count=28)

    canvas.restore()

    draw_grade(p, W, H, vig_alpha=0.45 if sid not in ("S05", "S06", "S15") else 0.32, fade=fade)
