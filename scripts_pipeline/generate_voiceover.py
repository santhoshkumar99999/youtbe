"""Generate Telugu baritone voiceover for Shiva-Shakti Part 1 (The Sati Saga).
Uses edge-tts (te-IN-MohanNeural, rate=-8%, pitch=-6Hz), captures exact
sentence/word boundary timestamps, and masters each chapter with warm baritone
EQ, gentle compression, and -14 LUFS normalization.
"""
import asyncio
import json
import subprocess
from pathlib import Path
import edge_tts

ROOT = Path(r"c:\Users\Santhosh\Downloads\6d")
TEXT_FILE = ROOT / "sati_saga_telugu.txt"
OUT_DIR = ROOT / "sati_saga" / "voiceover"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "te-IN-MohanNeural"
RATE = "-8%"
PITCH = "-6Hz"

CHAPTER_META = [
    (1, "అధ్యాయం 1: రెండు హెచ్చరికలు", "Two Warnings"),
    (2, "అధ్యాయం 2: శివ–సతి వివాహం", "Shiva-Sati Wedding"),
    (3, "అధ్యాయం 3: సీతాదేవి రూపం", "The Form of Sita"),
    (4, "అధ్యాయం 4: ప్రయాగలో అవమానం", "Humiliation at Prayag"),
    (5, "అధ్యాయం 5: పిలుపు లేని యాగం", "The Uninvited Yagna"),
    (6, "అధ్యాయం 6: యోగాగ్నిలో దేహత్యాగం", "Yogagni Sacrifice"),
    (7, "అధ్యాయం 7: వీరభద్రుని ప్రళయం", "Wrath of Virabhadra"),
    (8, "అధ్యాయం 8: మేక తల", "The Goat Head"),
    (9, "అధ్యాయం 9: అస్థుల మాల", "Garland of Bones"),
]

MASTER_AF = (
    "equalizer=f=120:t=q:w=1.2:g=4,"
    "equalizer=f=3200:t=q:w=1.5:g=2,"
    "acompressor=threshold=-18dB:ratio=3:attack=15:release=180,"
    "loudnorm=I=-14:TP=-1.5:LRA=9"
)

def probe_duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ]).decode().strip()
    return float(out)

async def synth_chapter(idx: int, text: str) -> dict:
    ch_tag = f"ch{idx:02d}"
    txt_path = OUT_DIR / f"{ch_tag}.txt"
    raw_mp3 = OUT_DIR / f"{ch_tag}_raw.mp3"
    master_wav = OUT_DIR / f"{ch_tag}_master.wav"
    events_json = OUT_DIR / f"{ch_tag}_boundaries.json"

    txt_path.write_text(text, encoding="utf-8")

    if not raw_mp3.exists() or raw_mp3.stat().st_size == 0 or not events_json.exists():
        print(f"[TTS] Synthesizing {ch_tag} ({len(text)} chars)...", flush=True)
        # Edge-tts 7.x defaults to SentenceBoundary unless boundary="WordBoundary" is requested
        # Try WordBoundary first; fallback gracefully
        boundaries = []
        audio_bytes = bytearray()
        try:
            comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
        except TypeError:
            comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH)

        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                audio_bytes.extend(chunk["data"])
            elif chunk["type"] in ("WordBoundary", "SentenceBoundary"):
                boundaries.append({
                    "type": chunk["type"],
                    "offset_s": chunk["offset"] / 10_000_000.0,
                    "duration_s": chunk["duration"] / 10_000_000.0,
                    "text": chunk["text"],
                })
        raw_mp3.write_bytes(bytes(audio_bytes))
        events_json.write_text(json.dumps(boundaries, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[TTS] {ch_tag} done: {len(audio_bytes)} bytes, {len(boundaries)} boundaries", flush=True)
    else:
        boundaries = json.loads(events_json.read_text(encoding="utf-8"))

    if not master_wav.exists() or master_wav.stat().st_size == 0:
        print(f"[FFmpeg] Mastering {ch_tag} -> -14 LUFS 48kHz mono WAV...", flush=True)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(raw_mp3),
            "-af", MASTER_AF,
            "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le",
            str(master_wav),
        ], check=True)

    dur = probe_duration(master_wav)
    return {
        "chapter": idx,
        "title_te": CHAPTER_META[idx - 1][1],
        "title_en": CHAPTER_META[idx - 1][2],
        "text": text,
        "raw_mp3": str(raw_mp3),
        "master_wav": str(master_wav),
        "boundaries_json": str(events_json),
        "duration_s": dur,
        "boundary_count": len(boundaries),
    }

async def main():
    paragraphs = [p.strip() for p in TEXT_FILE.read_text(encoding="utf-8").split("\n\n") if p.strip()]
    if len(paragraphs) != 9:
        raise ValueError(f"Expected 9 chapter paragraphs, got {len(paragraphs)}")

    # Synthesize with modest concurrency (3 at a time) so edge-tts stays polite and reliable
    sem = asyncio.Semaphore(3)
    async def guarded(i, p):
        async with sem:
            return await synth_chapter(i, p)

    results = await asyncio.gather(*[guarded(i + 1, p) for i, p in enumerate(paragraphs)])
    results.sort(key=lambda r: r["chapter"])

    # Compute cumulative timeline with 0.8s dramatic chapter breath silence between chapters
    GAP_S = 0.8
    cursor = 0.0
    for r in results:
        r["start_s"] = round(cursor, 3)
        r["end_s"] = round(cursor + r["duration_s"], 3)
        cursor += r["duration_s"] + GAP_S

    total_s = round(results[-1]["end_s"], 3)
    manifest = {
        "voice": VOICE,
        "rate": RATE,
        "pitch": PITCH,
        "gap_between_chapters_s": GAP_S,
        "total_duration_s": total_s,
        "chapters": results,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Concatenate into full sati_master_voice.wav with clean silence gaps
    silence_wav = OUT_DIR / "_gap.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "lavfi",
        "-i", f"anullsrc=r=48000:cl=mono", "-t", str(GAP_S),
        "-c:a", "pcm_s16le", str(silence_wav)
    ], check=True)

    concat_list = OUT_DIR / "_concat.txt"
    lines = []
    for i, r in enumerate(results):
        lines.append(f"file '{Path(r['master_wav']).as_posix()}'")
        if i < len(results) - 1:
            lines.append(f"file '{silence_wav.as_posix()}'")
    concat_list.write_text("\n".join(lines), encoding="utf-8")

    full_wav = ROOT / "sati_master_voice.wav"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_list), "-c:a", "pcm_s16le", str(full_wav)
    ], check=True)

    print(f"\n=== VOICEOVER SUMMARY ===")
    for r in results:
        m, s = divmod(r["start_s"], 60)
        print(f"Ch {r['chapter']}: [{int(m):02d}:{s:05.2f}] dur={r['duration_s']:.2f}s  boundaries={r['boundary_count']}  {r['title_en']}")
    tm, ts = divmod(total_s, 60)
    print(f"TOTAL: {int(tm):02d}:{ts:05.2f} ({total_s:.2f}s) -> {full_wav}")

if __name__ == "__main__":
    asyncio.run(main())
