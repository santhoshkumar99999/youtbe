"""Synthesize an atmospheric, chapter-mapped traditional Indian classical epic BGM
for Shiva-Shakti Part 1 (The Sati Saga).
Uses pure numpy + scipy (no external licenses required):
  - Tanpura drone (Sa-Pa-Sa-Sa harmonic shimmer)
  - Bansuri bamboo flute (breathy vibrato + portamento glides)
  - Veena (plucked warm sympathetic-string melody)
  - Shehnai undertone (festive reed shimmer in Ch 2)
  - Mridangam / Pakhawaj pulses (deep rhythmic percussion for Ch 4 & Ch 7)
  - Cosmic low Om / brass swell (Ch 6 Yogagni climax & Ch 7 battle)
  - Warm temple convolution-like multi-tap reverb
Outputs:
  - sati_saga/audio/score.wav (48kHz mono PCM, chapter-synced)
  - bgm_indian_epic.wav (same, in workspace root for Section 4B reference)
"""
import json
import wave
from pathlib import Path
import numpy as np
from scipy import signal

ROOT = Path(r"c:\Users\Santhosh\Downloads\6d")
MANIFEST = ROOT / "sati_saga" / "voiceover" / "manifest.json"
OUT_SCORE = ROOT / "sati_saga" / "audio" / "score.wav"
OUT_ROOT = ROOT / "bgm_indian_epic.wav"

SR = 48000
SA = 146.832  # D3 — deep, solemn male mythic pitch center

# Raga pitch ratios (Just intonation for pure tanpura resonance)
RATIOS = {
    "S": 1.0,
    "r": 16 / 15,    # komal Re (Bhairav / pathos)
    "R": 9 / 8,      # shuddha Re
    "g": 6 / 5,      # komal Ga (Shivaranjani / Darbari grief)
    "G": 5 / 4,      # shuddha Ga (Yaman / wedding devotion)
    "m": 4 / 3,      # shuddha Ma
    "M": 45 / 32,    # tivra Ma (mystic / Yaman)
    "P": 3 / 2,      # Pa
    "d": 8 / 5,      # komal Dha (Bhairav / pathos / tension)
    "D": 5 / 3,      # shuddha Dha
    "n": 9 / 5,      # komal Ni
    "N": 15 / 8,     # shuddha Ni
    "S'": 2.0,
    "r'": 2.0 * 16 / 15,
    "g'": 2.0 * 6 / 5,
    "G'": 2.0 * 5 / 4,
    "P'": 3.0,
}

def tanpura_drone(dur_s: float, root_hz: float = SA, rng=None) -> np.ndarray:
    """Rich jawari-like tanpura pluck cycle: Pa - S' - S' - S."""
    if rng is None:
        rng = np.random.default_rng(101)
    n = int(dur_s * SR)
    out = np.zeros(n, dtype=np.float64)
    # Continuous subtle fundamental bed so there are never silent holes
    t = np.arange(n) / SR
    for mult, amp in [(0.5, 0.22), (1.0, 0.30), (1.5, 0.16), (2.0, 0.10), (3.0, 0.05)]:
        lfo = 1.0 + 0.06 * np.sin(2 * np.pi * (0.09 + 0.03 * mult) * t + rng.uniform(0, 6.28))
        out += amp * lfo * np.sin(2 * np.pi * root_hz * mult * t)

    # Periodic plucked tanpura strings every ~1.6s
    pattern = [0.75 * 2.0, 2.0, 2.0, 1.0]  # Pa (low), Sa', Sa', Sa
    pluck_len = int(4.2 * SR)
    step = int(1.65 * SR)
    pt = np.arange(pluck_len) / SR
    for k, pos in enumerate(range(0, n, step)):
        freq = root_hz * pattern[k % 4]
        sig = np.zeros(pluck_len, dtype=np.float64)
        for h in range(1, 9):
            detune = 1.0 + 0.0012 * (h - 1) * np.sin(2 * np.pi * 0.4 * pt)
            decay = np.exp(-pt * (0.42 + 0.24 * h))
            # Jawari swell: upper harmonics blossom slightly after attack
            swell = 1.0 - np.exp(-pt * (28.0 / (0.6 + 0.25 * h)))
            sig += (0.28 / (h ** 0.92)) * swell * decay * np.sin(2 * np.pi * freq * h * detune * pt)
        end = min(n, pos + pluck_len)
        out[pos:end] += sig[: end - pos] * 0.32
    return out

def bansuri_note(freq: float, dur_s: float, amp: float = 0.25, breath: float = 0.045,
                 rng=None, prev_freq: float | None = None) -> np.ndarray:
    """Expressive bamboo flute tone with gentle portamento, breath noise, and vibrato."""
    if rng is None:
        rng = np.random.default_rng(7)
    n = max(64, int(dur_s * SR))
    t = np.arange(n) / SR
    if prev_freq is not None:
        glide_n = min(n, int(0.14 * SR))
        f_env = np.full(n, freq)
        g = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, glide_n))
        f_env[:glide_n] = prev_freq + (freq - prev_freq) * g
    else:
        f_env = np.full(n, freq)
    # Slow classical gamaka/vibrato after attack
    vib_depth = 0.0065 * np.clip((t - 0.2) / 0.5, 0, 1)
    f_env = f_env * (1.0 + vib_depth * np.sin(2 * np.pi * 4.8 * t))
    phase = 2 * np.pi * np.cumsum(f_env) / SR
    tone = 0.78 * np.sin(phase) + 0.16 * np.sin(2 * phase) + 0.045 * np.sin(3 * phase)
    # Soft bamboo air noise filtered around note frequency
    noise = rng.standard_normal(n)
    b, a = signal.butter(2, [max(80, freq * 0.7) / (SR / 2), min(SR / 2 - 200, freq * 2.2) / (SR / 2)], btype="band")
    air = signal.lfilter(b, a, noise) * breath
    env = np.minimum(1.0, t / 0.22) * np.minimum(1.0, (dur_s - t) / 0.35)
    env = np.clip(env, 0, 1) ** 1.15
    return (tone + air) * env * amp

def veena_pluck(freq: float, dur_s: float = 2.6, amp: float = 0.22) -> np.ndarray:
    """Warm plucked Saraswati veena tone with subtle harmonic bend."""
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    # Very slight meend attack bend
    f_env = freq * (1.0 - 0.008 * np.exp(-t * 16.0))
    phase = 2 * np.pi * np.cumsum(f_env) / SR
    sig = np.zeros(n)
    for h, w, d in [(1, 1.0, 1.1), (2, 0.48, 1.9), (3, 0.26, 2.8), (4, 0.14, 3.8), (5, 0.08, 4.9)]:
        sig += w * np.exp(-t * d) * np.sin(h * phase)
    sig *= np.minimum(1.0, t / 0.009)
    return sig * amp

def shehnai_pad(freq: float, dur_s: float, amp: float = 0.10) -> np.ndarray:
    """Warm, distant festive shehnai-like reed swell (softened by low-pass)."""
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    f = freq * (1.0 + 0.007 * np.sin(2 * np.pi * 5.2 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = 0.45 * np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.18 * np.sin(3 * ph) + 0.09 * np.sin(4 * ph)
    b, a = signal.butter(3, min(1900, freq * 3.8) / (SR / 2), btype="low")
    sig = signal.lfilter(b, a, sig)
    env = np.sin(np.pi * np.clip(t / dur_s, 0, 1)) ** 1.3
    return sig * env * amp

def drum_hit(kind: str, amp: float = 0.5) -> np.ndarray:
    """Synthetic mridangam/pakhawaj stroke: 'dha' (deep bass), 'dhin' (resonant), 'ta' (crisp slap)."""
    if kind == "dha":
        dur = 0.65
        t = np.arange(int(dur * SR)) / SR
        f = 82.0 + 54.0 * np.exp(-t * 28.0)
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.2)
        over = 0.22 * np.sin(2 * np.pi * 246.0 * t) * np.exp(-t * 16.0)
        return (body + over) * amp * np.minimum(1.0, t / 0.004)
    elif kind == "dhin":
        dur = 0.52
        t = np.arange(int(dur * SR)) / SR
        f = 104.0 + 36.0 * np.exp(-t * 22.0)
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
        ring = 0.35 * np.sin(2 * np.pi * SA * 2 * t) * np.exp(-t * 9.5)
        return (body + ring) * amp * np.minimum(1.0, t / 0.003)
    else:  # 'ta'
        dur = 0.20
        t = np.arange(int(dur * SR)) / SR
        rng = np.random.default_rng(33)
        ring = np.sin(2 * np.pi * SA * 2.5 * t) * np.exp(-t * 24.0)
        slap = signal.lfilter(*signal.butter(2, [900 / (SR / 2), 3600 / (SR / 2)], "band"),
                              rng.standard_normal(len(t))) * np.exp(-t * 36.0) * 0.45
        return (ring * 0.7 + slap) * amp * np.minimum(1.0, t / 0.002)

def temple_reverb(x: np.ndarray) -> np.ndarray:
    """Fast multi-tap warm acoustic reverb simulating a grand stone hall."""
    out = x.copy()
    taps = [(0.085, 0.24), (0.17, 0.18), (0.29, 0.13), (0.46, 0.095), (0.71, 0.06), (1.05, 0.035)]
    for delay_s, g in taps:
        d = int(delay_s * SR)
        if d < len(x):
            out[d:] += x[:-d] * g
    # Gentle warmth low-pass on tails
    b, a = signal.butter(2, 4200 / (SR / 2), btype="low")
    return 0.72 * out + 0.28 * signal.lfilter(b, a, out)

def build_melody(dur_s: float, notes_seq: list[str], instrument: str, base_mult: float,
                 note_dur_range: tuple[float, float], pause_range: tuple[float, float],
                 amp: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    out = np.zeros(n, dtype=np.float64)
    cursor = rng.uniform(0.6, 1.8)
    prev_f = None
    idx = 0
    while cursor < dur_s - 2.0:
        sym = notes_seq[idx % len(notes_seq)]
        if rng.random() < 0.28:
            sym = rng.choice(notes_seq)
        freq = SA * base_mult * RATIOS[sym]
        nd = rng.uniform(*note_dur_range)
        if instrument == "bansuri":
            sig = bansuri_note(freq, nd, amp=amp, rng=rng, prev_freq=prev_f)
        elif instrument == "veena":
            sig = veena_pluck(freq, nd + 1.2, amp=amp)
        else:
            sig = shehnai_pad(freq, nd + 0.8, amp=amp)
        start = int(cursor * SR)
        end = min(n, start + len(sig))
        out[start:end] += sig[: end - start]
        prev_f = freq
        cursor += nd * 0.82 + rng.uniform(*pause_range)
        idx += 1
    return out

def render_chapter_bed(ch: int, dur_s: float) -> np.ndarray:
    n = int(dur_s * SR)
    t = np.arange(n) / SR
    seed = 500 + ch * 37
    # Base tanpura drone for every chapter, pitch/intensity shifted per mood
    bed = tanpura_drone(dur_s, SA * (0.94 if ch == 7 else 1.0), np.random.default_rng(seed)) * 0.48

    if ch == 1:
        # Divine / Prophecy: Raga Bhairav-inspired bansuri + tanpura
        bed += build_melody(dur_s, ["S", "r", "G", "m", "P", "m", "G", "r", "S", "P", "d", "P", "G"],
                            "bansuri", 2.0, (2.4, 4.4), (0.8, 2.2), 0.34, seed)
    elif ch == 2:
        # Celebration / Romance: Raga Yaman-like veena + festive shehnai undertone
        bed += build_melody(dur_s, ["S", "R", "G", "M", "P", "D", "N", "S'", "N", "D", "P", "G"],
                            "veena", 2.0, (1.1, 2.2), (0.2, 0.9), 0.34, seed)
        bed += build_melody(dur_s, ["G", "P", "N", "D", "P", "S'"],
                            "shehnai", 2.0, (3.2, 5.4), (2.5, 5.0), 0.14, seed + 5)
    elif ch == 3:
        # Mystery / Doubt: low eerie tanpura + sparse high wind-chime-like veena plucks
        bed *= 1.1
        bed += build_melody(dur_s, ["S", "g", "m", "P", "d", "P", "g", "S"],
                            "bansuri", 2.0, (3.0, 5.2), (1.8, 3.8), 0.22, seed)
        bed += build_melody(dur_s, ["S'", "P'", "g'", "S'"],
                            "veena", 2.0, (1.5, 2.5), (3.5, 6.5), 0.12, seed + 9)
    elif ch == 4:
        # Rising Tension: deep drone + slow ominous pulse
        sub = 0.24 * np.sin(2 * np.pi * (SA * 0.5) * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.14 * t))
        bed += sub
        beat = 2.4
        pos = 0.5
        while pos < dur_s - 1.0:
            hit = drum_hit("dha" if int(pos / beat) % 2 == 0 else "dhin", 0.36)
            i = int(pos * SR)
            end = min(n, i + len(hit))
            bed[i:end] += hit[: end - i]
            pos += beat
        bed += build_melody(dur_s, ["S", "r", "S", "d", "P", "r", "S"],
                            "bansuri", 1.0, (2.6, 4.2), (1.6, 3.0), 0.22, seed)
    elif ch == 5:
        # Pathos / Foreboding: melancholic solo bansuri (Shivaranjani)
        bed += build_melody(dur_s, ["S", "R", "g", "P", "D", "P", "g", "R", "S", "g", "R", "S"],
                            "bansuri", 2.0, (2.8, 4.8), (0.9, 2.4), 0.38, seed)
    elif ch == 6:
        # Sacrifice / Climax: bansuri fading into roaring low drone + intensifying heartbeat
        fade_out = np.clip(1.0 - (t / dur_s) * 0.9, 0.08, 1.0)
        bed += build_melody(dur_s, ["P", "d", "P", "g", "r", "S"],
                            "bansuri", 2.0, (2.8, 4.8), (0.7, 2.0), 0.36, seed) * fade_out
        swell = np.clip((t - dur_s * 0.25) / (dur_s * 0.65), 0.0, 1.0) ** 1.4
        om = (0.36 * np.sin(2 * np.pi * (SA * 0.5) * t)
              + 0.24 * np.sin(2 * np.pi * SA * t)
              + 0.14 * np.sin(2 * np.pi * (SA * 1.5) * t)) * swell
        bed += om
        pos = dur_s * 0.40
        while pos < dur_s - 0.8:
            frac = (pos - dur_s * 0.4) / (dur_s * 0.6)
            hit = drum_hit("dha", 0.28 + 0.42 * frac)
            i = int(pos * SR)
            end = min(n, i + len(hit))
            bed[i:end] += hit[: end - i]
            pos += max(0.55, 1.9 - 1.25 * frac)
    elif ch == 7:
        # Cosmic Wrath / Virabhadra: intense pakhawaj / mridangam + dark brass swells
        tala = ["dha", "ta", "dhin", "dha", "ta", "ta", "dha", "dhin"]
        step = 0.42
        k = 0
        pos = 0.0
        while pos < dur_s - 0.4:
            intensity = 0.62 + 0.32 * np.sin(np.pi * np.clip(pos / dur_s, 0, 1))
            hit = drum_hit(tala[k % len(tala)], intensity * 0.58)
            i = int(pos * SR)
            end = min(n, i + len(hit))
            bed[i:end] += hit[: end - i]
            pos += step * (0.85 if k % 16 >= 12 else 1.0)
            k += 1
        # Fierce low brass/drone chord
        brass = (0.26 * np.sin(2 * np.pi * (SA * 0.5) * t)
                 + 0.20 * np.sin(2 * np.pi * (SA * 0.75) * t)
                 + 0.12 * np.sin(2 * np.pi * (SA * 1.066) * t))
        bed += brass * (0.65 + 0.35 * np.sin(2 * np.pi * 0.18 * t))
    elif ch == 8:
        # Calm / Mercy: warm veena + gentle flute
        bed += build_melody(dur_s, ["S", "R", "G", "P", "D", "S'", "D", "P", "G", "R", "S"],
                            "veena", 2.0, (1.4, 2.5), (0.5, 1.3), 0.30, seed)
        bed += build_melody(dur_s, ["G", "P", "D", "P", "G", "S"],
                            "bansuri", 2.0, (2.8, 4.4), (1.4, 2.8), 0.28, seed + 3)
    else:
        # Ch 9 Grief / Rebirth Hook: solo mourning bansuri + echoing tanpura
        bed *= 1.15
        bed += build_melody(dur_s, ["S", "g", "R", "S", "d", "P", "g", "r", "S", "P", "g", "S"],
                            "bansuri", 2.0, (3.2, 5.6), (1.2, 2.8), 0.38, seed)

    # Smooth fade in/out for seamless chapter transitions
    fade_n = min(n // 4, int(1.8 * SR))
    ramp = np.linspace(0, 1, fade_n)
    bed[:fade_n] *= ramp
    bed[-fade_n:] *= ramp[::-1]
    return temple_reverb(bed)

def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    total_s = manifest["total_duration_s"]
    gap_s = manifest["gap_between_chapters_s"]
    total_n = int(round(total_s * SR)) + SR  # tiny tail cushion
    full = np.zeros(total_n, dtype=np.float64)

    print(f"[BGM] Composing {total_s:.2f}s classical Indian epic score ({len(manifest['chapters'])} chapters)...")
    for ch in manifest["chapters"]:
        idx = ch["chapter"]
        start_s = ch["start_s"]
        dur_s = ch["duration_s"] + gap_s + 1.2  # overlap smoothly into next chapter
        seg = render_chapter_bed(idx, dur_s)
        i0 = int(round(start_s * SR))
        i1 = min(total_n, i0 + len(seg))
        full[i0:i1] += seg[: i1 - i0]
        print(f"  - Ch {idx} ({ch['title_en']}): {start_s:.1f}s -> {start_s + ch['duration_s']:.1f}s")

    # Normalize gently to peak -3 dBFS
    peak = max(1e-6, np.max(np.abs(full)))
    full = full / peak * 0.72
    pcm = (np.clip(full, -1.0, 1.0) * 32767).astype("<i2")

    OUT_SCORE.parent.mkdir(parents=True, exist_ok=True)
    for out_path in (OUT_SCORE, OUT_ROOT):
        with wave.open(str(out_path), "wb") as wf:
            wf.setparams((1, 2, SR, 0, "NONE", ""))
            wf.writeframes(pcm.tobytes())
    print(f"[BGM] Saved: {OUT_SCORE} & {OUT_ROOT} ({len(pcm)/SR:.2f}s)")

if __name__ == "__main__":
    main()
