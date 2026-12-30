"""V3 Keyframed Performance Engine for Shani Saga (polished open-silhouette pose pass).
All targets are carefully positioned CLEAR OF FACES/BEARDS/CROWNS so gestures read
cleanly in classic Andhra Tholu Bommalata side profile!
Normalized units relative to NEAR SHOULDER socket (+x forward, +y down).
"""
import json
from math import cos, pi, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_ENV_CACHE = None


def load_voice_env() -> tuple[int, list[float]]:
    global _ENV_CACHE
    if _ENV_CACHE is None:
        p = ROOT / "audio" / "voice_env.json"
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            _ENV_CACHE = (int(d["fps"]), d["env"])
        else:
            _ENV_CACHE = (24, [0.5])
    return _ENV_CACHE


def voice_amp(global_t: float) -> float:
    fps, env = load_voice_env()
    idx = max(0, min(len(env) - 1, int(round(global_t * fps))))
    return env[idx]


def smooth(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def sample_track(keys, u: float) -> float:
    if isinstance(keys, (int, float)):
        return float(keys)
    if u <= keys[0][0]:
        return float(keys[0][1])
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if u <= b:
            span = max(1e-6, b - a)
            return float(x + (y - x) * smooth((u - a) / span))
    return float(keys[-1][1])


# Typical l1=0.175, l2=0.165 -> max reach ~0.335 puppet heights!
# Far arm targets are relative to FAR shoulder (already at front chest edge),
# so small +fx (0.02..0.08) keeps far arm gracefully hanging or gently cupped!
TRACKS = {
    "idle": {
        "lean": [[0, 0], [0.35, 1.4], [0.7, -0.8], [1, 0]],
        "weight": [[0, 0], [0.4, 3.0], [0.8, -2.0], [1, 0]],
        "breath": [[0, 0], [0.25, -2.8], [0.65, 2.2], [1, 0]],
        "nx": [[0, 0.14], [0.5, 0.17], [1, 0.14]],
        "ny": [[0, 0.21], [0.5, 0.19], [1, 0.21]],
        "nw": [[0, 16], [0.5, 8], [1, 16]],
        "fx": [[0, 0.035], [0.5, 0.055], [1, 0.035]],
        "fy": [[0, 0.21], [0.5, 0.195], [1, 0.21]],
        "fw": [[0, 18], [0.5, 12], [1, 18]],
        "hand_pose": "open",
        "far_pose": "open",
    },
    "hold": {
        # Upright regal weapon hold CLEARLY in front of body (never slicing face!)
        "lean": [[0, -0.8], [0.25, 1.2], [0.65, 0.0], [1, -0.8]],
        "weight": [[0, 0], [0.4, 2.5], [1, 0]],
        "breath": [[0, 0], [0.45, -2.8], [1, 0]],
        "nx": [[0, 0.255], [0.5, 0.265], [1, 0.255]],
        "ny": [[0, 0.088], [0.5, 0.072], [1, 0.088]],
        "nw": [[0, -8], [0.5, -12], [1, -8]],
        "fx": [[0, 0.032], [0.5, 0.048], [1, 0.032]],
        "fy": [[0, 0.205], [0.5, 0.195], [1, 0.205]],
        "fw": [[0, 16], [1, 16]],
        "hand_pose": "grip",
        "far_pose": "open",
    },
    "namaskar": {
        # Reverent pressed palms cleanly in front of upper chest (never dipping down past belt!)
        "lean": [[0, 2.0], [0.18, 0.5], [0.55, 7.5], [0.85, 5.5], [1, 5.0]],
        "weight": [[0, 0], [0.2, -1.5], [0.6, 4.5], [1, 3.5]],
        "breath": [[0, 0], [0.5, -2.0], [1, 0]],
        "nx": [[0, 0.235], [0.18, 0.228], [0.55, 0.275], [1, 0.270]],
        "ny": [[0, 0.082], [0.18, 0.068], [0.55, 0.036], [1, 0.040]],
        "nw": [[0, -28], [0.55, -54], [1, -50]],
        "fx": [[0, 0.075], [0.55, 0.09], [1, 0.09]],
        "fy": [[0, 0.080], [0.55, 0.038], [1, 0.042]],
        "fw": [[0, -28], [0.55, -54], [1, -50]],
        "hand_pose": "namaskar",
        "far_pose": "none",
    },
    "pray": None,
    "bless": {
        # Graceful extended Abhaya Mudra blessing arm well forward of face!
        "lean": [[0, 0], [0.18, -3.0], [0.52, 2.2], [0.82, 1.0], [1, 1.0]],
        "weight": [[0, 0], [0.2, -4.0], [0.58, 5.5], [1, 4.0]],
        "breath": [[0, 0], [0.22, -3.2], [0.65, 1.8], [1, 0]],
        "nx": [[0, 0.14], [0.16, 0.09], [0.52, 0.305], [0.72, 0.295], [1, 0.290]],
        "ny": [[0, 0.16], [0.16, 0.19], [0.52, -0.025], [0.72, -0.015], [1, -0.010]],
        "nw": [[0, 16], [0.18, 22], [0.54, -72], [0.8, -68], [1, -68]],
        "fx": [[0, 0.03], [0.55, 0.06], [1, 0.055]],
        "fy": [[0, 0.20], [0.55, 0.175], [1, 0.18]],
        "fw": [[0, 16], [1, 12]],
        "hand_pose": "bless",
        "far_pose": "open",
    },
    "point": {
        # Sharp commanding index point extended fully forward!
        "lean": [[0, -2], [0.20, -6.0], [0.46, 6.5], [0.62, 5.0], [1, 4.2]],
        "weight": [[0, 0], [0.20, -7.0], [0.46, 9.0], [1, 6.5]],
        "breath": [[0, 0], [0.20, -2.5], [0.50, 2.5], [1, 1.0]],
        "nx": [[0, 0.12], [0.20, 0.06], [0.44, 0.320], [0.58, 0.312], [1, 0.308]],
        "ny": [[0, 0.13], [0.20, 0.15], [0.44, 0.002], [0.58, 0.010], [1, 0.012]],
        "nw": [[0, 8], [0.20, 18], [0.44, -4], [1, -3]],
        "fx": [[0, 0.03], [0.44, 0.05], [1, 0.04]],
        "fy": [[0, 0.18], [0.44, 0.17], [1, 0.175]],
        "fw": [[0, 8], [1, 8]],
        "hand_pose": "point",
        "far_pose": "fist",
    },
    "curse": {
        # Dramatic raised coil -> explosive curse thrust well clear of face!
        "lean": [[0, -2], [0.24, -7.5], [0.50, 8.5], [0.68, 6.5], [1, 6.0]],
        "weight": [[0, 0], [0.24, -8.0], [0.50, 10.0], [1, 7.5]],
        "breath": [[0, 0], [0.24, -3.5], [0.55, 3.5], [1, 1.5]],
        "nx": [[0, 0.14], [0.22, 0.06], [0.48, 0.320], [0.66, 0.312], [1, 0.308]],
        "ny": [[0, 0.12], [0.22, -0.05], [0.48, -0.025], [0.66, -0.018], [1, -0.012]],
        "nw": [[0, 12], [0.22, -40], [0.48, -8], [1, -6]],
        "fx": [[0, 0.04], [0.22, 0.08], [0.48, 0.09], [1, 0.075]],
        "fy": [[0, 0.16], [0.22, 0.04], [0.48, 0.09], [1, 0.10]],
        "fw": [[0, 0], [0.48, -22], [1, -18]],
        "hand_pose": "point",
        "far_pose": "open",
    },
    "shield": {
        # Graceful brow-shading palm raised forward-high in front of forehead (not covering eyes from side!)
        "lean": [[0, -1], [0.3, -6.5], [0.7, -8.0], [1, -6.5]],
        "weight": [[0, 0], [0.3, -6.0], [0.7, -8.0], [1, -6.0]],
        "breath": [[0, 0], [0.5, 2.2], [1, 0]],
        "nx": [[0, 0.18], [0.28, 0.255], [0.7, 0.248], [1, 0.248]],
        "ny": [[0, 0.06], [0.28, -0.105], [0.7, -0.112], [1, -0.108]],
        "nw": [[0, -25], [0.3, -76], [0.7, -80], [1, -76]],
        "fx": [[0, 0.04], [0.3, 0.085], [1, 0.080]],
        "fy": [[0, 0.10], [0.3, 0.025], [1, 0.030]],
        "fw": [[0, -10], [0.3, -46], [1, -44]],
        "hand_pose": "shield",
        "far_pose": "open",
    },
    "fear": {
        # Defensive recoil arms pushed out clearly in front of torso (never crossing over chin/eyes!)
        "lean": [[0, -4.0], [0.22, -8.0], [0.6, -6.0], [1, -7.0]],
        "weight": [[0, -2.5], [0.25, -7.5], [0.7, -5.5], [1, -6.5]],
        "breath": [[0, 0], [0.3, -2.5], [0.7, 2.5], [1, 0]],
        "nx": [[0, 0.242], [0.25, 0.278], [0.65, 0.264], [1, 0.270]],
        "ny": [[0, 0.048], [0.25, 0.014], [0.65, 0.025], [1, 0.020]],
        "nw": [[0, -42], [0.25, -62], [1, -56]],
        "fx": [[0, 0.088], [0.25, 0.118], [1, 0.106]],
        "fy": [[0, 0.068], [0.25, 0.036], [1, 0.046]],
        "fw": [[0, -34], [0.25, -52], [1, -48]],
        "hand_pose": "shield",
        "far_pose": "open",
    },
    "raise": {
        # Expressive high raised offering / singing arm extended forward-up!
        "lean": [[0, 0], [0.2, -2.5], [0.55, 4.0], [0.85, 2.5], [1, 2.0]],
        "weight": [[0, 0], [0.22, -3.5], [0.6, 4.5], [1, 3.0]],
        "breath": [[0, 0], [0.5, -2.8], [1, 0]],
        "nx": [[0, 0.16], [0.2, 0.14], [0.55, 0.295], [1, 0.288]],
        "ny": [[0, 0.12], [0.2, 0.14], [0.55, -0.055], [1, -0.048]],
        "nw": [[0, 12], [0.55, -48], [1, -44]],
        "fx": [[0, 0.035], [0.55, 0.06], [1, 0.055]],
        "fy": [[0, 0.19], [0.55, 0.16], [1, 0.165]],
        "fw": [[0, 12], [1, 6]],
        "hand_pose": "open",
        "far_pose": "open",
    },
    "pour": {
        "lean": [[0, 0], [0.2, 2.0], [0.5, 6.0], [0.9, 5.5], [1, 3.8]],
        "weight": [[0, 0], [0.5, 5.5], [1, 3.8]],
        "breath": [[0, 0], [0.5, -1.5], [1, 0]],
        "nx": [[0, 0.21], [0.25, 0.275], [0.55, 0.305], [1, 0.300]],
        "ny": [[0, 0.06], [0.25, -0.045], [0.55, -0.035], [1, -0.030]],
        "nw": [[0, -10], [0.25, 16], [0.55, 76], [0.9, 80], [1, 66]],
        "fx": [[0, 0.05], [0.55, 0.08], [1, 0.07]],
        "fy": [[0, 0.14], [0.55, 0.08], [1, 0.09]],
        "fw": [[0, 0], [0.55, -18], [1, -14]],
        "hand_pose": "grip",
        "far_pose": "open",
    },
    "cradle": {
        "lean": [[0, 4.0], [0.5, 6.5], [1, 4.0]],
        "weight": [[0, 0], [0.5, 3.0], [1, 0]],
        "breath": [[0, 0], [0.5, -2.5], [1, 0]],
        "nx": [[0, 0.245], [0.5, 0.255], [1, 0.245]],
        "ny": [[0, 0.095], [0.5, 0.082], [1, 0.095]],
        "nw": [[0, -24], [0.5, -28], [1, -24]],
        "fx": [[0, 0.095], [0.5, 0.105], [1, 0.095]],
        "fy": [[0, 0.098], [0.5, 0.086], [1, 0.098]],
        "fw": [[0, -26], [0.5, -30], [1, -26]],
        "hand_pose": "cradle",
        "far_pose": "cradle",
    },
    "carry_gada": {
        # Hanuman's iconic heroic mace resting squarely behind/over shoulder!
        "lean": [[0, 1.8], [0.5, 3.8], [1, 1.8]],
        "weight": [[0, 0], [0.5, 4.5], [1, 0]],
        "breath": [[0, 0], [0.5, -3.2], [1, 0]],
        "nx": [[0, 0.145], [0.5, 0.155], [1, 0.145]],
        "ny": [[0, 0.032], [0.5, 0.020], [1, 0.032]],
        "nw": [[0, -48], [0.5, -42], [1, -48]],
        "fx": [[0, 0.045], [0.5, 0.060], [1, 0.045]],
        "fy": [[0, 0.200], [0.5, 0.190], [1, 0.200]],
        "fw": [[0, 14], [1, 14]],
        "hand_pose": "grip",
        "far_pose": "fist",
    },
    "kick": {
        "lean": [[0, 3.0], [0.22, 6.5], [0.46, -11.0], [0.75, -8.0], [1, -2.0]],
        "weight": [[0, 0], [0.22, -5.0], [0.46, 10.0], [1, 2.0]],
        "breath": [[0, 0], [0.46, -3.5], [1, 0]],
        "nx": [[0, 0.16], [0.22, 0.21], [0.46, 0.06], [1, 0.12]],
        "ny": [[0, 0.13], [0.22, 0.16], [0.46, 0.08], [1, 0.13]],
        "nw": [[0, 10], [0.46, -24], [1, 0]],
        "fx": [[0, 0.05], [0.22, 0.08], [0.46, 0.16], [1, 0.08]],
        "fy": [[0, 0.15], [0.22, 0.15], [0.46, 0.04], [1, 0.13]],
        "fw": [[0, 0], [0.46, -20], [1, 0]],
        "kick_amt": [[0, 0], [0.22, -0.22], [0.44, 0.96], [0.68, 0.86], [1, 0.08]],
        "hand_pose": "fist",
        "far_pose": "fist",
    },
    "kneel": {
        "lean": [[0, 6.5], [0.5, 9.5], [1, 6.5]],
        "weight": [[0, 0], [0.5, 2.0], [1, 0]],
        "breath": [[0, 0], [0.5, -2.0], [1, 0]],
        "nx": [[0, 0.255], [0.5, 0.265], [1, 0.255]],
        "ny": [[0, 0.048], [0.5, 0.038], [1, 0.048]],
        "nw": [[0, -52], [0.5, -56], [1, -52]],
        "fx": [[0, 0.08], [0.5, 0.09], [1, 0.08]],
        "fy": [[0, 0.045], [0.5, 0.035], [1, 0.045]],
        "fw": [[0, -52], [0.5, -56], [1, -52]],
        "hand_pose": "namaskar",
        "far_pose": "none",
    },
    "meditate": {
        "lean": [[0, 0], [0.5, -0.8], [1, 0]],
        "weight": [[0, 0], [1, 0]],
        "breath": [[0, 0], [0.5, -3.2], [1, 0]],
        "nx": [[0, 0.178], [0.5, 0.184], [1, 0.178]],
        "ny": [[0, 0.185], [0.5, 0.178], [1, 0.185]],
        "nw": [[0, -24], [1, -24]],
        "fx": [[0, 0.042], [1, 0.042]],
        "fy": [[0, 0.190], [1, 0.190]],
        "fw": [[0, -20], [1, -20]],
        "hand_pose": "cradle",
        "far_pose": "cradle",
    },
    "sit": {
        "lean": [[0, 1.0], [0.5, 2.8], [1, 1.0]],
        "weight": [[0, 0], [1, 0]],
        "breath": [[0, 0], [0.5, -2.2], [1, 0]],
        "nx": [[0, 0.225], [0.5, 0.235], [1, 0.225]],
        "ny": [[0, 0.125], [0.5, 0.115], [1, 0.125]],
        "nw": [[0, -8], [1, -8]],
        "fx": [[0, 0.055], [1, 0.055]],
        "fy": [[0, 0.175], [1, 0.175]],
        "fw": [[0, 8], [1, 8]],
        "hand_pose": "grip",
        "far_pose": "open",
    },
    "push": {
        "lean": [[0, 10.0], [0.5, 13.0], [1, 10.0]],
        "weight": [[0, 4], [0.5, 7], [1, 4]],
        "breath": [[0, 0], [0.5, -2.2], [1, 0]],
        "nx": [[0, 0.305], [0.5, 0.312], [1, 0.305]],
        "ny": [[0, 0.075], [0.5, 0.065], [1, 0.075]],
        "nw": [[0, -68], [1, -68]],
        "fx": [[0, 0.145], [0.5, 0.155], [1, 0.145]],
        "fy": [[0, 0.088], [0.5, 0.078], [1, 0.088]],
        "fw": [[0, -66], [1, -66]],
        "hand_pose": "push",
        "far_pose": "push",
    },
    "ride": {
        "lean": [[0, 12.0], [0.5, 16.0], [1, 12.0]],
        "weight": [[0, 2], [0.5, 5], [1, 2]],
        "breath": [[0, 0], [0.5, -2.2], [1, 0]],
        "nx": [[0, 0.285], [1, 0.285]],
        "ny": [[0, 0.095], [1, 0.095]],
        "nw": [[0, 16], [1, 16]],
        "fx": [[0, 0.135], [1, 0.135]],
        "fy": [[0, 0.102], [1, 0.102]],
        "fw": [[0, 16], [1, 16]],
        "hand_pose": "grip",
        "far_pose": "grip",
    },
    "pain": {
        "lean": [[0, -6], [0.3, -12], [0.65, -5], [1, -8]],
        "weight": [[0, -5], [0.5, 5], [1, -5]],
        "breath": [[0, 0], [0.5, -3], [1, 0]],
        "nx": [[0, 0.24], [0.5, 0.28], [1, 0.22]],
        "ny": [[0, 0.08], [0.5, -0.02], [1, 0.11]],
        "nw": [[0, -25], [0.5, 15], [1, -20]],
        "fx": [[0, 0.08], [0.5, 0.14], [1, 0.06]],
        "fy": [[0, 0.10], [0.5, 0.01], [1, 0.12]],
        "fw": [[0, -30], [0.5, 20], [1, -15]],
        "hand_pose": "open",
        "far_pose": "open",
    },
}
TRACKS["pray"] = TRACKS["namaskar"]


def eval_pose(action: str, u: float, t: float, walk_phase: float = 0.0, global_t: float = None) -> dict:
    u = max(0.0, min(1.0, u))
    if action in ("walk", "run"):
        sp = 10.0 if action == "run" else 5.2
        ph = walk_phase if walk_phase else t * sp
        amp = 0.085 if action == "run" else 0.055
        bob = abs(sin(ph)) * (13.0 if action == "run" else 7.5)
        lean = (7.5 if action == "run" else 3.2) + 2.0 * sin(ph * 2.0)
        return dict(
            lean=lean, weight=4.0 * sin(ph), breath=-bob,
            nx=0.14 + amp * sin(ph), ny=0.19 - 0.028 * abs(sin(ph)), nw=18 * sin(ph),
            fx=0.04 - amp * sin(ph) * 0.7, fy=0.20 - 0.024 * abs(cos(ph)), fw=-16 * sin(ph),
            kick_amt=0.0, lag=-4.0 * sin(ph - 0.4), walk_sin=sin(ph), walk_cos=cos(ph),
            hand_pose="fist" if action == "run" else "open", far_pose="open",
        )

    tr = TRACKS.get(action, TRACKS["idle"])
    u_lag = max(0.0, u - 0.07)
    res = {
        "lean": sample_track(tr["lean"], u),
        "weight": sample_track(tr["weight"], u),
        "breath": sample_track(tr["breath"], u),
        "nx": sample_track(tr["nx"], u),
        "ny": sample_track(tr["ny"], u),
        "nw": sample_track(tr["nw"], u),
        "fx": sample_track(tr["fx"], u),
        "fy": sample_track(tr["fy"], u),
        "fw": sample_track(tr["fw"], u),
        "kick_amt": sample_track(tr.get("kick_amt", 0.0), u),
        "lag": sample_track(tr["weight"], u_lag) - sample_track(tr["weight"], u),
        "walk_sin": 0.0,
        "walk_cos": 0.0,
        "hand_pose": tr["hand_pose"],
        "far_pose": tr["far_pose"],
    }
    va = voice_amp(global_t if global_t is not None else t)
    res["breath"] += -1.6 * sin(t * 2.4) - 1.2 * va
    res["lean"] += 0.8 * sin(t * 1.7) + (1.0 * va if action in ("idle", "bless", "point", "curse") else 0.0)
    res["ny"] += -0.005 * sin(t * 2.2) - (0.006 * va if action in ("idle", "raise", "bless") else 0.0)
    if action == "fear":
        res["nx"] += 0.004 * sin(t * 22.0)
        res["ny"] += 0.003 * cos(t * 19.0)
    elif action == "pain":
        res["nx"] += 0.011 * sin(t * 14.0)
        res["ny"] += 0.009 * cos(t * 17.0)
    return res
