"""Extract the 4 new v4 painted puppets (stranger, guard, princess, astronomer)
and 8 new painted Tholu Bommalata props/creatures into crisp decontaminated RGBA PNGs.
Updates rig_meta.json and generates final/v4_assets_audit.jpg on dark checkerboard.
"""
import json
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import sys

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
from extract_puppets import decontaminate_edges, flood_bg_mask  # noqa: E402

ROOT = SCRIPTS.parent
PUP_RAW = ROOT / "art" / "puppets_raw"
PUP_OUT = ROOT / "art" / "puppets"
PROP_RAW = ROOT / "art" / "props_raw"
PROP_OUT = ROOT / "art" / "props"
PROP_OUT.mkdir(parents=True, exist_ok=True)
META_PATH = PUP_OUT / "rig_meta.json"
AUDIT_PATH = ROOT / "final" / "v4_assets_audit.jpg"


def remove_bg_holes_careful(rgb: np.ndarray, bg: np.ndarray, min_area: int = 120, protect_white_stripes: bool = False) -> tuple[np.ndarray, list]:
    """Remove enclosed pure-white (#f5f5f5..#ffffff) background pockets (chariot arch, horse legs,
    idol pillars, brass shoulder socket hole) without erasing painted white horses, vibhuti, or turbans."""
    h, w, _ = rgb.shape
    rf = rgb.astype(np.float32)
    lum = rf.mean(axis=2)
    sat = rf.max(axis=2) - rf.min(axis=2)
    strict = (lum >= 246.0) & (sat <= 10.0) & (~bg)
    if protect_white_stripes:
        strict &= (lum >= 250.0) & (sat <= 6.0)
    visited = np.zeros((h, w), dtype=bool)
    out = bg.copy()
    holes = []
    ys, xs = np.where(strict)
    for y0, x0 in zip(ys[::4], xs[::4]):
        if visited[y0, x0]:
            continue
        comp = []
        q = deque([(int(y0), int(x0))])
        visited[y0, x0] = True
        while q:
            cy, cx = q.popleft()
            comp.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and strict[ny, nx]:
                    visited[ny, nx] = True
                    q.append((ny, nx))
        area = len(comp)
        if area < 40:
            continue
        c_ys = np.array([pt[0] for pt in comp])
        c_xs = np.array([pt[1] for pt in comp])
        bh, bw = int(c_ys.max() - c_ys.min() + 1), int(c_xs.max() - c_xs.min() + 1)
        aspect = max(bw, bh) / max(1, min(bw, bh))
        fill_r = area / max(1, bw * bh)
        cx_m, cy_m = int(round(c_xs.mean())), int(round(c_ys.mean()))
        if 80 <= area <= 1800 and aspect < 1.38 and fill_r > 0.62 and 0.20 * h <= cy_m <= 0.56 * h:
            holes.append((cx_m, cy_m, area))
            for py, px in comp:
                out[py, px] = True
        elif area >= min_area:
            if protect_white_stripes and cy_m < 0.50 * h and 0.30 * w < cx_m < 0.68 * w and area < 5000:
                continue
            for py, px in comp:
                out[py, px] = True
    return out, holes


def extract_one(raw_path: Path, out_path: Path, max_dim: int = 960, min_hole: int = 120, protect_white: bool = False):
    rgb = np.array(Image.open(raw_path).convert("RGB"))
    h, w, _ = rgb.shape
    bg = flood_bg_mask(rgb, lum_thr=230.0, sat_thr=24.0)
    bg, holes = remove_bg_holes_careful(rgb, bg, min_area=min_hole, protect_white_stripes=protect_white)
    out_rgb, alpha = decontaminate_edges(rgb, bg)
    ys, xs = np.where(alpha > 20)
    y0, y1 = max(0, int(ys.min()) - 6), min(h, int(ys.max()) + 7)
    x0, x1 = max(0, int(xs.min()) - 6), min(w, int(xs.max()) + 7)
    rgba = np.dstack([out_rgb, alpha])[y0:y1, x0:x1]
    im = Image.fromarray(rgba, "RGBA")
    sc = min(1.0, max_dim / max(im.width, im.height))
    if sc < 0.999:
        im = im.resize((int(round(im.width * sc)), int(round(im.height * sc))), Image.Resampling.LANCZOS)
    else:
        sc = 1.0
    im.save(out_path)
    arr_s = np.array(im)
    y_bot = int(np.where(arr_s[:, :, 3] > 60)[0].max())
    return im.size, (x0, y0, sc, y1 - y0, x1 - x0), holes, y_bot / im.height


def main():
    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    new_pups = {
        "stranger": dict(
            skin="#9e7b56", skin_hi="#c9a47a", skin_sh="#5e452d", cloth="#2e2d3b", gold="#a898c2",
            fx=0.72, fy=0.33, ex=0.69, ey=0.145, wy=0.50, l1=0.172, l2=0.160,
            arm_w=0.048, is_fem=False, is_boy=False, height_mult=0.98,
        ),
        "guard": dict(
            skin="#a6724c", skin_hi="#d19d74", skin_sh="#633e24", cloth="#2e5c66", gold="#cfa044",
            fx=0.71, fy=0.37, ex=0.66, ey=0.225, wy=0.53, l1=0.172, l2=0.160,
            arm_w=0.056, is_fem=False, is_boy=False, height_mult=0.98,
        ),
        "princess": dict(
            skin="#eab98e", skin_hi="#fcdcc0", skin_sh="#a8754e", cloth="#147a7c", gold="#e2b44c",
            fx=0.70, fy=0.32, ex=0.66, ey=0.145, wy=0.47, l1=0.168, l2=0.156,
            arm_w=0.044, is_fem=True, is_boy=False, height_mult=0.93,
        ),
        "astronomer": dict(
            skin="#b87d52", skin_hi="#dfa77b", skin_sh="#73482c", cloth="#efe6d5", gold="#cfa044",
            fx=0.69, fy=0.34, ex=0.68, ey=0.195, wy=0.50, l1=0.172, l2=0.160,
            arm_w=0.048, is_fem=False, is_boy=False, height_mult=0.94,
        ),
    }

    audit_items = []
    for cid, spec in new_pups.items():
        (nw, nh), (x0, y0, sc, ch, cw), holes, fy_norm = extract_one(
            PUP_RAW / f"{cid}.jpg", PUP_OUT / f"{cid}.png", max_dim=960, min_hole=150,
            protect_white=(cid in ("astronomer",)),
        )
        # Find shoulder hole cleanly
        th = [(cx, cy, a) for cx, cy, a in holes if (y0 + 0.22 * ch) <= cy <= (y0 + 0.50 * ch) and (x0 + 0.14 * cw) <= cx <= (x0 + 0.65 * cw)]
        if th:
            th.sort(key=lambda t: abs(t[2] - 420) * 0.2 + abs(t[1] - (y0 + 0.34 * ch)))
            sx = ((th[0][0] - x0) * sc) / nw
            sy = ((th[0][1] - y0) * sc) / nh
        else:
            sx, sy = 0.28, 0.33
        entry = dict(file=f"{cid}.png", w=nw, h=nh, sx=round(sx, 4), sy=round(sy, 4), feet_y=round(fy_norm, 4), skin_sampled=spec["skin"], cloth_sampled=spec["cloth"], **spec)
        meta[cid] = entry
        audit_items.append((cid, PUP_OUT / f"{cid}.png", (sx, sy)))
        print(f"PUPPET {cid:12s}: {nw:4d}x{nh:4d} shoulder=({sx:.3f},{sy:.3f}) holes={len(th)}")

    META_PATH.write_text(json.dumps(meta, indent=2), encoding="utf-8")

    # Extract 8 hero painted props!
    prop_cfg = {
        "surya_chariot": dict(max_dim=1400, min_hole=200, protect_white=False),
        "golden_mare": dict(max_dim=960, min_hole=160, protect_white=False),
        "black_stallion": dict(max_dim=960, min_hole=160, protect_white=False),
        "crow": dict(max_dim=960, min_hole=160, protect_white=False),
        "oil_press": dict(max_dim=768, min_hole=180, protect_white=False),
        "shani_idol": dict(max_dim=960, min_hole=180, protect_white=False),
        "baby_shani": dict(max_dim=640, min_hole=160, protect_white=False),
        "shiva_lingam": dict(max_dim=768, min_hole=180, protect_white=True),
    }
    for name, cfg in prop_cfg.items():
        (nw, nh), _, _, _ = extract_one(PROP_RAW / f"{name}.jpg", PROP_OUT / f"{name}.png", **cfg)
        audit_items.append((name, PROP_OUT / f"{name}.png", None))
        print(f"PROP   {name:14s}: {nw:4d}x{nh:4d}")

    # Build dark-checkerboard audit sheet for all 12 new RGBA assets
    cols, rows = 4, 3
    tw, th_c = 420, 380
    sheet = Image.new("RGB", (cols * tw, rows * th_c), (26, 18, 38))
    draw = ImageDraw.Draw(sheet)
    for idx, (label, path, sock) in enumerate(audit_items):
        r, c = divmod(idx, cols)
        ox, oy = c * tw, r * th_c
        for gy in range(0, th_c, 24):
            for gx in range(0, tw, 24):
                draw.rectangle([ox + gx, oy + gy, ox + gx + 24, oy + gy + 24], fill=(44, 30, 58) if ((gx // 24 + gy // 24) % 2 == 0) else (28, 18, 38))
        im = Image.open(path).convert("RGBA")
        sc = min((tw - 28) / im.width, (th_c - 48) / im.height)
        imr = im.resize((int(im.width * sc), int(im.height * sc)), Image.Resampling.LANCZOS)
        px = ox + (tw - imr.width) // 2
        py = oy + th_c - 18 - imr.height
        sheet.paste(imr, (px, py), imr)
        if sock is not None:
            sx_p, sy_p = px + sock[0] * imr.width, py + sock[1] * imr.height
            draw.ellipse([sx_p - 8, sy_p - 8, sx_p + 8, sy_p + 8], outline=(60, 255, 110), width=3)
        draw.text((ox + 12, oy + 10), label, fill=(255, 240, 200))
    sheet.save(AUDIT_PATH, quality=92)
    print(f"Saved audit sheet -> {AUDIT_PATH}")


if __name__ == "__main__":
    main()
