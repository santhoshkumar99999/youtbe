"""Render Shani Saga (Shanaishchara) — Epic Mythology Animation Studio V2 Pipeline.
- Pure visual animation synced beat-for-beat to shani_saga/audio/voice.mp3
- NO subtitles generated or burned into the video
- Optional gentle procedural SFX cues mixed low beneath crisp voiceover
- Supports parallel GitHub Actions matrix rendering (--shot S01,S02,...)
- Outputs clean H.264 BT.709 1920x1080 @ 24fps MP4, storyboard.jpg, and film.qc.json
"""
import argparse
import hashlib
import json
import math
import subprocess
import sys
import time
import wave
from pathlib import Path
import numpy as np
from PIL import Image
import skia as sk

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from shani_scenes import render_shot_frame  # noqa: E402

ROOT = SCRIPTS_DIR.parent
BG_DIR = ROOT / "art" / "bg"
CACHE_DIR = ROOT / "cache"
FINAL_DIR = ROOT / "final"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
FINAL_DIR.mkdir(parents=True, exist_ok=True)


def load_story():
    story = json.loads((ROOT / "story.json").read_text(encoding="utf-8"))
    locks = json.loads((ROOT / "identity.lock").read_text(encoding="utf-8"))
    cast = {}
    for cid in locks:
        cast[cid] = json.loads((ROOT / "characters" / f"{cid}.json").read_text(encoding="utf-8"))
    return story, cast


def load_img(name: str) -> sk.Image:
    p = BG_DIR / name
    data = sk.Data.MakeWithCopy(p.read_bytes())
    im = sk.Image.MakeFromEncoded(data)
    if im is None:
        raise RuntimeError(f"Failed to decode backdrop: {p}")
    return im


def detect_encoder(crf: int = 18) -> list[str]:
    for name in ("h264_nvenc", "h264_qsv"):
        opt = ["-c:v", name, "-b:v", "8M", "-maxrate", "12M", "-bufsize", "16M"]
        try:
            r = subprocess.run(
                ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=640x360:d=0.1",
                 "-frames:v", "1", *opt, "-f", "null", "-"],
                stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL, timeout=8,
            )
            if r.returncode == 0:
                return opt
        except Exception:
            pass
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-threads", "4"]


def render_storyboard(story: dict, cast: dict, out_path: Path, thumb_w: int = 480, thumb_h: int = 270, cols: int = 4):
    """Render a high-res contact sheet of ALL 32 shots (mid-action frame) for visual QC."""
    shots = story["shots"]
    rows = math.ceil(len(shots) / cols)
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), (18, 12, 24))
    bg_cache = {}
    surf = sk.Surface(1920, 1080)
    canvas = surf.getCanvas()
    for idx, s in enumerate(shots):
        bg_name = s["bg_file"]
        if bg_name not in bg_cache:
            bg_cache[bg_name] = load_img(bg_name)
        extra = None
        if s["shot_id"] == "S24":
            if "bg_shani_shrine.jpg" not in bg_cache:
                bg_cache["bg_shani_shrine.jpg"] = load_img("bg_shani_shrine.jpg")
            extra = bg_cache["bg_shani_shrine.jpg"]
        canvas.clear(sk.ColorSetARGB(255, 16, 10, 22))
        t_sample = s["duration"] * (0.62 if s["shot_id"] not in ("S07", "S15", "S18", "S29", "S30") else 0.72)
        render_shot_frame(canvas, s, t_sample, bg_cache[bg_name], cast, extra_bg=extra)
        arr = surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
        im = Image.fromarray(arr[:, :, :3]).resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        sheet.paste(im, (c * thumb_w, r * thumb_h))
    sheet.save(out_path, quality=90)
    print(f"Saved storyboard contact sheet: {out_path} ({sheet.size[0]}x{sheet.size[1]})")


def render_preview_strip(shot_id: str, story: dict, cast: dict, out_path: Path):
    """Render 4 progression frames (10%, 40%, 70%, 92%) of a single shot to verify motion."""
    shot = next(s for s in story["shots"] if s["shot_id"] == shot_id)
    bg = load_img(shot["bg_file"])
    extra = load_img("bg_shani_shrine.jpg") if shot_id == "S24" else None
    surf = sk.Surface(1920, 1080)
    canvas = surf.getCanvas()
    tw, th = 640, 360
    strip = Image.new("RGB", (tw * 4, th), (18, 12, 24))
    for i, frac in enumerate((0.10, 0.40, 0.70, 0.92)):
        canvas.clear(sk.ColorSetARGB(255, 16, 10, 22))
        render_shot_frame(canvas, shot, shot["duration"] * frac, bg, cast, extra_bg=extra)
        arr = surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
        strip.paste(Image.fromarray(arr[:, :, :3]).resize((tw, th), Image.Resampling.LANCZOS), (i * tw, 0))
    strip.save(out_path, quality=90)
    print(f"Saved motion strip: {out_path}")


def build_sfx_bed(story: dict, out_wav: Path, sr: int = 48000):
    """Synthesize subtle, atmospheric epic cues (temple bell, thunder, wind, shimmer)
    matching V2 audio_manager design — mixed very gently under the voiceover."""
    total_dur = story["total_duration"]
    n_samples = int(math.ceil(total_dur * sr))
    bed = np.zeros(n_samples, dtype=np.float32)
    rng = np.random.default_rng(777)

    for s in story["shots"]:
        cue = s.get("audio_cue", "none")
        if cue == "none":
            continue
        t0 = int(s["start"] * sr)
        if cue == "bell":
            dur = min(3.8, total_dur - s["start"])
            t = np.arange(int(dur * sr), dtype=np.float32) / sr
            sig = (0.45 * np.sin(2 * np.pi * 220 * t) * np.exp(-t * 1.1) +
                   0.30 * np.sin(2 * np.pi * 440 * t) * np.exp(-t * 1.7) +
                   0.20 * np.sin(2 * np.pi * 662 * t) * np.exp(-t * 2.6)) * 0.16
        elif cue == "thunder":
            dur = min(3.2, total_dur - s["start"])
            t = np.arange(int(dur * sr), dtype=np.float32) / sr
            noise = rng.normal(0, 1, len(t)).astype(np.float32)
            k = 120
            low = np.convolve(noise, np.ones(k, dtype=np.float32) / k, mode="same")
            sig = low * np.exp(-t * 0.9) * np.minimum(1.0, t * 8.0) * 0.45
        elif cue == "energy":
            dur = min(2.8, total_dur - s["start"])
            t = np.arange(int(dur * sr), dtype=np.float32) / sr
            freq = 180 + 260 * (t / dur)
            sig = np.sin(2 * np.pi * np.cumsum(freq) / sr) * np.sin(np.pi * t / dur) * 0.08
        elif cue == "wind":
            dur = min(4.5, total_dur - s["start"])
            t = np.arange(int(dur * sr), dtype=np.float32) / sr
            noise = rng.normal(0, 1, len(t)).astype(np.float32)
            k = 90
            low = np.convolve(noise, np.ones(k, dtype=np.float32) / k, mode="same")
            sig = low * np.sin(np.pi * t / dur) * 0.14
        else:
            continue
        end = min(n_samples, t0 + len(sig))
        bed[t0:end] += sig[: end - t0]

    bed = np.clip(bed, -0.9, 0.9)
    pcm = (bed * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def render_shot_mp4(shot: dict, cast: dict, bg_cache: dict, w: int, h: int, fps: int, enc_opt: list[str], force: bool = False):
    sid = shot["shot_id"]
    out_mp4 = CACHE_DIR / f"{sid}_{w}x{h}_{fps}.mp4"
    n_frames = max(1, round(shot["end"] * fps) - round(shot["start"] * fps))
    if not force and out_mp4.exists() and out_mp4.stat().st_size > 15_000:
        print(f"Cached {sid} ({n_frames} frames)", flush=True)
        return out_mp4, n_frames

    bg_name = shot["bg_file"]
    if bg_name not in bg_cache:
        bg_cache[bg_name] = load_img(bg_name)
    bg_img = bg_cache[bg_name]
    extra_bg = None
    if sid == "S24":
        if "bg_shani_shrine.jpg" not in bg_cache:
            bg_cache["bg_shani_shrine.jpg"] = load_img("bg_shani_shrine.jpg")
        extra_bg = bg_cache["bg_shani_shrine.jpg"]

    sx, sy = w / 1920.0, h / 1080.0
    surf = sk.Surface(w, h)
    canvas = surf.getCanvas()
    tmp_mp4 = out_mp4.with_suffix(".tmp.mp4")

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-vf", "scale=out_color_matrix=bt709,format=yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        *enc_opt, str(tmp_mp4),
    ]
    t0 = time.time()
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(n_frames):
            t_local = i / fps
            canvas.clear(sk.ColorSetARGB(255, 16, 10, 22))
            canvas.save()
            canvas.scale(sx, sy)
            render_shot_frame(canvas, shot, t_local, bg_img, cast, extra_bg=extra_bg)
            canvas.restore()
            raw = surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
            proc.stdin.write(raw.tobytes())
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"FFmpeg failed encoding {sid}")
    tmp_mp4.replace(out_mp4)
    dt = time.time() - t0
    print(f"Rendered {sid}: {n_frames} frames in {dt:.1f}s ({n_frames / max(0.01, dt):.1f} fps)", flush=True)
    return out_mp4, n_frames


def assemble_final(story: dict, cast: dict, w: int, h: int, fps: int):
    shots = story["shots"]
    seg_txt = FINAL_DIR / "segments.txt"
    total_frames = 0
    lines = []
    for s in shots:
        p = CACHE_DIR / f"{s['shot_id']}_{w}x{h}_{fps}.mp4"
        if not p.exists():
            raise FileNotFoundError(f"Missing segment: {p}")
        lines.append(f"file '../cache/{p.name}'\n")
        total_frames += max(1, round(s["end"] * fps) - round(s["start"] * fps))
    seg_txt.write_text("".join(lines), encoding="utf-8")

    # Build subtle atmospheric SFX bed and mix cleanly beneath original voice.mp3 (NO subtitles!)
    sfx_wav = FINAL_DIR / "sfx_bed.wav"
    build_sfx_bed(story, sfx_wav)
    voice_mp3 = ROOT / story["audio_voice"]
    mix_m4a = FINAL_DIR / "shani_audio_mix.m4a"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(voice_mp3), "-i", str(sfx_wav),
        "-filter_complex", "[0:a]aresample=48000,volume=1.0[v];[1:a]aresample=48000,volume=0.85[s];[v][s]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.95[out]",
        "-map", "[out]", "-c:a", "aac", "-ar", "48000", "-b:a", "192k", str(mix_m4a),
    ], check=True)

    out_mp4 = FINAL_DIR / "shani_saga_telugu_clean.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(seg_txt),
        "-i", str(mix_m4a),
        "-c:v", "copy", "-c:a", "copy",
        "-movflags", "+faststart",
        "-shortest",
        str(out_mp4),
    ], check=True)

    # Generate high-res storyboard contact sheet
    render_storyboard(story, cast, FINAL_DIR / "storyboard.jpg")

    # Run ffprobe QC verification
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(out_mp4),
    ]).decode("utf-8"))
    vstream = next(st for st in probe["streams"] if st["codec_type"] == "video")
    astream = next(st for st in probe["streams"] if st["codec_type"] == "audio")
    qc = {
        "file": out_mp4.name,
        "size_mb": round(out_mp4.stat().st_size / (1024 * 1024), 2),
        "width": int(vstream["width"]),
        "height": int(vstream["height"]),
        "fps": vstream.get("r_frame_rate"),
        "expected_frames": total_frames,
        "actual_frames": int(vstream.get("nb_frames", 0)),
        "video_codec": vstream["codec_name"],
        "color_space": vstream.get("color_space"),
        "audio_codec": astream["codec_name"],
        "audio_sample_rate": int(astream["sample_rate"]),
        "duration_s": round(float(probe["format"]["duration"]), 2),
        "subtitles": False,
        "sha256": hashlib.sha256(out_mp4.read_bytes()).hexdigest()[:16],
    }
    (FINAL_DIR / "film.qc.json").write_text(json.dumps(qc, indent=2), encoding="utf-8")
    print("QC Report:", json.dumps(qc, indent=2), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", default="", help="Comma-separated shot IDs to render")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--assemble-only", action="store_true")
    ap.add_argument("--storyboard-only", action="store_true")
    ap.add_argument("--preview-shot", default="")
    args = ap.parse_args()

    story, cast = load_story()
    if args.storyboard_only:
        render_storyboard(story, cast, FINAL_DIR / "storyboard.jpg")
        return
    if args.preview_shot:
        render_preview_strip(args.preview_shot, story, cast, FINAL_DIR / f"strip_{args.preview_shot}.jpg")
        return
    if args.assemble_only:
        assemble_final(story, cast, args.width, args.height, args.fps)
        return

    enc_opt = detect_encoder(args.crf)
    print(f"Using encoder: {enc_opt}", flush=True)
    targets = set(x.strip() for x in args.shot.split(",") if x.strip()) if args.shot else {s["shot_id"] for s in story["shots"]}
    bg_cache = {}
    for s in story["shots"]:
        if s["shot_id"] in targets:
            render_shot_mp4(s, cast, bg_cache, args.width, args.height, args.fps, enc_opt, force=args.force)


if __name__ == "__main__":
    main()
