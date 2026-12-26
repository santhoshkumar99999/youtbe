# శివ–శక్తి భాగం 1 | సతీదేవి గాథ (Shiva-Shakti Part 1 | The Sati Saga)

End-to-end automated Telugu mythological storytelling video pipeline in **Traditional Andhra Tholu Bommalata** shadow-puppet theatre style, following the `chatgpt_skills/epic-mythology-animation` schema and rendered in parallel via **GitHub Actions**.

## Pipeline Specs
- **Duration:** `18:24` (`1104.38s`, 25 shots across 9 chapters)
- **Video:** `1920x1080 @ 30fps`, H.264 BT.709, `yuv420p`
- **Visual Style:** Translucent stained goatskin leather puppets, brass pin-joints, perforated filigree borders, backlit stretched-cotton screens (`#F6C453` Gold, `#4EA8DE` Cyan, `#E09F3E` Amber, `#D62828` Crimson Ember), live oil-lamp flicker, parallax push-in, floating dust motes & embers
- **Audio:** Telugu baritone narration (`te-IN-MohanNeural`, `-8%` rate, `-6Hz` pitch, EQ + compression + `-14 LUFS`), sidechain-ducked beneath a custom Indian classical epic score (tanpura, bansuri, veena, shehnai, mridangam/pakhawaj) -> `sati_final_mix.m4a`
- **Subtitles:** 290 Telugu caption chunks (3–6 words, 1 emotional keyword highlighted in `#FFD166`) + Telugu chapter title cards, shaped with HarfBuzz + `Noto Sans Telugu` on Linux runners

## Output Artifact
Once the **Render Sati Saga (Telugu Tholu Bommalata 1080p30)** workflow finishes in the **Actions** tab, download **`sati-saga-part1-telugu-final`** containing:
- `sati_saga_part1_telugu_subtitled.mp4` (final subtitled master)
- `film.mp4` (clean master without burned subtitles)
- `captions.ass` & `captions.srt`
- `storyboard.jpg`
- `film.qc.json`
