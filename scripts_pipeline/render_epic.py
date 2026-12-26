"""Render Shiva-Shakti Part 1 (The Sati Saga) at 1920x1080 30fps H.264 BT.709
with authentic Tholu Bommalata animation:
  - Slow parallax push-in / pull-out (1.0x -> 1.07x)
  - 2D puppet breathing sway & rod-pivot tilt
  - Live oil-lamp screen flicker
  - Floating dust motes, golden embers, falling petals, Yogagni glow, lightning flashes
  - Smooth cross-dissolves across shots & fades between chapters
  - Hardware-accelerated or multi-process parallel shot encoding (with local cache!)
  - Final concat + sidechain-ducked Telugu voiceover & classical BGM + burned Telugu ASS subtitles
Also writes sati_saga/final/storyboard.jpg and sati_saga/final/film.qc.json.
"""
import argparse
import concurrent.futures as cf
import json
import math
import os
import random
import subprocess
import sys
import time
from pathlib import Path
import numpy as np
from PIL import Image
import skia as sk

ROOT = Path(__file__).resolve().parents[1]
PROJ = ROOT / "sati_saga"
ART = PROJ / "art"
CACHE = PROJ / "cache"
FINAL = PROJ / "final"
CACHE.mkdir(parents=True, exist_ok=True)
FINAL.mkdir(parents=True, exist_ok=True)

W, H = 1920, 1080
FONTS_DIR = ""

def ease(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)

def detect_encoder() -> list[str]:
    for name in ("h264_nvenc", "h264_qsv", "h264_amf"):
        opt = ["-c:v", name, "-b:v", "6M", "-maxrate", "9M", "-bufsize", "12M"]
        try:
            r = subprocess.run(
                ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=640x360:d=0.1",
                 "-frames:v", "1", *opt, "-f", "null", "-"],
                stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL, timeout=8
            )
            if r.returncode == 0:
                return opt
        except Exception:
            pass
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-threads", "4"]

def load_skia_img(path: Path) -> sk.Image:
    data = sk.Data.MakeWithCopy(path.read_bytes())
    im = sk.Image.MakeFromEncoded(data)
    if im is None:
        raise RuntimeError(f"Failed to decode image: {path}")
    return im

def load_char_meta(proj: Path) -> dict:
    locks = json.loads((proj / "identity.lock").read_text(encoding="utf-8"))
    cast = {}
    for cid in locks:
        cast[cid] = json.loads((proj / "characters" / f"{cid}.json").read_text(encoding="utf-8"))
    return cast

def draw_particles(canvas: sk.Canvas, effects: list[dict], t: float, seed: int):
    rng = random.Random(seed)
    for ef in effects:
        name = ef["name"]
        ex = ef.get("x", W * 0.5)
        ey = ef.get("y", H * 0.5)
        cnt = min(ef.get("count", 28), 36)
        if name in ("gold", "sparks", "fire"):
            col = sk.ColorSetARGB(200, 255, 209, 102) if name == "gold" else (
                sk.ColorSetARGB(210, 255, 110, 32) if name == "fire" else sk.ColorSetARGB(220, 255, 232, 130)
            )
            p = sk.Paint(Color=col, AntiAlias=True)
            glow = sk.Paint(Color=sk.ColorSetARGB(70, 255, 180, 60), AntiAlias=True)
            for i in range(cnt):
                speed = rng.uniform(0.08, 0.22)
                phase = (t * speed + i / cnt + rng.random() * 0.2) % 1.0
                px = ex + rng.uniform(-680, 680) + 28 * math.sin(t * 1.1 + i)
                py = ey + 280 - phase * 680
                r = rng.uniform(2.2, 5.2) * math.sin(math.pi * phase)
                if r > 0.6:
                    canvas.drawCircle(px, py, r * 2.8, glow)
                    canvas.drawCircle(px, py, r, p)
        elif name == "petals":
            p = sk.Paint(Color=sk.ColorSetARGB(195, 255, 155, 140), AntiAlias=True)
            for i in range(cnt):
                phase = (t * rng.uniform(0.09, 0.16) + i / cnt) % 1.0
                px = ex + rng.uniform(-820, 820) + 46 * math.sin(t * 0.9 + i * 1.7)
                py = -40 + phase * (H + 80)
                canvas.save()
                canvas.translate(px, py)
                canvas.rotate((t * 40 + i * 33) % 360)
                canvas.drawOval(sk.Rect.MakeXYWH(-7, -3.5, 14, 7), p)
                canvas.restore()
        elif name == "mist":
            p = sk.Paint(Color=sk.ColorSetARGB(22, 235, 240, 255), AntiAlias=True)
            for i in range(min(cnt, 10)):
                px = ((i * 260 + t * 22) % (W + 600)) - 300
                py = ey + 35 * math.sin(t * 0.35 + i)
                canvas.drawOval(sk.Rect.MakeXYWH(px - 260, py - 58, 520, 116), p)
        elif name == "dust":
            p = sk.Paint(Color=sk.ColorSetARGB(105, 255, 235, 175), AntiAlias=True)
            for i in range(cnt):
                phase = (t * rng.uniform(0.04, 0.09) + i / cnt) % 1.0
                px = rng.uniform(120, W - 120) + 22 * math.sin(t * 0.6 + i)
                py = H - phase * H
                canvas.drawCircle(px, py, rng.uniform(1.8, 3.8), p)
        elif name == "lightning":
            # Occasional brief dramatic flash
            pulse = max(0.0, math.sin(t * 3.7) * math.sin(t * 11.3))
            if pulse > 0.72:
                canvas.drawRect(sk.Rect.MakeWH(W, H), sk.Paint(Color=sk.ColorSetARGB(int(65 * (pulse - 0.72) / 0.28), 255, 240, 200)))
        elif name == "shockwave":
            phase = (t * 0.45) % 1.0
            rad = 80 + phase * 680
            alpha = int(160 * (1.0 - phase))
            p = sk.Paint(Color=sk.ColorSetARGB(alpha, 255, 210, 100), AntiAlias=True,
                         Style=sk.Paint.kStroke_Style, StrokeWidth=5.0)
            canvas.drawCircle(ex, ey, rad, p)

def render_shot_worker(args):
    """Render a single storyboard shot to its cached MP4 segment."""
    shot, cast_meta, fps, enc_opt, w, h, force = args
    shot_id = shot["shot_id"]
    out_mp4 = CACHE / f"{shot_id}_{w}x{h}_{fps}.mp4"
    dur = shot["duration"]
    n_frames = max(1, int(round(shot["end"] * fps)) - int(round(shot["start"] * fps)))

    if not force and out_mp4.exists() and out_mp4.stat().st_size > 10_000:
        return (shot_id, str(out_mp4), n_frames, True)

    bg_img = load_skia_img(ART / shot["bg_file"])
    bg_w, bg_h = bg_img.width(), bg_img.height()
    pup_imgs = {}
    for cid in shot["characters"]:
        rel = cast_meta[cid]["layers"][0]["file"]
        pup_imgs[cid] = load_skia_img(ART / rel)
    yogagni_img = load_skia_img(ART / "props" / "yogagni.png") if shot.get("overlay") else None

    c_from = shot["camera"]["from"]
    c_to = shot["camera"]["to"]
    ch_num = shot["chapter"]
    samp = sk.SamplingOptions(sk.FilterMode.kLinear)

    # Scale design coordinates (1920x1080) to target (w, h)
    sx, sy = w / 1920.0, h / 1080.0
    surf = sk.Surface(w, h)
    canvas = surf.getCanvas()

    # Pre-build subtle radial oil-lamp vignette paint
    vig_paint = sk.Paint()
    vig_paint.setShader(sk.GradientShader.MakeRadial(
        (w * 0.5, h * 0.46), math.hypot(w, h) * 0.55,
        [sk.ColorSetARGB(0, 0, 0, 0), sk.ColorSetARGB(0, 0, 0, 0), sk.ColorSetARGB(135, 16, 10, 20)],
        [0.0, 0.52, 1.0]
    ))

    tmp_mp4 = out_mp4.with_suffix(".tmp.mp4")
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        *enc_opt, str(tmp_mp4)
    ]

    t0_wall = time.time()
    fade_in_s = 0.55
    fade_out_s = 0.65 if shot["transition"] == "fade" else 0.40

    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(n_frames):
            t_local = i / fps
            u = i / max(1, n_frames - 1)
            v = ease(u)
            t_abs = shot["start"] + t_local

            # Camera interpolation (slow parallax push-in 1.0x -> 1.07x)
            cx = c_from[0] + (c_to[0] - c_from[0]) * v
            cy = c_from[1] + (c_to[1] - c_from[1]) * v
            cz = c_from[2] + (c_to[2] - c_from[2]) * v

            canvas.clear(sk.ColorSetARGB(255, 18, 12, 22))
            canvas.save()
            canvas.scale(sx, sy)

            # 1) Backdrop with gentler parallax zoom (0.35 weight)
            bg_z = 1.0 + (cz - 1.0) * 0.45
            bg_dx = (960 - cx) * 0.25
            bg_dy = (540 - cy) * 0.20
            canvas.save()
            canvas.translate(960 + bg_dx, 540 + bg_dy)
            canvas.scale(bg_z * (1920 / bg_w) * 1.06, bg_z * (1080 / bg_h) * 1.06)
            canvas.drawImage(bg_img, -bg_w * 0.5, -bg_h * 0.5, samp)
            canvas.restore()

            # 2) Subtle live oil-lamp screen flicker
            flick = max(0.0, min(0.14, 0.045 + 0.025 * math.sin(t_abs * 7.3) + 0.018 * math.cos(t_abs * 13.1)))
            fl_paint = sk.Paint(Color=sk.ColorSetARGB(int(flick * 255), 255, 220, 140),
                                BlendMode=sk.BlendMode.kPlus)
            canvas.drawCircle(960, 490, 620, fl_paint)

            # 3) Foreground puppet stage with full camera parallax
            canvas.save()
            canvas.translate(960, 540)
            canvas.scale(cz, cz)
            canvas.translate(-cx, -cy)

            for idx, cid in enumerate(shot["characters"]):
                cfg = shot["blocking"][cid]
                layer0 = cast_meta[cid]["layers"][0]
                px_piv, py_piv = layer0["pivot"]
                sc = cast_meta[cid].get("scale", 1.0) * cfg.get("scale", 1.0)
                facing = cfg.get("facing", 1)
                x = cfg["x"]
                y = cfg["y"]
                # Subtle breathing sway & brass pin-joint rod wobble
                sway_deg = 1.35 * math.sin(t_abs * 1.65 + idx * 1.9)
                bob_y = 4.5 * math.sin(t_abs * 1.35 + idx * 1.4)
                # Gentle slide-in over first 0.7s on shot entry
                slide_u = ease(t_local / 0.75)
                slide_x = (1.0 - slide_u) * (-26 if facing == 1 else 26)
                canvas.save()
                canvas.translate(x + slide_x, y + bob_y)
                canvas.rotate(sway_deg)
                canvas.scale(facing * sc, sc)
                canvas.drawImage(pup_imgs[cid], -px_piv, -py_piv, samp)
                canvas.restore()

            # Optional Yogagni rising inner flame overlay (Chapter 6 Climax)
            if yogagni_img is not None:
                flame_u = 0.55 + 0.45 * ease(u * 1.2)
                pulse = 1.0 + 0.05 * math.sin(t_abs * 11.0)
                canvas.save()
                canvas.translate(960, 770)
                canvas.scale(1.05 * pulse * flame_u, 1.08 * pulse * flame_u)
                fp = sk.Paint(Alphaf=min(0.88, 0.35 + 0.55 * flame_u))
                canvas.drawImage(yogagni_img, -170, -476, samp, fp)
                canvas.restore()

            # 4) Animated particles (dust motes, embers, petals, mist, lightning)
            draw_particles(canvas, shot["effects"], t_abs, seed=ch_num * 100 + int(shot_id[-2:]))

            canvas.restore()
            canvas.restore()

            # 5) Final radial theatre vignette
            canvas.drawRect(sk.Rect.MakeWH(w, h), vig_paint)

            # 6) Smooth fade-in / fade-out transitions
            fade_a = 0.0
            if t_local < fade_in_s:
                fade_a = max(fade_a, 1.0 - ease(t_local / fade_in_s))
            if t_local > dur - fade_out_s:
                fade_a = max(fade_a, ease((t_local - (dur - fade_out_s)) / fade_out_s))
            if fade_a > 0.005:
                canvas.drawRect(sk.Rect.MakeWH(w, h), sk.Paint(Color=sk.ColorSetARGB(int(fade_a * 255), 14, 9, 18)))

            arr = surf.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
            proc.stdin.write(arr.tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"FFmpeg failed on {shot_id}")

    tmp_mp4.replace(out_mp4)
    dt = time.time() - t0_wall
    print(f"  [RENDER] {shot_id}: {n_frames} frames in {dt:.1f}s ({n_frames/max(0.1,dt):.1f} fps)", flush=True)
    return (shot_id, str(out_mp4), n_frames, False)

def build_storyboard_sheet(story: dict, cast_meta: dict):
    """Create a 4-column visual contact sheet of all shots for QA inspection."""
    shots = story["shots"]
    tw, th = 480, 270
    cols = 4
    rows = (len(shots) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (18, 12, 22))
    samp = sk.SamplingOptions(sk.FilterMode.kLinear)
    for i, s in enumerate(shots):
        surf = sk.Surface(tw, th)
        c = surf.getCanvas()
        c.scale(tw / 1920.0, th / 1080.0)
        bg = load_skia_img(ART / s["bg_file"])
        c.drawImageRect(bg, sk.Rect.MakeWH(1920, 1080), samp)
        for cid in s["characters"]:
            cfg = s["blocking"][cid]
            piv = cast_meta[cid]["layers"][0]["pivot"]
            sc = cast_meta[cid].get("scale", 1.0) * cfg.get("scale", 1.0)
            pim = load_skia_img(ART / cast_meta[cid]["layers"][0]["file"])
            c.save()
            c.translate(cfg["x"], cfg["y"])
            c.scale(cfg.get("facing", 1) * sc, sc)
            c.drawImage(pim, -piv[0], -piv[1], samp)
            c.restore()
        if s.get("overlay"):
            yo = load_skia_img(ART / "props" / "yogagni.png")
            c.save()
            c.translate(960, 770)
            c.drawImage(yo, -170, -476, samp, sk.Paint(Alphaf=0.72))
            c.restore()
        arr = surf.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
        tile = Image.fromarray(arr, mode="RGBA").convert("RGB")
        sheet.paste(tile, ((i % cols) * tw, (i // cols) * th))
    out = FINAL / "storyboard.jpg"
    sheet.save(out, quality=92)
    print(f"[QA] Saved storyboard contact sheet: {out}")

def build_ducked_audio_mix(proj: Path, out_m4a: Path):
    """Exact Section 4B FFmpeg sidechain ducking under Telugu narration."""
    voice = ROOT / "sati_master_voice.wav"
    bgm = proj / "audio" / "score.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(voice), "-i", str(bgm),
        "-filter_complex",
        "[1:a]volume=0.22[bgm];"
        "[bgm][0:a]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=400[ducked];"
        "[0:a][ducked]amix=inputs=2:duration=first:dropout_transition=3",
        "-c:a", "aac", "-ar", "48000", "-b:a", "192k", str(out_m4a)
    ], check=True)
    print(f"[AUDIO] Mixed ducked Telugu narration + classical BGM -> {out_m4a}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--workers", type=int, default=max(1, min(6, (os.cpu_count() or 2) - 1)))
    ap.add_argument("--storyboard-only", action="store_true")
    ap.add_argument("--shot", type=str, default="", help="Render only specified shot ID(s), comma-separated")
    ap.add_argument("--assemble-only", action="store_true", help="Assemble already-rendered cache segments + audio + subs")
    ap.add_argument("--mix-file", type=str, default="", help="Path to pre-mixed m4a audio (defaults to sati_final_mix.m4a)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    story = json.loads((PROJ / "story.json").read_text(encoding="utf-8"))
    cast_meta = load_char_meta(PROJ)
    if not args.shot:
        build_storyboard_sheet(story, cast_meta)
    if args.storyboard_only:
        return

    enc_opt = detect_encoder()
    print(f"[ENCODER] Using {enc_opt} | {args.width}x{args.height} @ {args.fps}fps | workers={args.workers}", flush=True)

    if args.shot:
        wanted = {s.strip() for s in args.shot.split(",") if s.strip()}
        shots = [s for s in story["shots"] if s["shot_id"] in wanted]
        if not shots:
            raise ValueError(f"No matching shot IDs for: {args.shot}")
        tasks = [(s, cast_meta, args.fps, enc_opt, args.width, args.height, args.force) for s in shots]
        for task in tasks:
            render_shot_worker(task)
        return

    shots = story["shots"][: args.limit] if args.limit else story["shots"]
    t_start = time.time()

    if args.assemble_only:
        order_map = {}
        for s in shots:
            sid = s["shot_id"]
            p = CACHE / f"{sid}_{args.width}x{args.height}_{args.fps}.mp4"
            if not p.exists():
                raise FileNotFoundError(f"Missing rendered segment: {p}")
            nf = max(1, int(round(s["end"] * args.fps)) - int(round(s["start"] * args.fps)))
            order_map[sid] = (sid, str(p), nf, True)
    else:
        tasks = [(s, cast_meta, args.fps, enc_opt, args.width, args.height, args.force) for s in shots]
        if args.workers <= 1:
            results = [render_shot_worker(task) for task in tasks]
        else:
            with cf.ProcessPoolExecutor(max_workers=args.workers) as ex:
                results = list(ex.map(render_shot_worker, tasks))
        order_map = {r[0]: r for r in results}

    # Preserve exact shot order
    seg_list = FINAL / "segments.txt"
    lines = []
    total_frames = 0
    for s in shots:
        sid, path, nf, cached = order_map[s["shot_id"]]
        lines.append(f"file '{Path(path).resolve().as_posix()}'")
        total_frames += nf
    seg_list.write_text("\n".join(lines), encoding="utf-8")

    # Mix ducked Telugu voiceover + classical BGM (or reuse pre-mixed m4a)
    mix_m4a = Path(args.mix_file) if args.mix_file else (ROOT / "sati_final_mix.m4a")
    if not mix_m4a.exists():
        build_ducked_audio_mix(PROJ, mix_m4a)

    # Concat clean film.mp4 (without burned subs, matching chatgpt_skills spec)
    raw_film = FINAL / "film.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(seg_list), "-i", str(mix_m4a),
        "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart",
        str(raw_film)
    ], check=True)
    print(f"[DONE] Clean master: {raw_film} ({total_frames} frames, {time.time() - t_start:.1f}s)")

    ass_dir = FINAL.as_posix()
    # Filter path escaping for both Windows (C\:/...) and Linux (/...)
    ass_path = (FINAL / "captions.ass").as_posix().replace(":", r"\:")
    sub_film = FINAL / "sati_saga_part1_telugu_subtitled.mp4"
    print("[SUBS] Burning Telugu ASS subtitles with libass + HarfBuzz shaping...", flush=True)
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(raw_film),
        "-vf", f"ass='{ass_path}':fontsdir='{FONTS_DIR}'" if FONTS_DIR else f"ass='{ass_path}'",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        *enc_opt, "-c:a", "copy", "-movflags", "+faststart",
        str(sub_film)
    ], check=True)
    print(f"[DONE] Subtitled final film: {sub_film} ({sub_film.stat().st_size / (1024*1024):.1f} MB)")

    # Save QC summary JSON
    probe_json = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(sub_film)
    ]).decode())
    vs = next(x for x in probe_json["streams"] if x["codec_type"] == "video")
    aus = next(x for x in probe_json["streams"] if x["codec_type"] == "audio")
    qc = {
        "file": sub_film.name,
        "width": vs["width"],
        "height": vs["height"],
        "fps": vs["avg_frame_rate"],
        "frames": total_frames,
        "duration_s": float(probe_json["format"]["duration"]),
        "size_mb": round(sub_film.stat().st_size / (1024 * 1024), 2),
        "video_codec": vs["codec_name"],
        "pix_fmt": vs["pix_fmt"],
        "color_space": vs.get("color_space"),
        "audio_codec": aus["codec_name"],
        "audio_sample_rate": aus["sample_rate"],
    }
    (FINAL / "film.qc.json").write_text(json.dumps(qc, indent=2), encoding="utf-8")
    print(f"[QC] {json.dumps(qc)}")

if __name__ == "__main__":
    main()
