"""Generate authentic Andhra Tholu Bommalata leather shadow-puppet artwork
using Skia (skia-python):
  - 9 chapter backlit stretched-cotton backdrops (2112x1188 PNGs for crisp 1.08x push-in)
    with exact Scene Blueprint hex backlights, subtle cotton/leather fiber mottling,
    intricate filigree arches, torans, mountains, ocean waves, yagna pavilions, banyan tree.
  - Articulated translucent stained-goatskin puppet part layers (PNGs with alpha)
    for EVERY named character: shiva, sati, daksha, daksha_goat, nandi, vishnu, rama,
    virabhadra, mahakali, dadhichi, parvati, tarakasura, plus hanging oil lamp & yogagni flame.
  - Perforated filigree borders, ornate temple jewelry, visible brass pin-joints (#C7A667/#F5B947),
    and deep plum-ink outlines (#1B111C).
  - Also writes sati_saga/characters/<id>.json following chatgpt_skills layer schema!
"""
import json
import math
import random
from pathlib import Path
import numpy as np
import skia as sk

ROOT = Path(r"c:\Users\Santhosh\Downloads\6d")
PROJ = ROOT / "sati_saga"
ART = PROJ / "art"
CHARS = PROJ / "characters"
BG_DIR = ART / "bg"
PUP_DIR = ART / "puppets"
PROPS_DIR = ART / "props"
for d in (ART, CHARS, BG_DIR, PUP_DIR, PROPS_DIR):
    d.mkdir(parents=True, exist_ok=True)

BG_W, BG_H = 2112, 1188  # 1920x1080 * 1.10 headroom for 1.0x->1.08x parallax push-in

INK = "#1B111C"
BRASS = "#D4A853"
BRASS_HI = "#FCE29A"
GOLD = "#F6C453"
SAFFRON = "#E09F3E"
CRIMSON = "#B82424"
EMBER = "#D62828"
EMERALD = "#1D6B53"
INDIGO = "#1B263B"
TEAL = "#256D7B"
CREAM = "#F5E6C4"

def hx(c: str, a: float = 1.0) -> int:
    c = c.lstrip("#")
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    return sk.ColorSetARGB(max(0, min(255, int(round(a * 255)))), r, g, b)

def fill_paint(c: str, a: float = 1.0) -> sk.Paint:
    return sk.Paint(Color=hx(c, a), AntiAlias=True, Style=sk.Paint.kFill_Style)

def stroke_paint(c: str, w: float = 2.5, a: float = 1.0) -> sk.Paint:
    p = sk.Paint(Color=hx(c, a), AntiAlias=True, Style=sk.Paint.kStroke_Style, StrokeWidth=w)
    p.setStrokeCap(sk.Paint.kRound_Cap)
    p.setStrokeJoin(sk.Paint.kRound_Join)
    return p

def draw_brass_pin(c: sk.Canvas, x: float, y: float, r: float = 6.5):
    c.drawCircle(x, y, r + 1.8, fill_paint(INK))
    c.drawCircle(x, y, r, fill_paint(BRASS))
    c.drawCircle(x, y, r * 0.56, stroke_paint(INK, 1.3))
    c.drawCircle(x - r * 0.25, y - r * 0.25, r * 0.26, fill_paint(BRASS_HI))

def draw_filigree_arc(c: sk.Canvas, cx: float, cy: float, r: float, a0: float, a1: float,
                      n: int, dot_r: float = 2.4, color: str = "#FFF2C2", alpha: float = 0.85):
    p = fill_paint(color, alpha)
    for i in range(n):
        ang = math.radians(a0 + (a1 - a0) * (i / max(1, n - 1)))
        c.drawCircle(cx + r * math.cos(ang), cy + r * math.sin(ang), dot_r, p)

def draw_filigree_line(c: sk.Canvas, x0: float, y0: float, x1: float, y1: float,
                       n: int, r: float = 2.0, color: str = "#FFF0B8", alpha: float = 0.8):
    p = fill_paint(color, alpha)
    for i in range(n):
        u = i / max(1, n - 1)
        c.drawCircle(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r, p)

def add_leather_texture(surf: sk.Surface, seed: int = 1, strength: float = 0.055):
    """Overlay silky organic mottled cotton/goatskin translucency (no blocky pixels, exact RGBA!)."""
    from PIL import Image
    arr = surf.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType).copy()
    h, w, _ = arr.shape
    rng = np.random.default_rng(seed)
    # Smooth organic parchment cloud noise via bilinear upsample
    small_h, small_w = max(8, h // 48), max(8, w // 48)
    low = rng.normal(0.5, 0.22, (small_h, small_w)).clip(0, 1)
    low_img = Image.fromarray((low * 255).astype(np.uint8), mode="L").resize((w, h), Image.Resampling.BICUBIC)
    cloud = (np.asarray(low_img, dtype=np.float32) / 255.0 - 0.5) * 2.0
    fine = rng.normal(0.0, 0.25, (h, w)).astype(np.float32)
    tex = 1.0 + strength * (0.78 * cloud + 0.22 * fine)
    mask = arr[:, :, 3] > 0
    for ch in range(3):
        vals = arr[:, :, ch].astype(np.float32) * tex
        arr[:, :, ch] = np.where(mask, np.clip(vals, 0, 255), arr[:, :, ch]).astype(np.uint8)
    # Save via Pillow straight from RGBA so R/B channels NEVER swap on Windows Skia!
    return Image.fromarray(arr, mode="RGBA")

def make_backlit_screen(c: sk.Canvas, center_hex: str, mid_hex: str, edge_hex: str,
                        sun_x: float = BG_W * 0.5, sun_y: float = BG_H * 0.44,
                        rays_alpha: float = 0.08, seed: int = 10):
    """Warm backlit stretched-cotton shadow-puppet screen fading into deep vignette."""
    p = sk.Paint()
    p.setShader(sk.GradientShader.MakeRadial(
        (sun_x, sun_y), max(BG_W, BG_H) * 0.66,
        [hx("#FFF6CE", 1.0), hx(center_hex, 1.0), hx(mid_hex, 1.0), hx(edge_hex, 1.0)],
        [0.0, 0.24, 0.58, 1.0]
    ))
    c.drawRect(sk.Rect.MakeWH(BG_W, BG_H), p)
    # Soft radial light rays behind screen
    for i in range(-10, 11):
        a = math.radians(i * 9.0)
        path = sk.Path()
        path.moveTo(sun_x, sun_y)
        r = 1600
        path.lineTo(sun_x + r * math.sin(a - 0.03), sun_y + r * math.cos(a - 0.03))
        path.lineTo(sun_x + r * math.sin(a + 0.03), sun_y + r * math.cos(a + 0.03))
        path.close()
        c.drawPath(path, fill_paint("#FFF3C4", rays_alpha * (0.45 if i % 2 else 1.0)))
    # Subtle cotton weave threads
    wp = stroke_paint("#2A1A10", 0.7, 0.045)
    for y in range(0, BG_H, 10):
        c.drawLine(0, y, BG_W, y, wp)
    for x in range(0, BG_W, 14):
        c.drawLine(x, 0, x, BG_H, wp)
    # Ornate subtle corner shadow curtains / scalloped arch frame
    rng = random.Random(seed)
    for _ in range(55):
        mx = rng.uniform(80, BG_W - 80)
        my = rng.uniform(60, BG_H - 120)
        mr = rng.uniform(1.5, 4.2)
        c.drawCircle(mx, my, mr, fill_paint("#FFF4C2", rng.uniform(0.18, 0.45)))

def draw_crescent_moon(c: sk.Canvas, cx: float, cy: float, r: float, color: str = "#FFF5D1"):
    """True vector crescent moon using path difference (never leaves an opaque circle behind)."""
    outer = sk.Path()
    outer.addCircle(cx, cy, r)
    inner = sk.Path()
    inner.addCircle(cx + r * 0.40, cy - r * 0.22, r * 0.86)
    crescent = sk.Op(outer, inner, sk.PathOp.kDifference_PathOp)
    c.drawPath(crescent, fill_paint(color, 0.94))
    c.drawPath(crescent, stroke_paint("#FFE8A0", 1.8, 0.55))

def draw_arch_border(c: sk.Canvas, color: str, trim: str = GOLD):
    """Traditional temple shadow-theatre outer arch framing the screen."""
    # Top scalloped curtain valance
    p = sk.Path()
    p.moveTo(0, 0)
    p.lineTo(BG_W, 0)
    p.lineTo(BG_W, 110)
    step = BG_W / 12
    for i in range(12, 0, -1):
        x1 = i * step
        x0 = (i - 1) * step
        p.quadTo((x0 + x1) * 0.5, 168, x0, 108)
    p.close()
    c.drawPath(p, fill_paint(color, 0.94))
    c.drawPath(p, stroke_paint(trim, 2.2, 0.55))
    # Tiny glowing filigree dots inside valance
    for i in range(12):
        cx = (i + 0.5) * step
        c.drawCircle(cx, 116, 4.5, fill_paint("#FFF0B8", 0.78))
        c.drawCircle(cx - 18, 96, 2.4, fill_paint("#FFF0B8", 0.65))
        c.drawCircle(cx + 18, 96, 2.4, fill_paint("#FFF0B8", 0.65))
    # Side carved temple pillars
    for side in (-1, 1):
        px = 0 if side == -1 else BG_W - 74
        c.drawRect(sk.Rect.MakeXYWH(px, 0, 74, BG_H), fill_paint(color, 0.92))
        c.drawLine(px + (74 if side == -1 else 0), 0, px + (74 if side == -1 else 0), BG_H, stroke_paint(trim, 2.2, 0.45))
        for y in range(170, BG_H - 100, 96):
            cx = px + 37
            c.drawOval(sk.Rect.MakeXYWH(cx - 18, y, 36, 56), stroke_paint(trim, 1.5, 0.42))
            c.drawCircle(cx, y + 28, 6, fill_paint("#FFE9A6", 0.45))

def draw_temple_silhouette(c: sk.Canvas, cx: float, base_y: float, scale: float, fill: str, trim: str = GOLD):
    """Layered South Indian gopuram silhouette with perforated light windows."""
    c.save()
    c.translate(cx, base_y)
    c.scale(scale, scale)
    tiers = 6
    for i in range(tiers):
        w = 220 - i * 28
        h = 46
        y = -110 - i * 44
        c.drawRect(sk.Rect.MakeXYWH(-w * 0.5, y, w, h), fill_paint(fill, 0.95))
        c.drawRect(sk.Rect.MakeXYWH(-w * 0.5 - 6, y - 5, w + 12, 8), fill_paint(trim, 0.45))
        # Perforated window lights
        for j in range(-int(w // 48), int(w // 48) + 1):
            c.drawRect(sk.Rect.MakeXYWH(j * 36 - 5, y + 14, 10, 20), fill_paint("#FFE699", 0.65))
    # Kalasha finial
    fin = sk.Path()
    fin.moveTo(-26, -110 - tiers * 44)
    fin.quadTo(-10, -155 - tiers * 44, 0, -180 - tiers * 44)
    fin.quadTo(10, -155 - tiers * 44, 26, -110 - tiers * 44)
    fin.close()
    c.drawPath(fin, fill_paint(trim, 0.78))
    # Base mandapam
    c.drawRect(sk.Rect.MakeXYWH(-155, -110, 310, 110), fill_paint(fill, 0.96))
    c.drawRect(sk.Rect.MakeXYWH(-36, -78, 72, 78), fill_paint("#FFD970", 0.75))
    c.restore()

def draw_mountains(c: sk.Canvas, base_y: float, height: float, color: str, alpha: float = 0.85,
                   seed: int = 2, rim_color: str | None = None):
    rng = random.Random(seed)
    p = sk.Path()
    p.moveTo(-40, BG_H)
    p.lineTo(-40, base_y)
    xs = np.linspace(-40, BG_W + 40, 22)
    pts = [(float(x), float(base_y - abs(math.sin(i * 0.72 + seed)) * height * rng.uniform(0.50, 1.05)))
           for i, x in enumerate(xs)]
    for i in range(len(pts) - 1):
        mx = 0.5 * (pts[i][0] + pts[i + 1][0])
        my = 0.5 * (pts[i][1] + pts[i + 1][1])
        p.quadTo(pts[i][0], pts[i][1], mx, my)
    p.lineTo(BG_W + 40, base_y)
    p.lineTo(BG_W + 40, BG_H)
    p.close()
    c.drawPath(p, fill_paint(color, alpha))
    if rim_color:
        rim = sk.Path()
        rim.moveTo(*pts[0])
        for i in range(len(pts) - 1):
            mx = 0.5 * (pts[i][0] + pts[i + 1][0])
            my = 0.5 * (pts[i][1] + pts[i + 1][1])
            rim.quadTo(pts[i][0], pts[i][1], mx, my)
        c.drawPath(rim, stroke_paint(rim_color, 3.0, 0.48))

def draw_lotus_ground(c: sk.Canvas, y: float, color: str, trim: str = GOLD):
    c.drawRect(sk.Rect.MakeXYWH(0, y, BG_W, BG_H - y), fill_paint(color, 0.96))
    # Perforated lotus-petal stage lip
    draw_filigree_line(c, 80, y + 12, BG_W - 80, y + 12, 64, 2.4, "#FFE7A0", 0.55)
    c.drawLine(0, y, BG_W, y, stroke_paint(trim, 2.6, 0.52))

def draw_garland(c: sk.Canvas, x0: float, x1: float, y: float, sag: float, color1: str = "#F4A226", color2: str = "#C92A2A"):
    n = 28
    for i in range(n + 1):
        u = i / n
        x = x0 + (x1 - x0) * u
        yy = y + 4 * sag * u * (1 - u)
        c.drawCircle(x, yy, 11 if i % 2 == 0 else 8, fill_paint(color1 if i % 2 == 0 else color2, 0.88))
        c.drawCircle(x, yy, 11 if i % 2 == 0 else 8, stroke_paint(INK, 1.1, 0.6))

def draw_banyan_tree(c: sk.Canvas, cx: float, ground_y: float):
    """Giant sacred banyan silhouette with sweeping canopy and aerial roots."""
    trunk = sk.Path()
    trunk.moveTo(cx - 70, ground_y)
    trunk.quadTo(cx - 42, ground_y - 260, cx - 28, ground_y - 520)
    trunk.lineTo(cx + 28, ground_y - 520)
    trunk.quadTo(cx + 42, ground_y - 260, cx + 70, ground_y)
    trunk.close()
    c.drawPath(trunk, fill_paint("#1D161E", 0.96))
    # Canopy mass
    for ox, oy, rx, ry in [
        (0, -560, 420, 170), (-260, -500, 260, 130), (260, -500, 260, 130),
        (-420, -430, 180, 100), (420, -430, 180, 100), (0, -640, 270, 110)
    ]:
        c.drawOval(sk.Rect.MakeLTRB(cx + ox - rx, ground_y + oy - ry, cx + ox + rx, ground_y + oy + ry),
                   fill_paint("#1A2226", 0.92))
    # Filigree leaf highlights
    draw_filigree_arc(c, cx, ground_y - 560, 380, 200, 340, 34, 2.8, "#FCE29A", 0.42)
    # Hanging aerial roots
    for rx in (-380, -300, -210, -140, 140, 215, 310, 390):
        c.drawLine(cx + rx, ground_y - 455, cx + rx + (6 if rx > 0 else -6), ground_y,
                   stroke_paint("#231922", 6.5, 0.9))

def generate_backgrounds():
    specs = [
        # (ch, center_hex, mid_hex, edge_hex, mode)
        (1, "#F6C453", "#6B4E3D", "#1B263B", "ocean_prophecy"),
        (2, "#F6C453", "#8E4B2D", "#2B1B17", "wedding_kailash"),
        (3, "#4EA8DE", "#1E4B72", "#0D1B2A", "dandaka_forest"),
        (4, "#E09F3E", "#6E2E22", "#14080E", "prayag_court"),
        (5, "#E09F3E", "#75442A", "#2B1B17", "kankhal_yagna"),
        (6, "#D62828", "#8A241A", "#14080E", "yogagni_climax"),
        (7, "#D62828", "#5E1216", "#14080E", "virabhadra_wrath"),
        (8, "#F6C453", "#5F523B", "#1B263B", "banyan_mercy"),
        (9, "#4EA8DE", "#1F4468", "#0D1B2A", "himalaya_rebirth"),
    ]
    for ch, cen, mid, edg, mode in specs:
        out = BG_DIR / f"bg_ch{ch:02d}.png"
        surf = sk.Surface(BG_W, BG_H)
        c = surf.getCanvas()
        make_backlit_screen(c, cen, mid, edg, sun_x=BG_W * 0.5, sun_y=BG_H * 0.42,
                            rays_alpha=0.10 if ch in (1, 2, 6, 7, 8) else 0.06, seed=ch * 17)
        ground_y = 925

        if mode == "ocean_prophecy":
            # Celestial sunburst + crescent moon + ocean waves
            c.drawCircle(BG_W * 0.5, 420, 210, fill_paint("#FFF2C2", 0.35))
            draw_filigree_arc(c, BG_W * 0.5, 420, 225, 0, 360, 48, 3.0, "#FFE9A6", 0.72)
            # True translucent crescent moon hanging high right
            draw_crescent_moon(c, 1640, 260, 56, "#FFF5D1")
            draw_mountains(c, 770, 175, "#26283C", 0.65, seed=11, rim_color="#F6C453")
            draw_lotus_ground(c, 845, "#192638", "#F6C453")
            # Ocean shimmer ripples
            for i in range(42):
                rx = (i * 197) % BG_W
                ry = 865 + (i * 53) % 240
                c.drawLine(rx, ry, rx + 95, ry, stroke_paint("#F6C453", 2.2, 0.35))
            draw_arch_border(c, "#181E30", GOLD)

        elif mode == "wedding_kailash":
            draw_mountains(c, 740, 250, "#3D2620", 0.55, seed=22, rim_color="#F6C453")
            draw_temple_silhouette(c, BG_W * 0.5, ground_y, 0.85, "#2E1A14", GOLD)
            draw_garland(c, 100, 1056, 130, 120)
            draw_garland(c, 1056, BG_W - 100, 130, 120)
            # Sacred wedding fire pit center-low
            c.drawRect(sk.Rect.MakeXYWH(BG_W * 0.5 - 120, ground_y - 34, 240, 34), fill_paint("#2B1610"))
            for dx, h, col in [(-36, 95, "#E06D1F"), (0, 145, "#FFF0A6"), (38, 92, "#D62828")]:
                fl = sk.Path()
                fl.moveTo(BG_W * 0.5 + dx - 30, ground_y - 34)
                fl.quadTo(BG_W * 0.5 + dx - 18, ground_y - 34 - h * 0.65, BG_W * 0.5 + dx, ground_y - 34 - h)
                fl.quadTo(BG_W * 0.5 + dx + 18, ground_y - 34 - h * 0.65, BG_W * 0.5 + dx + 30, ground_y - 34)
                fl.close()
                c.drawPath(fl, fill_paint(col, 0.90))
            draw_lotus_ground(c, ground_y, "#2B1B17", GOLD)
            draw_arch_border(c, "#241410", GOLD)

        elif mode == "dandaka_forest":
            # Full moon backlit halo
            c.drawCircle(BG_W * 0.5, 300, 120, fill_paint("#D9F2FF", 0.78))
            draw_filigree_arc(c, BG_W * 0.5, 300, 148, 0, 360, 36, 2.2, "#A6DCFF", 0.55)
            draw_mountains(c, 770, 210, "#102438", 0.70, seed=33, rim_color="#4EA8DE")
            # Forest arching trunks & filigree leaves
            for tx in (250, 480, 1630, 1860):
                c.drawRect(sk.Rect.MakeXYWH(tx - 24, 100, 48, ground_y - 100), fill_paint("#0A1826", 0.92))
                c.drawOval(sk.Rect.MakeLTRB(tx - 190, 20, tx + 190, 340), fill_paint("#0E2033", 0.88))
                draw_filigree_arc(c, tx, 200, 155, 20, 160, 14, 2.2, "#8ED0F6", 0.42)
            draw_lotus_ground(c, ground_y, "#0D1B2A", "#4EA8DE")
            draw_arch_border(c, "#09131E", "#4EA8DE")

        elif mode == "prayag_court":
            # Grand royal court pillars & elevated pavilion
            draw_mountains(c, 810, 110, "#241016", 0.55, seed=44)
            for px in (360, 680, 1432, 1752):
                c.drawRect(sk.Rect.MakeXYWH(px - 32, 140, 64, ground_y - 140), fill_paint("#1E0C12", 0.95))
                c.drawRect(sk.Rect.MakeXYWH(px - 44, 140, 88, 22), fill_paint(SAFFRON, 0.72))
                c.drawRect(sk.Rect.MakeXYWH(px - 44, ground_y - 36, 88, 36), fill_paint(SAFFRON, 0.65))
                draw_filigree_line(c, px, 200, px, ground_y - 70, 18, 2.4, "#F6C453", 0.45)
            # Royal arch beam
            c.drawRect(sk.Rect.MakeXYWH(120, 140, BG_W - 240, 36), fill_paint("#1A0A0E", 0.96))
            draw_filigree_line(c, 160, 158, BG_W - 160, 158, 52, 2.5, "#F6C453", 0.55)
            draw_lotus_ground(c, ground_y, "#170A0F", SAFFRON)
            draw_arch_border(c, "#14080E", SAFFRON)

        elif mode == "kankhal_yagna":
            draw_mountains(c, 770, 190, "#2E1E17", 0.62, seed=55, rim_color=SAFFRON)
            draw_temple_silhouette(c, 420, ground_y, 0.72, "#2A1812", SAFFRON)
            draw_temple_silhouette(c, 1692, ground_y, 0.72, "#2A1812", SAFFRON)
            draw_garland(c, 100, BG_W - 100, 128, 100, "#E09F3E", "#9E2A2B")
            # Central grand yagna altar (distant)
            c.drawRect(sk.Rect.MakeXYWH(BG_W * 0.5 - 220, ground_y - 52, 440, 52), fill_paint("#24130D"))
            c.drawRect(sk.Rect.MakeXYWH(BG_W * 0.5 - 190, ground_y - 80, 380, 28), fill_paint("#2E1912"))
            draw_lotus_ground(c, ground_y, "#251612", SAFFRON)
            draw_arch_border(c, "#1F120E", SAFFRON)

        elif mode == "yogagni_climax":
            # Dramatic backlit halo turning golden-amber to crimson ember
            c.drawCircle(BG_W * 0.5, 580, 320, fill_paint("#FFB703", 0.38))
            draw_filigree_arc(c, BG_W * 0.5, 580, 340, 0, 360, 56, 3.2, "#FFE6A0", 0.65)
            for px in (300, 1812):
                c.drawRect(sk.Rect.MakeXYWH(px - 34, 120, 68, ground_y - 120), fill_paint("#1A080C", 0.95))
            # Outer ember tongues
            rng = random.Random(66)
            for i in range(24):
                ex = rng.uniform(120, BG_W - 120)
                ey = rng.uniform(220, 900)
                c.drawCircle(ex, ey, rng.uniform(3, 8), fill_paint("#FFD166", rng.uniform(0.35, 0.85)))
            draw_lotus_ground(c, ground_y, "#17070B", "#E09F3E")
            draw_arch_border(c, "#14080E", "#D62828")

        elif mode == "virabhadra_wrath":
            # Cracked crimson sky + ringed eclipse sun + jagged peaks
            c.drawCircle(BG_W * 0.5, 360, 165, fill_paint("#14080E", 0.95))
            c.drawCircle(BG_W * 0.5, 360, 180, stroke_paint("#FFBA08", 8.0, 0.85))
            c.drawCircle(BG_W * 0.5, 360, 215, stroke_paint("#D62828", 3.5, 0.65))
            # Jagged storm bolts
            for bx in (420, 740, 1380, 1700):
                bolt = sk.Path()
                bolt.moveTo(bx, 60)
                bolt.lineTo(bx + 28, 280)
                bolt.lineTo(bx - 22, 460)
                bolt.lineTo(bx + 36, 700)
                c.drawPath(bolt, stroke_paint("#FFE8A3", 4.5, 0.62))
            draw_mountains(c, 770, 260, "#1A070A", 0.90, seed=77, rim_color="#FF595E")
            draw_lotus_ground(c, ground_y, "#14060A", "#D62828")
            draw_arch_border(c, "#110508", "#D62828")

        elif mode == "banyan_mercy":
            draw_mountains(c, 780, 170, "#242838", 0.58, seed=88, rim_color="#F6C453")
            draw_banyan_tree(c, BG_W * 0.5, ground_y)
            draw_lotus_ground(c, ground_y, "#1A2233", GOLD)
            draw_arch_border(c, "#151E2E", GOLD)

        else:  # himalaya_rebirth
            # Starry cosmic snow sky + distant glowing peak
            rng = random.Random(99)
            for _ in range(160):
                c.drawCircle(rng.uniform(90, BG_W - 90), rng.uniform(90, 620),
                             rng.uniform(1.0, 3.0), fill_paint("#E6F7FF", rng.uniform(0.35, 0.95)))
            draw_mountains(c, 700, 360, "#102338", 0.85, seed=91, rim_color="#8CE0FF")
            draw_mountains(c, 810, 210, "#0C1929", 0.92, seed=95, rim_color="#B8ECFF")
            draw_lotus_ground(c, ground_y, "#0D1B2A", "#4EA8DE")
            draw_arch_border(c, "#091320", "#4EA8DE")

        img = add_leather_texture(surf, seed=ch * 101, strength=0.075)
        img.save(str(out))
        print(f"  [BG] {out.name}")

def save_puppet_png(name: str, w: int, h: int, draw_fn, seed: int = 1) -> Path:
    surf = sk.Surface(w, h)
    c = surf.getCanvas()
    c.clear(0)
    draw_fn(c, w, h)
    img = add_leather_texture(surf, seed=seed, strength=0.10)
    out = PUP_DIR / f"{name}.png"
    img.save(str(out))
    return out

def draw_male_deity_puppet(c: sk.Canvas, w: int, h: int, skin: str, dhoti: str, sash: str,
                           crown_style: str = "shiva", prop: str = "trishula",
                           multi_arm: bool = False, goat_head: bool = False,
                           hair_col: str = "#1A121C", halo_col: str | None = None):
    cx, cy = w * 0.5, h * 0.52
    # Optional divine backlit halo
    if halo_col:
        c.drawCircle(cx, cy - 170, 118, fill_paint(halo_col, 0.34))
        c.drawCircle(cx, cy - 170, 108, stroke_paint(GOLD, 3.0, 0.88))
        draw_filigree_arc(c, cx, cy - 170, 100, 0, 360, 28, 2.6, "#FFF2C0", 0.85)

    # Extra fierce arms for Virabhadra
    if multi_arm:
        for side in (-1, 1):
            for ang_deg, length in [(38, 175), (68, 165), (105, 150)]:
                a = math.radians(-ang_deg if side == 1 else 180 + ang_deg)
                sx, sy = cx + side * 48, cy - 58
                ex, ey = sx + length * math.cos(a), sy + length * math.sin(a)
                c.drawLine(sx, sy, ex, ey, stroke_paint(INK, 26))
                c.drawLine(sx, sy, ex, ey, stroke_paint(skin, 18))
                # Glowing curved blade at tip
                bl = sk.Path()
                bl.moveTo(ex, ey)
                bl.quadTo(ex + side * 28, ey - 60, ex + side * 8, ey - 95)
                bl.lineTo(ex - side * 8, ey - 40)
                bl.close()
                c.drawPath(bl, fill_paint("#FFE394"))
                c.drawPath(bl, stroke_paint(INK, 2.2))
                draw_brass_pin(c, sx, sy, 6.0)

    # Legs / planted stance
    for side in (-1, 1):
        lx = cx + side * 42
        leg = sk.Path()
        leg.moveTo(cx + side * 24, cy + 95)
        leg.lineTo(lx + side * 24, cy + 255)
        leg.lineTo(lx - side * 18, cy + 255)
        leg.lineTo(cx - side * 2, cy + 95)
        leg.close()
        c.drawPath(leg, fill_paint(dhoti))
        c.drawPath(leg, stroke_paint(INK, 3.0))
        # Feet
        c.drawOval(sk.Rect.MakeXYWH(lx - 22, cy + 245, 56 if side == 1 else 48, 22), fill_paint(skin))
        c.drawOval(sk.Rect.MakeXYWH(lx - 22, cy + 245, 56 if side == 1 else 48, 22), stroke_paint(INK, 2.5))
        draw_brass_pin(c, lx, cy + 175, 5.5)

    # Lower dhoti / tiger-skin pleats + sash
    skirt = sk.Path()
    skirt.moveTo(cx - 56, cy + 56)
    skirt.lineTo(cx + 56, cy + 56)
    skirt.lineTo(cx + 76, cy + 195)
    skirt.quadraticCurveTo if False else None
    skirt.quadTo(cx, cy + 215, cx - 76, cy + 195)
    skirt.close()
    c.drawPath(skirt, fill_paint(dhoti))
    c.drawPath(skirt, stroke_paint(INK, 3.2))
    draw_filigree_line(c, cx - 64, cy + 184, cx + 64, cy + 184, 15, 2.2, "#FFEBA8", 0.85)
    # Waist belt
    c.drawRect(sk.Rect.MakeXYWH(cx - 58, cy + 46, 116, 22), fill_paint(GOLD))
    c.drawRect(sk.Rect.MakeXYWH(cx - 58, cy + 46, 116, 22), stroke_paint(INK, 2.6))
    draw_filigree_line(c, cx - 44, cy + 57, cx + 44, cy + 57, 9, 2.4, CRIMSON, 0.9)

    # Torso (broad heroic V-taper)
    torso = sk.Path()
    torso.moveTo(cx - 64, cy - 78)
    torso.quadTo(cx, cy - 96, cx + 64, cy - 78)
    torso.lineTo(cx + 48, cy + 50)
    torso.lineTo(cx - 48, cy + 50)
    torso.close()
    c.drawPath(torso, fill_paint(skin))
    c.drawPath(torso, stroke_paint(INK, 3.2))

    # Diagonal royal sash / snake garland
    sp = sk.Path()
    sp.moveTo(cx - 52, cy - 76)
    sp.quadTo(cx - 4, cy + 10, cx + 48, cy + 48)
    sp.lineTo(cx + 30, cy + 52)
    sp.quadTo(cx - 18, cy + 12, cx - 64, cy - 58)
    sp.close()
    c.drawPath(sp, fill_paint(sash))
    c.drawPath(sp, stroke_paint(INK, 2.0))
    # Necklace collar & rudraksha / jewels
    c.drawArc(sk.Rect.MakeLTRB(cx - 42, cy - 98, cx + 42, cy - 28), 10, 160, False, stroke_paint(GOLD, 8.0))
    c.drawArc(sk.Rect.MakeLTRB(cx - 42, cy - 98, cx + 42, cy - 28), 10, 160, False, stroke_paint(INK, 2.0))
    draw_filigree_arc(c, cx, cy - 68, 36, 15, 165, 9, 2.4, "#FFF2C2", 0.9)

    # Far arm
    c.drawLine(cx - 62, cy - 68, cx - 102, cy + 12, stroke_paint(INK, 26))
    c.drawLine(cx - 62, cy - 68, cx - 102, cy + 12, stroke_paint(skin, 18))
    c.drawLine(cx - 102, cy + 12, cx - 80, cy + 78, stroke_paint(INK, 22))
    c.drawLine(cx - 102, cy + 12, cx - 80, cy + 78, stroke_paint(skin, 15))
    draw_brass_pin(c, cx - 62, cy - 68, 7.0)
    draw_brass_pin(c, cx - 102, cy + 12, 5.5)

    # Neck & Head (traditional side/three-quarter profile)
    c.drawRect(sk.Rect.MakeXYWH(cx - 16, cy - 118, 32, 34), fill_paint(skin))
    c.drawRect(sk.Rect.MakeXYWH(cx - 16, cy - 118, 32, 34), stroke_paint(INK, 2.6))
    draw_brass_pin(c, cx, cy - 94, 6.5)

    if goat_head:
        gh = sk.Path()
        gh.moveTo(cx - 32, cy - 135)
        gh.quadTo(cx - 10, cy - 195, cx + 28, cy - 172)
        gh.lineTo(cx + 68, cy - 140)
        gh.quadTo(cx + 62, cy - 120, cx + 32, cy - 116)
        gh.lineTo(cx - 26, cy - 118)
        gh.close()
        c.drawPath(gh, fill_paint("#E3D3B3"))
        c.drawPath(gh, stroke_paint(INK, 3.0))
        # Curved goat horns
        for ox in (-10, 12):
            hn = sk.Path()
            hn.moveTo(cx + ox, cy - 182)
            hn.quadTo(cx + ox - 38, cy - 240, cx + ox - 68, cy - 208)
            c.drawPath(hn, stroke_paint("#7A5C3A", 11.0))
            c.drawPath(hn, stroke_paint(INK, 2.2))
        c.drawCircle(cx + 16, cy - 152, 5.0, fill_paint(INK))
    else:
        hd = sk.Path()
        hd.moveTo(cx - 34, cy - 168)
        hd.quadTo(cx - 4, cy - 210, cx + 32, cy - 176)
        hd.lineTo(cx + 46, cy - 144)  # sharp Tholu Bommalata nose bridge
        hd.lineTo(cx + 32, cy - 138)
        hd.quadTo(cx + 34, cy - 114, cx + 8, cy - 114)
        hd.lineTo(cx - 26, cy - 122)
        hd.close()
        c.drawPath(hd, fill_paint(skin))
        c.drawPath(hd, stroke_paint(INK, 3.0))
        # Hair mass
        c.drawOval(sk.Rect.MakeXYWH(cx - 48, cy - 196, 48, 66), fill_paint(hair_col))
        # Classic elongated almond kohl eye
        eye = sk.Path()
        eye.moveTo(cx - 2, cy - 156)
        eye.quadTo(cx + 14, cy - 166, cx + 28, cy - 154)
        eye.quadTo(cx + 14, cy - 146, cx - 2, cy - 156)
        c.drawPath(eye, fill_paint("#FFF6D6"))
        c.drawPath(eye, stroke_paint(INK, 2.2))
        c.drawCircle(cx + 15, cy - 155, 4.2, fill_paint(INK))
        # Tilak / third eye
        if crown_style == "shiva":
            c.drawOval(sk.Rect.MakeXYWH(cx + 22, cy - 180, 7, 14), fill_paint("#FF6B35"))
            c.drawOval(sk.Rect.MakeXYWH(cx + 22, cy - 180, 7, 14), stroke_paint(INK, 1.0))
        elif crown_style in ("vishnu", "rama"):
            c.drawLine(cx + 24, cy - 184, cx + 24, cy - 168, stroke_paint("#FFF4C2", 3.5))
        elif crown_style == "daksha":
            # Proud handlebar moustache
            c.drawArc(sk.Rect.MakeXYWH(cx + 12, cy - 140, 28, 16), 190, 160, False, stroke_paint(hair_col, 4.2))
        # Gold earring
        c.drawCircle(cx - 14, cy - 134, 8.0, stroke_paint(GOLD, 3.2))

    # Crowns
    if crown_style == "shiva":
        # High matted jata topknot + glowing crescent moon!
        jata = sk.Path()
        jata.moveTo(cx - 42, cy - 184)
        jata.quadTo(cx - 34, cy - 266, cx - 2, cy - 278)
        jata.quadTo(cx + 28, cy - 264, cx + 28, cy - 188)
        jata.close()
        c.drawPath(jata, fill_paint("#2A1D2B"))
        c.drawPath(jata, stroke_paint(INK, 3.0))
        # True crescent moon on jata crown
        draw_crescent_moon(c, cx - 10, cy - 246, 20, "#FFF6D1")
    elif goat_head:
        # Small regal gold headband seated snugly between goat horns (no floating crown!)
        c.drawRect(sk.Rect.MakeXYWH(cx - 26, cy - 184, 52, 16), fill_paint(GOLD))
        c.drawRect(sk.Rect.MakeXYWH(cx - 26, cy - 184, 52, 16), stroke_paint(INK, 2.4))
        c.drawCircle(cx, cy - 176, 5.0, fill_paint(CRIMSON))
    elif crown_style in ("vishnu", "rama", "daksha", "virabhadra"):
        cr = sk.Path()
        top_y = cy - (285 if crown_style == "vishnu" else 270)
        cr.moveTo(cx - 40, cy - 186)
        cr.lineTo(cx - 28, cy - 238)
        cr.lineTo(cx, top_y)
        cr.lineTo(cx + 28, cy - 238)
        cr.lineTo(cx + 34, cy - 186)
        cr.close()
        c.drawPath(cr, fill_paint(GOLD if crown_style != "virabhadra" else "#D62828"))
        c.drawPath(cr, stroke_paint(INK, 2.8))
        draw_filigree_line(c, cx - 28, cy - 196, cx + 24, cy - 196, 8, 2.2, "#FFF4C2", 0.9)
        c.drawCircle(cx, cy - 226, 7.0, fill_paint(CRIMSON if crown_style != "virabhadra" else GOLD))

    # Near arm + prop
    sx, sy = cx + 58, cy - 66
    ex, ey = cx + 104, cy - 10
    hx_, hy_ = cx + 118, cy - 92
    c.drawLine(sx, sy, ex, ey, stroke_paint(INK, 26))
    c.drawLine(sx, sy, ex, ey, stroke_paint(skin, 18))
    c.drawLine(ex, ey, hx_, hy_, stroke_paint(INK, 22))
    c.drawLine(ex, ey, hx_, hy_, stroke_paint(skin, 15))
    draw_brass_pin(c, sx, sy, 7.0)
    draw_brass_pin(c, ex, ey, 6.0)
    draw_brass_pin(c, hx_, hy_, 5.2)

    if prop == "trishula":
        c.drawLine(hx_, hy_ - 200, hx_, hy_ + 280, stroke_paint(INK, 12))
        c.drawLine(hx_, hy_ - 200, hx_, hy_ + 280, stroke_paint(GOLD, 6.5))
        # Center spike
        sp_ = sk.Path()
        sp_.moveTo(hx_ - 12, hy_ - 170)
        sp_.lineTo(hx_, hy_ - 240)
        sp_.lineTo(hx_ + 12, hy_ - 170)
        sp_.close()
        c.drawPath(sp_, fill_paint(GOLD))
        c.drawPath(sp_, stroke_paint(INK, 2.0))
        # Outer curved prongs
        c.drawArc(sk.Rect.MakeXYWH(hx_ - 42, hy_ - 225, 84, 72), 0, 180, False, stroke_paint(GOLD, 7.0))
        c.drawArc(sk.Rect.MakeXYWH(hx_ - 42, hy_ - 225, 84, 72), 0, 180, False, stroke_paint(INK, 2.0))
        # Damaru
        dm = sk.Path()
        dm.moveTo(hx_ - 24, hy_ - 118)
        dm.lineTo(hx_ + 24, hy_ - 94)
        dm.lineTo(hx_ + 24, hy_ - 118)
        dm.lineTo(hx_ - 24, hy_ - 94)
        dm.close()
        c.drawPath(dm, fill_paint(CRIMSON))
        c.drawPath(dm, stroke_paint(INK, 2.0))
    elif prop == "bow":
        c.drawArc(sk.Rect.MakeXYWH(hx_ - 120, hy_ - 200, 180, 420), -65, 130, False, stroke_paint(GOLD, 9.0))
        c.drawLine(hx_ - 46, hy_ - 180, hx_ - 46, hy_ + 200, stroke_paint("#FFF2C2", 2.0))
    elif prop == "chakra":
        c.drawCircle(hx_, hy_ - 42, 40, fill_paint(GOLD, 0.90))
        c.drawCircle(hx_, hy_ - 42, 40, stroke_paint(INK, 2.5))
        draw_filigree_arc(c, hx_, hy_ - 42, 34, 0, 360, 12, 3.0, "#FFF6CE", 0.95)
        c.drawCircle(hx_, hy_ - 42, 12, fill_paint(CRIMSON))

def draw_female_deity_puppet(c: sk.Canvas, w: int, h: int, skin: str, saree: str, border: str = GOLD,
                             fierce: bool = False, halo_col: str = "#FFE596", veil: bool = False):
    cx, cy = w * 0.5, h * 0.52
    c.drawCircle(cx, cy - 165, 118, fill_paint(halo_col, 0.36))
    c.drawCircle(cx, cy - 165, 108, stroke_paint(GOLD, 3.0, 0.85))
    draw_filigree_arc(c, cx, cy - 165, 98, 0, 360, 26, 2.6, "#FFF2C2", 0.88)

    if fierce:
        for side in (-1, 1):
            for ang_deg in (35, 72, 110):
                a = math.radians(-ang_deg if side == 1 else 180 + ang_deg)
                sx, sy = cx + side * 40, cy - 58
                ex, ey = sx + 150 * math.cos(a), sy + 150 * math.sin(a)
                c.drawLine(sx, sy, ex, ey, stroke_paint(INK, 22))
                c.drawLine(sx, sy, ex, ey, stroke_paint(skin, 15))
                draw_brass_pin(c, sx, sy, 5.5)

    # Flowing traditional saree skirt with perforated border
    skt = sk.Path()
    skt.moveTo(cx - 42, cy + 40)
    skt.lineTo(cx + 42, cy + 40)
    skt.quadTo(cx + 98, cy + 165, cx + 108, cy + 258)
    skt.quadTo(cx, cy + 278, cx - 108, cy + 258)
    skt.quadTo(cx - 98, cy + 165, cx - 42, cy + 40)
    skt.close()
    c.drawPath(skt, fill_paint(saree))
    c.drawPath(skt, stroke_paint(INK, 3.2))
    # Pleat lines
    for dx in (-44, -18, 8, 36):
        c.drawLine(cx + dx * 0.45, cy + 48, cx + dx, cy + 258, stroke_paint(border, 2.0, 0.7))
    draw_filigree_line(c, cx - 96, cy + 245, cx + 96, cy + 245, 22, 2.8, "#FFF2C0", 0.9)

    # Ornate hip belt (oddiyanam)
    c.drawRect(sk.Rect.MakeXYWH(cx - 46, cy + 32, 92, 18), fill_paint(GOLD))
    c.drawRect(sk.Rect.MakeXYWH(cx - 46, cy + 32, 92, 18), stroke_paint(INK, 2.2))

    # Torso & blouse
    tr = sk.Path()
    tr.moveTo(cx - 48, cy - 72)
    tr.quadTo(cx, cy - 88, cx + 48, cy - 72)
    tr.lineTo(cx + 38, cy + 34)
    tr.lineTo(cx - 38, cy + 34)
    tr.close()
    c.drawPath(tr, fill_paint(saree if not fierce else skin))
    c.drawPath(tr, stroke_paint(INK, 3.0))
    # Gold pallu diagonal
    pl = sk.Path()
    pl.moveTo(cx - 44, cy - 72)
    pl.lineTo(cx + 42, cy + 34)
    pl.lineTo(cx + 14, cy + 38)
    pl.lineTo(cx - 48, cy - 42)
    pl.close()
    c.drawPath(pl, fill_paint(border, 0.88))
    c.drawPath(pl, stroke_paint(INK, 1.8))

    # Heavy temple jewellery necklaces
    c.drawArc(sk.Rect.MakeLTRB(cx - 34, cy - 92, cx + 34, cy - 30), 10, 160, False, stroke_paint(GOLD, 7.0))
    draw_filigree_arc(c, cx, cy - 66, 30, 18, 162, 7, 2.4, "#FFF4C2", 0.92)

    # Far & near graceful arms
    for side, (ex, ey, hx_, hy_) in [
        (-1, (cx - 86, cy - 6, cx - 64, cy + 56)),
        (1, (cx + 90, cy - 16, cx + 110, cy - 72)),
    ]:
        c.drawLine(cx + side * 46, cy - 60, ex, ey, stroke_paint(INK, 20))
        c.drawLine(cx + side * 46, cy - 60, ex, ey, stroke_paint(skin, 13))
        c.drawLine(ex, ey, hx_, hy_, stroke_paint(INK, 18))
        c.drawLine(ex, ey, hx_, hy_, stroke_paint(skin, 11))
        draw_brass_pin(c, cx + side * 46, cy - 60, 6.0)
        draw_brass_pin(c, ex, ey, 4.8)
    # Lotus bloom in near hand
    if not fierce:
        for a_deg in (-35, 0, 35):
            c.save()
            c.translate(cx + 110, cy - 78)
            c.rotate(a_deg)
            c.drawOval(sk.Rect.MakeXYWH(-8, -28, 16, 28), fill_paint("#FF9EB0"))
            c.drawOval(sk.Rect.MakeXYWH(-8, -28, 16, 28), stroke_paint(INK, 1.3))
            c.restore()

    # Neck & serene/fierce profile head
    c.drawRect(sk.Rect.MakeXYWH(cx - 13, cy - 110, 26, 28), fill_paint(skin))
    c.drawRect(sk.Rect.MakeXYWH(cx - 13, cy - 110, 26, 28), stroke_paint(INK, 2.2))
    draw_brass_pin(c, cx, cy - 88, 5.5)

    # Flowing braid / hair
    c.drawOval(sk.Rect.MakeXYWH(cx - 48, cy - 186, 48, 72), fill_paint("#18101A"))
    hd = sk.Path()
    hd.moveTo(cx - 28, cy - 160)
    hd.quadTo(cx - 4, cy - 198, cx + 28, cy - 168)
    hd.lineTo(cx + 42, cy - 138)
    hd.lineTo(cx + 28, cy - 132)
    hd.quadTo(cx + 28, cy - 110, cx + 6, cy - 110)
    hd.lineTo(cx - 22, cy - 118)
    hd.close()
    c.drawPath(hd, fill_paint(skin))
    c.drawPath(hd, stroke_paint(INK, 2.8))
    # Almond kohl eye & red bindi & nose ring
    c.drawOval(sk.Rect.MakeXYWH(cx + 4, cy - 154, 20, 9), fill_paint("#FFF8DF"))
    c.drawOval(sk.Rect.MakeXYWH(cx + 4, cy - 154, 20, 9), stroke_paint(INK, 2.0))
    c.drawCircle(cx + 15, cy - 150, 3.6, fill_paint(INK))
    c.drawCircle(cx + 25, cy - 166, 3.5, fill_paint(CRIMSON))
    c.drawCircle(cx + 38, cy - 134, 7.0, stroke_paint(GOLD, 2.2))
    # Jhumka earring
    c.drawCircle(cx - 12, cy - 128, 7.5, fill_paint(GOLD))
    c.drawCircle(cx - 12, cy - 128, 7.5, stroke_paint(INK, 1.5))

    # Temple crown
    cr = sk.Path()
    cr.moveTo(cx - 34, cy - 178)
    cr.lineTo(cx - 22, cy - 224)
    cr.lineTo(cx, cy - 252)
    cr.lineTo(cx + 22, cy - 224)
    cr.lineTo(cx + 28, cy - 178)
    cr.close()
    c.drawPath(cr, fill_paint(GOLD if not fierce else "#D62828"))
    c.drawPath(cr, stroke_paint(INK, 2.5))
    draw_filigree_line(c, cx - 22, cy - 188, cx + 18, cy - 188, 7, 2.0, "#FFF2C0", 0.9)

    # Translucent veil for Ch 6 Yogagni sacrifice!
    if veil:
        v = sk.Path()
        v.moveTo(cx - 42, cy - 190)
        v.quadTo(cx - 95, cy - 30, cx - 105, cy + 230)
        v.lineTo(cx + 95, cy + 230)
        v.quadTo(cx + 80, cy - 30, cx + 32, cy - 176)
        v.close()
        c.drawPath(v, fill_paint("#FFE8B3", 0.32))
        c.drawPath(v, stroke_paint(GOLD, 2.0, 0.72))

def draw_nandi_puppet(c: sk.Canvas, w: int, h: int):
    """Sculpted sacred bull Nandi in authentic ivory-ochre Tholu Bommalata leather."""
    cx, cy = w * 0.5, h * 0.58
    # Curved tufted tail
    tail = sk.Path()
    tail.moveTo(cx - 134, cy - 18)
    tail.quadTo(cx - 182, cy + 12, cx - 170, cy + 92)
    c.drawPath(tail, stroke_paint(INK, 12))
    c.drawPath(tail, stroke_paint("#D9C8A6", 7))
    c.drawOval(sk.Rect.MakeXYWH(cx - 182, cy + 84, 24, 34), fill_paint("#2A1D2B"))
    # Tapered articulated legs with dark hooves
    for lx, back in [(cx - 96, True), (cx - 48, False), (cx + 52, True), (cx + 98, False)]:
        leg = sk.Path()
        leg.moveTo(lx - 18, cy + 28)
        leg.lineTo(lx + 18, cy + 28)
        leg.lineTo(lx + 11, cy + 146)
        leg.lineTo(lx - 11, cy + 146)
        leg.close()
        c.drawPath(leg, fill_paint("#CFC09D" if back else "#E6D6B5"))
        c.drawPath(leg, stroke_paint(INK, 2.8))
        # Hoof
        c.drawRect(sk.Rect.MakeXYWH(lx - 13, cy + 144, 28, 16), fill_paint("#2B1B17"))
        c.drawRect(sk.Rect.MakeXYWH(lx - 13, cy + 144, 28, 16), stroke_paint(INK, 2.0))
        draw_brass_pin(c, lx, cy + 44, 5.5)
    # Flowing bull body + chest dewlap
    body = sk.Path()
    body.moveTo(cx - 138, cy - 28)
    body.cubicTo(cx - 130, cy - 92, cx + 10, cy - 98, cx + 52, cy - 118)
    body.cubicTo(cx + 95, cy - 138, cx + 132, cy - 102, cx + 144, cy - 66)
    body.cubicTo(cx + 150, cy - 12, cx + 135, cy + 46, cx + 92, cy + 62)
    body.quadTo(cx, cy + 88, cx - 102, cy + 62)
    body.quadTo(cx - 144, cy + 44, cx - 138, cy - 28)
    body.close()
    c.drawPath(body, fill_paint("#E6D6B5"))
    c.drawPath(body, stroke_paint(INK, 3.2))
    # Ornate crimson & gold royal saddle cloth
    saddle = sk.Path()
    saddle.moveTo(cx - 82, cy - 70)
    saddle.lineTo(cx + 58, cy - 74)
    saddle.lineTo(cx + 68, cy + 12)
    saddle.quadTo(cx - 12, cy + 28, cx - 92, cy + 12)
    saddle.close()
    c.drawPath(saddle, fill_paint(CRIMSON))
    c.drawPath(saddle, stroke_paint(GOLD, 3.2))
    draw_filigree_line(c, cx - 72, cy + 4, cx + 50, cy + 4, 12, 2.6, "#FFF2C0", 0.92)
    # Sculpted bull head & curved gilded horns
    head = sk.Path()
    head.moveTo(cx + 116, cy - 98)
    head.quadTo(cx + 162, cy - 112, cx + 210, cy - 68)
    head.quadTo(cx + 218, cy - 44, cx + 196, cy - 36)
    head.quadTo(cx + 156, cy - 28, cx + 124, cy - 52)
    head.close()
    c.drawPath(head, fill_paint("#E6D6B5"))
    c.drawPath(head, stroke_paint(INK, 3.0))
    for oy in (-104, -92):
        hn = sk.Path()
        hn.moveTo(cx + 148, cy + oy)
        hn.quadTo(cx + 164, cy + oy - 56, cx + 204, cy + oy - 48)
        c.drawPath(hn, stroke_paint(INK, 10.5))
        c.drawPath(hn, stroke_paint(GOLD, 6.2))
    # Ear + almond eye + nose ring
    c.drawOval(sk.Rect.MakeXYWH(cx + 116, cy - 94, 24, 14), fill_paint("#D9C8A6"))
    c.drawOval(sk.Rect.MakeXYWH(cx + 116, cy - 94, 24, 14), stroke_paint(INK, 2.0))
    c.drawCircle(cx + 164, cy - 72, 4.8, fill_paint(INK))
    c.drawCircle(cx + 204, cy - 44, 7.0, stroke_paint(GOLD, 2.6))
    # Brass bell collar garland
    draw_filigree_arc(c, cx + 112, cy - 20, 42, 22, 150, 7, 4.8, GOLD, 0.96)
    draw_brass_pin(c, cx + 118, cy - 62, 6.5)

def draw_dadhichi_puppet(c: sk.Canvas, w: int, h: int):
    cx, cy = w * 0.5, h * 0.52
    # Ascetic saffron dhoti
    skt = sk.Path()
    skt.moveTo(cx - 42, cy + 40)
    skt.lineTo(cx + 42, cy + 40)
    skt.lineTo(cx + 58, cy + 245)
    skt.lineTo(cx - 58, cy + 245)
    skt.close()
    c.drawPath(skt, fill_paint("#D97A2B"))
    c.drawPath(skt, stroke_paint(INK, 3.0))
    # Slender torso
    c.drawRect(sk.Rect.MakeXYWH(cx - 42, cy - 74, 84, 118), fill_paint("#D69B66"))
    c.drawRect(sk.Rect.MakeXYWH(cx - 42, cy - 74, 84, 118), stroke_paint(INK, 2.8))
    # Head + white hair bun + flowing beard
    c.drawOval(sk.Rect.MakeXYWH(cx - 32, cy - 178, 64, 72), fill_paint("#D69B66"))
    c.drawOval(sk.Rect.MakeXYWH(cx - 32, cy - 178, 64, 72), stroke_paint(INK, 2.8))
    c.drawCircle(cx - 22, cy - 186, 20, fill_paint("#EFE6D5"))
    c.drawCircle(cx - 22, cy - 186, 20, stroke_paint(INK, 2.2))
    bd = sk.Path()
    bd.moveTo(cx + 8, cy - 122)
    bd.quadTo(cx + 38, cy - 78, cx + 12, cy - 30)
    bd.quadTo(cx - 10, cy - 72, cx - 10, cy - 122)
    bd.close()
    c.drawPath(bd, fill_paint("#F2EBDC"))
    c.drawPath(bd, stroke_paint(INK, 2.0))
    c.drawCircle(cx + 16, cy - 150, 4.0, fill_paint(INK))
    # Raised warning arm + staff
    c.drawLine(cx + 42, cy - 60, cx + 92, cy - 106, stroke_paint(INK, 20))
    c.drawLine(cx + 42, cy - 60, cx + 92, cy - 106, stroke_paint("#D69B66", 13))
    c.drawLine(cx + 96, cy - 180, cx + 96, cy + 250, stroke_paint("#6E3D22", 8.0))
    draw_brass_pin(c, cx + 42, cy - 60, 6.0)

def draw_yogagni_flame(c: sk.Canvas, w: int, h: int):
    cx, cy = w * 0.5, h * 0.85
    for sc, col, a in [(1.0, "#D62828", 0.82), (0.78, "#F77F00", 0.90), (0.52, "#FCBF49", 0.94), (0.28, "#FFF7D6", 0.98)]:
        p = sk.Path()
        p.moveTo(cx - 115 * sc, cy)
        p.cubicTo(cx - 165 * sc, cy - 220 * sc, cx - 50 * sc, cy - 370 * sc, cx, cy - 520 * sc)
        p.cubicTo(cx + 50 * sc, cy - 370 * sc, cx + 165 * sc, cy - 220 * sc, cx + 115 * sc, cy)
        p.close()
        c.drawPath(p, fill_paint(col, a))

def generate_puppets_and_props():
    save_puppet_png("shiva", 520, 680, lambda c, w, h: draw_male_deity_puppet(
        c, w, h, "#5A87A3", "#8E4B23", "#2A1F2B", "shiva", "trishula", halo_col="#FFE494"), seed=11)
    save_puppet_png("sati", 520, 680, lambda c, w, h: draw_female_deity_puppet(
        c, w, h, "#E0A55A", "#B82424", GOLD, False, "#FFE596", False), seed=12)
    save_puppet_png("sati_veil", 520, 680, lambda c, w, h: draw_female_deity_puppet(
        c, w, h, "#E0A55A", "#B82424", GOLD, False, "#FFBF69", True), seed=13)
    save_puppet_png("daksha", 520, 680, lambda c, w, h: draw_male_deity_puppet(
        c, w, h, "#C87D4B", "#1D6B53", "#A62626", "daksha", "", halo_col=None), seed=14)
    save_puppet_png("daksha_goat", 520, 680, lambda c, w, h: draw_male_deity_puppet(
        c, w, h, "#C87D4B", "#1D6B53", "#A62626", "daksha", "", goat_head=True, halo_col=None), seed=15)
    save_puppet_png("vishnu", 520, 680, lambda c, w, h: draw_male_deity_puppet(
        c, w, h, "#346A9A", "#E6B422", "#B82424", "vishnu", "chakra", halo_col="#FFF0A8"), seed=16)
    save_puppet_png("rama", 520, 680, lambda c, w, h: draw_male_deity_puppet(
        c, w, h, "#3D7E8F", "#E6B422", "#B82424", "rama", "bow", halo_col="#9FE1FF"), seed=17)
    save_puppet_png("virabhadra", 640, 720, lambda c, w, h: draw_male_deity_puppet(
        c, w, h, "#9E2020", "#2A1215", "#D62828", "virabhadra", "trishula", multi_arm=True, halo_col="#FF595E"), seed=18)
    save_puppet_png("mahakali", 600, 700, lambda c, w, h: draw_female_deity_puppet(
        c, w, h, "#2C1838", "#8F1820", "#F6C453", True, "#D62828", False), seed=19)
    save_puppet_png("nandi", 540, 440, lambda c, w, h: draw_nandi_puppet(c, w, h), seed=20)
    save_puppet_png("dadhichi", 460, 640, lambda c, w, h: draw_dadhichi_puppet(c, w, h), seed=21)
    save_puppet_png("parvati_glow", 520, 680, lambda c, w, h: draw_female_deity_puppet(
        c, w, h, "#FFE9A6", "#F6C453", "#FFF8DE", False, "#8CE0FF", False), seed=22)

    # Prop: Yogagni flame
    surf = sk.Surface(340, 560)
    draw_yogagni_flame(surf.getCanvas(), 340, 560)
    surf.makeImageSnapshot().save(str(PROPS_DIR / "yogagni.png"), sk.kPNG)

    # Write chatgpt_skills character JSONs (with hierarchical layer references!)
    cast_defs = [
        ("shiva", "Mahadeva Shiva", "puppets/shiva.png", 260, 610, 1.0),
        ("sati", "Devi Sati", "puppets/sati.png", 260, 610, 0.94),
        ("sati_veil", "Devi Sati (Yogagni)", "puppets/sati_veil.png", 260, 610, 0.94),
        ("daksha", "Daksha Prajapati", "puppets/daksha.png", 260, 610, 1.0),
        ("daksha_goat", "Daksha (Goat-headed)", "puppets/daksha_goat.png", 260, 610, 1.0),
        ("vishnu", "Sri Maha Vishnu", "puppets/vishnu.png", 260, 610, 1.0),
        ("rama", "Sri Rama", "puppets/rama.png", 260, 610, 0.96),
        ("virabhadra", "Virabhadra", "puppets/virabhadra.png", 320, 630, 1.12),
        ("mahakali", "Mahakali", "puppets/mahakali.png", 300, 620, 1.06),
        ("nandi", "Nandishvara", "puppets/nandi.png", 270, 390, 0.95),
        ("dadhichi", "Dadhichi Maharshi", "puppets/dadhichi.png", 230, 570, 0.96),
        ("parvati_glow", "Adi Shakti / Parvati", "puppets/parvati_glow.png", 260, 610, 0.92),
    ]
    for cid, name, rel, px, py, sc in cast_defs:
        doc = {
            "id": cid,
            "name": name,
            "appearance": f"Traditional Andhra Tholu Bommalata shadow puppet of {name}",
            "skin": "e0a55a",
            "palette": {"cloth": "b82424", "sash": "f6c453", "metal": "d4a853", "hair": "1b111c"},
            "scale": sc,
            "layers": [
                {
                    "file": rel,
                    "at": [0, 330],
                    "pivot": [px, py],
                    "scale": 1.0,
                    "keys": {
                        "*": [
                            [0.0, 0, 0, -1.2, 1.0, 1.0],
                            [0.5, 0, -6, 1.2, 1.0, 1.0],
                            [1.0, 0, 0, -1.2, 1.0, 1.0],
                        ]
                    },
                }
            ],
        }
        (CHARS / f"{cid}.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  [PUPPETS] Created {len(cast_defs)} custom Tholu Bommalata puppets & character JSONs.")

def main():
    print("[ART] Generating Tholu Bommalata backdrops...")
    generate_backgrounds()
    print("[ART] Generating Tholu Bommalata articulated puppets & props...")
    generate_puppets_and_props()
    print("[ART] Done!")

if __name__ == "__main__":
    main()
