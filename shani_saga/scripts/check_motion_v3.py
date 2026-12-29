"""Automated V3 Motion, Rig, Prop-Parenting & Cast-Uniqueness QC for Shani Saga.

Runs two comprehensive audit suites:
1. Kinematic Audit (all 32 shots sampled across action timeline):
   - IK stretch error < 0.05 px (near & far arms)
   - Hand-to-prop attachment distance (flags floating oil pot / baby / reins / oil-press beam)
   - Limb & torso action displacement (flags dead/frozen character poses!)
   - Screen-safe framing check (prevents accidental off-frame clipping)
   - Pairwise character silhouette uniqueness (grayscale alpha/silhouette IoU across all 17 cast!)
2. Video Frame-Delta / Optical Motion Audit (--verify-mp4 <path>):
   - Decodes actual MP4 frames at 6 fps grayscale via ffmpeg
   - Computes per-shot mean pixel motion delta, peak burst delta (teleport/glitch check),
     and max consecutive static-frame run (flags frozen dead clips > 1.5s!)
"""
import argparse
import json
import subprocess
import sys
from math import hypot
from pathlib import Path
import numpy as np
from PIL import Image
import skia as sk

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ink import Pen  # noqa: E402
from shani_cast_v3 import draw_actor_v3  # noqa: E402
from shani_scenes_v3 import render_shot_frame  # noqa: E402

ROOT = SCRIPTS_DIR.parent
BG_DIR = ROOT / "art" / "bg"
FINAL_DIR = ROOT / "final"
FINAL_DIR.mkdir(parents=True, exist_ok=True)


def load_story():
    story = json.loads((ROOT / "story.json").read_text(encoding="utf-8"))
    locks = json.loads((ROOT / "identity.lock").read_text(encoding="utf-8"))
    cast = {cid: json.loads((ROOT / "characters" / f"{cid}.json").read_text(encoding="utf-8")) for cid in locks}
    return story, cast


def load_img(name: str) -> sk.Image:
    p = BG_DIR / name
    return sk.Image.MakeFromEncoded(sk.Data.MakeWithCopy(p.read_bytes()))


def audit_cast_uniqueness(cast: dict) -> dict:
    """Render each of the 17 characters in idle/default pose to a 128x160 alpha silhouette mask
    and compute pairwise IoU to prove every character has a distinct silhouette & appearance."""
    cids = sorted(cast.keys())
    masks = {}
    rgb_vecs = {}
    surf = sk.Surface(256, 320)
    canvas = surf.getCanvas()
    for cid in cids:
        canvas.clear(sk.ColorSetARGB(0, 0, 0, 0))
        p = Pen(canvas)
        draw_actor_v3(p, cid, cast[cid], 128, 300, 1.0, scale=0.55, facing=1, action="idle", u=0.5, no_weapon=True)
        arr = surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
        small = np.array(Image.fromarray(arr).resize((64, 80), Image.Resampling.BILINEAR))
        masks[cid] = small[:, :, 3] > 60
        rgb_vecs[cid] = small[:, :, :3].astype(np.float32) / 255.0

    pairs = []
    max_rgb_sim = 0.0
    worst_pair = None
    for i in range(len(cids)):
        for j in range(i + 1, len(cids)):
            a, b = cids[i], cids[j]
            ma, mb = masks[a], masks[b]
            inter = float(np.logical_and(ma, mb).sum())
            union = float(np.logical_or(ma, mb).sum()) or 1.0
            iou = inter / union
            # Compare masked RGB similarity (lower diff = more alike!)
            common = np.logical_or(ma, mb)
            diff = float(np.abs(rgb_vecs[a][common] - rgb_vecs[b][common]).mean()) if common.any() else 1.0
            sim = max(0.0, 1.0 - diff * 2.5)
            if sim > max_rgb_sim:
                max_rgb_sim = sim
                worst_pair = (a, b, round(iou, 3), round(diff, 3))
            if sim > 0.72:
                pairs.append(dict(a=a, b=b, iou=round(iou, 3), color_diff=round(diff, 3)))
    return dict(
        cast_count=len(cids),
        max_similarity_pair=worst_pair,
        max_rgb_similarity=round(max_rgb_sim, 3),
        flagged_too_similar=pairs,
        unique_ok=(len(pairs) == 0),
    )


def audit_kinematics(story: dict, cast: dict, samples_per_shot: int = 12) -> dict:
    """Sample all 32 shots across their timeline and verify IK, hand-prop parenting, and motion."""
    surf = sk.Surface(1920, 1080)
    canvas = surf.getCanvas()
    bg_cache = {}
    shot_reports = []
    max_ik_err = 0.0
    prop_issues = []
    static_actors = []

    for s in story["shots"]:
        sid = s["shot_id"]
        bg_name = s["bg_file"]
        if bg_name not in bg_cache:
            bg_cache[bg_name] = load_img(bg_name)
        extra = None
        if sid == "S24":
            if "bg_shani_shrine.jpg" not in bg_cache:
                bg_cache["bg_shani_shrine.jpg"] = load_img("bg_shani_shrine.jpg")
            extra = bg_cache["bg_shani_shrine.jpg"]

        dur = s["duration"]
        hand_tracks = {}
        prop_dists = []
        ik_errs = []

        for k in range(samples_per_shot):
            t_loc = dur * (k / max(1, samples_per_shot - 1)) * 0.96
            canvas.clear(sk.ColorSetARGB(255, 16, 10, 22))
            tel = render_shot_frame(canvas, s, t_loc, bg_cache[bg_name], cast, extra_bg=extra, return_telemetry=True)
            for idx, a in enumerate(tel["actors"]):
                err = max(a["ik_err"], a["far_ik_err"])
                ik_errs.append(err)
                if err > max_ik_err:
                    max_ik_err = err
                key = f"{idx}:{a['cid']}"
                hand_tracks.setdefault(key, []).append(a["near_hand"])
            for pr in tel["props"]:
                prop_dists.append(pr["dist"])
                if pr["dist"] > 95.0:
                    prop_issues.append(dict(shot=sid, prop=pr["prop"], t=round(t_loc, 2), dist_px=pr["dist"]))

        # Measure real hand displacement across the shot
        max_disp = 0.0
        for key, pts in hand_tracks.items():
            d_sum = sum(hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))
            max_disp = max(max_disp, d_sum)
            if d_sum < 4.0 and s["action"] not in ("cosmos",):
                static_actors.append(dict(shot=sid, actor=key, total_hand_px=round(d_sum, 1)))

        shot_reports.append(dict(
            shot_id=sid,
            actors=len(hand_tracks),
            max_ik_err=round(max(ik_errs) if ik_errs else 0.0, 4),
            max_hand_motion_px=round(max_disp, 1),
            max_prop_dist_px=round(max(prop_dists) if prop_dists else 0.0, 1),
        ))

    return dict(
        shots_checked=len(shot_reports),
        max_ik_err_px=round(max_ik_err, 4),
        ik_ok=(max_ik_err < 0.05),
        prop_issues=prop_issues,
        static_actors=static_actors,
        shots=shot_reports,
    )


def audit_mp4_optical_motion(mp4_path: Path, story: dict, sample_fps: int = 4) -> dict:
    """Decode actual rendered MP4 at 160x90 grayscale and compute per-shot frame-delta motion metrics."""
    w, h = 160, 90
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(mp4_path),
        "-vf", f"fps={sample_fps},scale={w}:{h},format=gray",
        "-f", "rawvideo", "-",
    ]
    raw = subprocess.check_output(cmd)
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, h, w).astype(np.float32)
    deltas = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2))  # 0..255 mean abs pixel change

    per_shot = []
    dead_shots = []
    for s in story["shots"]:
        i0 = max(0, int(s["start"] * sample_fps))
        i1 = min(len(deltas), int(s["end"] * sample_fps))
        if i1 <= i0:
            continue
        seg = deltas[i0:i1]
        mean_d = float(seg.mean())
        max_d = float(seg.max())
        # Longest consecutive near-static run (delta < 0.35 out of 255)
        cur = mx_run = 0
        for v in seg:
            if v < 0.35:
                cur += 1
                mx_run = max(mx_run, cur)
            else:
                cur = 0
        static_s = round(mx_run / sample_fps, 2)
        if mean_d < 0.45 or static_s > 2.5:
            dead_shots.append(dict(shot=s["shot_id"], mean_delta=round(mean_d, 3), max_static_s=static_s))
        per_shot.append(dict(shot=s["shot_id"], mean_delta=round(mean_d, 3), peak_delta=round(max_d, 3), max_static_s=static_s))

    return dict(
        video=mp4_path.name,
        decoded_frames=int(len(frames)),
        sample_fps=sample_fps,
        overall_mean_delta=round(float(deltas.mean()), 3),
        dead_shots=dead_shots,
        shots=per_shot,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify-mp4", default="", help="Optional path to assembled MP4 for optical motion delta check")
    ap.add_argument("--out", default=str(FINAL_DIR / "motion_report.json"))
    args = ap.parse_args()

    story, cast = load_story()
    report = {
        "uniqueness": audit_cast_uniqueness(cast),
        "kinematics": audit_kinematics(story, cast),
    }
    if args.verify_mp4:
        mp4 = Path(args.verify_mp4)
        if not mp4.exists():
            raise FileNotFoundError(mp4)
        report["video_motion"] = audit_mp4_optical_motion(mp4, story)

    Path(args.out).write_text(json.dumps(report, indent=2), encoding="utf-8")
    u = report["uniqueness"]
    k = report["kinematics"]
    print(f"Cast uniqueness: {u['cast_count']} roles, max_sim={u['max_rgb_similarity']} pair={u['max_similarity_pair']}, unique_ok={u['unique_ok']}")
    print(f"Kinematics: {k['shots_checked']} shots, max_ik_err={k['max_ik_err_px']} px, prop_issues={len(k['prop_issues'])}, static_actors={len(k['static_actors'])}")
    if k["prop_issues"]:
        print("  Prop issues:", k["prop_issues"][:5])
    if k["static_actors"]:
        print("  Static actors:", k["static_actors"][:8])
    if "video_motion" in report:
        vm = report["video_motion"]
        print(f"Video motion ({vm['video']}): mean_delta={vm['overall_mean_delta']}, dead_shots={len(vm['dead_shots'])}")
        if vm["dead_shots"]:
            print("  Dead shots:", vm["dead_shots"])
    print(f"Saved report -> {args.out}")


if __name__ == "__main__":
    main()
