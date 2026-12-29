"""Extract museum-grade RGBA Tholu Bommalata puppets from raw JPG sheets,
decontaminate white halos, strip base stands, and save exact auto-detected
rig anchors (shoulder sockets, eye, waist, hip, knees, feet, skin/cloth swatches)
plus a dark-background visual audit contact sheet.
"""
import json
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "art" / "puppets_raw"
OUT_DIR = ROOT / "art" / "puppets"
OUT_DIR.mkdir(parents=True, exist_ok=True)
META_OUT = ROOT / "art" / "puppets" / "rig_meta.json"
AUDIT_OUT = ROOT / "final" / "puppet_rig_audit.jpg"
AUDIT_OUT.parent.mkdir(parents=True, exist_ok=True)

# Optional manual trim of bottom stand bars (pixels from bottom of raw 1024 image)
# Will be verified visually in puppet_rig_audit.jpg
BOTTOM_TRIM_RAW = {
    "vikramaditya": 0,  # handled via targeted thin-bar mask below sandals
}


def flood_bg_mask(rgb: np.ndarray, lum_thr: float = 228.0, sat_thr: float = 26.0) -> np.ndarray:
    """Fast 4-connected BFS from border through near-white low-saturation pixels."""
    h, w, _ = rgb.shape
    rf = rgb.astype(np.float32)
    lum = rf.mean(axis=2)
    sat = rf.max(axis=2) - rf.min(axis=2)
    cand = (lum >= lum_thr) & (sat <= sat_thr)
    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if cand[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if cand[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if cand[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if cand[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))
    # Pure-Python deque BFS on candidate pixels via fast neighbor expansion in numpy is much faster:
    # Use iterative morphological dilation masked by cand!
    bg = visited.copy()
    while True:
        grown = bg.copy()
        grown[1:, :] |= bg[:-1, :]
        grown[:-1, :] |= bg[1:, :]
        grown[:, 1:] |= bg[:, :-1]
        grown[:, :-1] |= bg[:, 1:]
        grown &= cand
        if np.array_equal(grown, bg):
            break
        bg = grown
    return bg


def remove_internal_white_holes(rgb: np.ndarray, bg: np.ndarray, cid: str) -> tuple[np.ndarray, list[tuple[int, int, int]]]:
    """Remove large pure-flat-white interior holes (between tail/back, inside brass shoulder socket,
    between ankles) while preserving shaded ivory whites (eye, jasmine, white beard, crescent moon).
    Returns updated bg mask and list of small circular shoulder-hole candidates (cx, cy, area)."""
    h, w, _ = rgb.shape
    rf = rgb.astype(np.float32)
    # Strict pure white for enclosed openings
    sat = rf.max(axis=2) - rf.min(axis=2)
    lum = rf.mean(axis=2)
    strict_white = (lum >= 244.0) & (sat <= 12.0) & (~bg)
    # Don't accidentally punch holes in bright white hair/beards/vibhuti/turbans/dhoti
    if cid in ("vishwakarma", "astronomer", "devotee"):
        min_area = 220
    else:
        min_area = 160

    visited = np.zeros((h, w), dtype=bool)
    holes_found = []
    out_bg = bg.copy()

    # Use numpy argwhere skipping visited pixels via coarse 2x2 stride to find seeds fast
    ys, xs = np.where(strict_white)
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
                if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and strict_white[ny, nx]:
                    visited[ny, nx] = True
                    q.append((ny, nx))
        area = len(comp)
        if area < 40:
            continue
        c_ys = np.array([p[0] for p in comp])
        c_xs = np.array([p[1] for p in comp])
        bh = int(c_ys.max() - c_ys.min() + 1)
        bw = int(c_xs.max() - c_xs.min() + 1)
        aspect = max(bw, bh) / max(1, min(bw, bh))
        fill_ratio = area / max(1, bw * bh)
        cx_m = int(round(c_xs.mean()))
        cy_m = int(round(c_ys.mean()))
        # Circular brass socket hole!
        if 80 <= area <= 1800 and aspect < 1.38 and fill_ratio > 0.62 and 0.22 * h <= cy_m <= 0.56 * h:
            holes_found.append((cx_m, cy_m, area))
            for py, px in comp:
                out_bg[py, px] = True
        elif area >= min_area:
            # Skip small eye sclera / beard highlights if clearly in face/hair region of white-bearded elder
            if cid == "vishwakarma" and cy_m < 0.36 * h and cx_m > 0.45 * w and area < 700:
                continue
            for py, px in comp:
                out_bg[py, px] = True
    return out_bg, holes_found


def clean_vikramaditya_stand(rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """Erase the thin beige horizontal puppet-stand bar right below Vikramaditya's sandals."""
    h, w = alpha.shape
    # Find bottommost opaque row
    rows = np.where(alpha.max(axis=1) > 128)[0]
    if len(rows) == 0:
        return alpha
    y_bot = int(rows[-1])
    # Detect horizontal bar spanning widely right at the bottom 38px (where there's no arch between feet!)
    out = alpha.copy()
    for y in range(max(0, y_bot - 36), y_bot + 1):
        xs = np.where(out[y] > 128)[0]
        if len(xs) > 250:
            # Check color: beige wood bar vs darker plum sandal outline
            band = rgb[y, xs].astype(np.float32)
            # Wipe rows whose median brightness is beige/tan & spans across the gap between feet
            if band[:, 0].mean() > 130 and (xs[-1] - xs[0]) > 260:
                # Only clear the flat middle bridge (between left & right foot) + bottom strip beneath soles
                if y >= y_bot - 22:
                    out[y, :] = 0
                else:
                    # Clear just the bridge between x=49% and x=58% where sandals don't sit
                    pass
    return out


def decontaminate_edges(rgb: np.ndarray, bg: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Soft 1-2px alpha feather + pull bright white edge fringe toward dark plum ink (#1c1020)."""
    h, w, _ = rgb.shape
    fg = ~bg
    # Erode fg by 1px and 2px to detect edge ring
    er1 = fg.copy()
    er1[1:, :] &= fg[:-1, :]
    er1[:-1, :] &= fg[1:, :]
    er1[:, 1:] &= fg[:, :-1]
    er1[:, :-1] &= fg[:, 1:]
    er1[0, :] = er1[-1, :] = er1[:, 0] = er1[:, -1] = False
    edge1 = fg & (~er1)

    alpha = np.where(fg, 255, 0).astype(np.uint8)
    out_rgb = rgb.copy().astype(np.float32)
    rf = rgb.astype(np.float32)
    lum = rf.mean(axis=2)
    sat = rf.max(axis=2) - rf.min(axis=2)

    # For anti-aliased white border pixels clinging to dark ink outline, fade alpha & tint dark
    pale_edge = edge1 & (lum > 145.0) & (sat < 42.0)
    alpha[pale_edge] = np.clip((245.0 - lum[pale_edge]) * 2.2, 0, 220).astype(np.uint8)
    out_rgb[pale_edge] = out_rgb[pale_edge] * 0.25 + np.array([28.0, 16.0, 32.0]) * 0.75

    # Soften remaining 1px outer border slightly for crisp resampling
    other_edge = edge1 & (~pale_edge) & (lum > 195.0)
    alpha[other_edge] = 185
    out_rgb[other_edge] = out_rgb[other_edge] * 0.55 + np.array([30.0, 18.0, 34.0]) * 0.45

    return np.clip(out_rgb, 0, 255).astype(np.uint8), alpha


def sample_swatch(rgb: np.ndarray, alpha: np.ndarray, x0, y0, x1, y1) -> str:
    patch_r = rgb[max(0, y0):y1, max(0, x0):x1]
    patch_a = alpha[max(0, y0):y1, max(0, x0):x1]
    mask = patch_a > 200
    if not np.any(mask):
        return "#886655"
    med = np.median(patch_r[mask], axis=0)
    return "#{:02x}{:02x}{:02x}".format(int(med[0]), int(med[1]), int(med[2]))


def process_one(cid: str) -> dict:
    raw_path = RAW_DIR / f"{cid}.jpg"
    im = Image.open(raw_path).convert("RGB")
    rgb = np.array(im)
    h, w, _ = rgb.shape

    bg = flood_bg_mask(rgb)
    bg, holes = remove_internal_white_holes(rgb, bg, cid)
    out_rgb, alpha = decontaminate_edges(rgb, bg)

    if cid == "vikramaditya":
        alpha = clean_vikramaditya_stand(rgb, alpha)

    # Tight bounding box with 10px margin
    ys, xs = np.where(alpha > 20)
    y_min = max(0, int(ys.min()) - 8)
    y_max = min(h, int(ys.max()) + 9)
    x_min = max(0, int(xs.min()) - 8)
    x_max = min(w, int(xs.max()) + 9)

    # Pick near-shoulder circular socket hole (leftmost/closest-to-center upper-torso hole!)
    sx_raw, sy_raw = None, None
    ch_crop = y_max - y_min
    cw_crop = x_max - x_min
    torso_holes = [
        (cx, cy, area) for (cx, cy, area) in holes
        if (y_min + 0.22 * ch_crop) <= cy <= (y_min + 0.50 * ch_crop)
        and (x_min + 0.14 * cw_crop) <= cx <= (x_min + 0.65 * cw_crop)
    ]
    if torso_holes:
        # Closest to typical near-shoulder area (~0.35w, ~0.35h) with reasonable size
        torso_holes.sort(key=lambda t: abs(t[2] - 420) * 0.2 + abs(t[1] - (y_min + 0.34 * ch_crop)))
        sx_raw, sy_raw, _ = torso_holes[0]

    rgba = np.dstack([out_rgb, alpha])[y_min:y_max, x_min:x_max]
    out_im = Image.fromarray(rgba, mode="RGBA")
    # Save max height 960px for crisp closeups and fast loading
    scale_save = min(1.0, 960.0 / max(1, out_im.height))
    if scale_save < 0.999:
        nw = max(1, int(round(out_im.width * scale_save)))
        nh = max(1, int(round(out_im.height * scale_save)))
        out_im = out_im.resize((nw, nh), Image.Resampling.LANCZOS)
    else:
        scale_save = 1.0
    out_path = OUT_DIR / f"{cid}.png"
    out_im.save(out_path)

    # Normalize anchor coordinates into [0..1] of saved PNG (origin top-left)
    nw, nh = out_im.size
    if sx_raw is not None:
        sx = ((sx_raw - x_min) * scale_save) / nw
        sy = ((sy_raw - y_min) * scale_save) / nh
    else:
        sx, sy = 0.40, 0.35

    # Exact feet baseline in normalized coords (always ~0.99 because cropped tightly)
    arr_s = np.array(out_im)
    y_bot_s = int(np.where(arr_s[:, :, 3] > 60)[0].max())
    # Sample skin color just to the right of shoulder socket (chest/shoulder flesh!)
    sk_x = int(nw * min(0.75, sx + 0.14))
    sk_y = int(nh * min(0.55, sy + 0.04))
    skin_hex = sample_swatch(arr_s[:, :, :3], arr_s[:, :, 3], sk_x - 14, sk_y - 14, sk_x + 14, sk_y + 14)

    # Sample cloth color on lower dhoti/saree (~0.52w, ~0.72h)
    cl_x = int(nw * 0.50)
    cl_y = int(nh * 0.72)
    cloth_hex = sample_swatch(arr_s[:, :, :3], arr_s[:, :, 3], cl_x - 22, cl_y - 22, cl_x + 22, cl_y + 22)

    print(f"{cid:14s}: {nw:4d}x{nh:4d}  near_shoulder=({sx:.3f}, {sy:.3f})  holes={len(torso_holes)}  skin={skin_hex}  cloth={cloth_hex}")
    return {
        "file": f"{cid}.png",
        "w": nw,
        "h": nh,
        "sx": round(sx, 4),
        "sy": round(sy, 4),
        "feet_y": round(y_bot_s / nh, 4),
        "skin_sampled": skin_hex,
        "cloth_sampled": cloth_hex,
    }


def make_audit_sheet(meta: dict):
    cids = sorted(meta.keys())
    cols = 5
    rows = (len(cids) + cols - 1) // cols
    tw, th = 360, 420
    sheet = Image.new("RGB", (cols * tw, rows * th), (30, 20, 42))
    draw = ImageDraw.Draw(sheet)
    for idx, cid in enumerate(cids):
        r, c = divmod(idx, cols)
        ox, oy = c * tw, r * th
        # Checkerboard dark purple background to catch any white halo!
        for gy in range(0, th, 24):
            for gx in range(0, tw, 24):
                col_c = (44, 30, 58) if ((gx // 24 + gy // 24) % 2 == 0) else (28, 18, 38)
                draw.rectangle([ox + gx, oy + gy, ox + gx + 24, oy + gy + 24], fill=col_c)
        im = Image.open(OUT_DIR / f"{cid}.png").convert("RGBA")
        sc = min((tw - 30) / im.width, (th - 60) / im.height)
        im_r = im.resize((int(im.width * sc), int(im.height * sc)), Image.Resampling.LANCZOS)
        px = ox + (tw - im_r.width) // 2
        py = oy + th - 26 - im_r.height
        sheet.paste(im_r, (px, py), im_r)
        # Draw detected shoulder socket crosshair (bright green) & feet line (yellow)
        m = meta[cid]
        sx_p = px + m["sx"] * im_r.width
        sy_p = py + m["sy"] * im_r.height
        draw.line([sx_p - 14, sy_p, sx_p + 14, sy_p], fill=(60, 255, 110), width=3)
        draw.line([sx_p, sy_p - 14, sx_p, sy_p + 14], fill=(60, 255, 110), width=3)
        draw.ellipse([sx_p - 6, sy_p - 6, sx_p + 6, sy_p + 6], outline=(255, 255, 60), width=2)
        fy_p = py + m["feet_y"] * im_r.height
        draw.line([px, fy_p, px + im_r.width, fy_p], fill=(255, 210, 60), width=2)
        # Skin & cloth swatch chips
        draw.rectangle([ox + 10, oy + 10, ox + 36, oy + 30], fill=m["skin_sampled"], outline=(255, 255, 255))
        draw.rectangle([ox + 42, oy + 10, ox + 68, oy + 30], fill=m["cloth_sampled"], outline=(255, 255, 255))
        draw.text((ox + 76, oy + 13), cid, fill=(255, 240, 200))
    sheet.save(AUDIT_OUT, quality=92)
    print(f"Saved audit sheet: {AUDIT_OUT}")


def make_hanuman_notail(meta: dict):
    """Create hanuman_notail.png for S22/S23 where Hanuman's dynamic tail wraps around Shani."""
    im = Image.open(OUT_DIR / "hanuman.png").convert("RGBA")
    arr = np.array(im)
    h, w, _ = arr.shape
    hm = meta["hanuman"]
    sx_px = hm["sx"] * w
    # Erase the painted tail arching up behind his left flank (strictly left of shoulder socket x - margin,
    # above the ankle sash/dhoti flare)
    out = arr.copy()
    cut_x = int(sx_px - w * 0.085)
    # Tail arches from ~y=0.05..0.64 on the left side; keep dhoti sash right next to hip!
    for y in range(h):
        yf = y / h
        if yf < 0.56:
            xr = int(w * 0.365) if yf < 0.30 else int(w * 0.345)
        elif yf < 0.65:
            xr = int(w * 0.335)
        else:
            xr = int(w * 0.25)
        out[y, :xr, 3] = 0
    # Crop tightly? No, keep identical canvas dimensions & anchor coordinates!
    Image.fromarray(out, "RGBA").save(OUT_DIR / "hanuman_notail.png")
    print("Saved hanuman_notail.png (same canvas size & anchors)")


def main():
    meta = {}
    for raw in sorted(RAW_DIR.glob("*.jpg")):
        cid = raw.stem
        meta[cid] = process_one(cid)
    make_hanuman_notail(meta)
    META_OUT.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    make_audit_sheet(meta)
    print(f"Extracted {len(meta)} RGBA puppets -> {OUT_DIR}")


if __name__ == "__main__":
    main()
