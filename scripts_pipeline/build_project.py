"""Build the complete chatgpt_skills/epic-mythology-animation-compliant project
for Shiva-Shakti Part 1 (The Sati Saga) in Telugu.
Creates:
  - sati_saga/story.json (36 dynamic storyboard shots synced to real WordBoundary timestamps)
  - sati_saga/identity.lock (locked hashes for all 12 custom Tholu Bommalata puppets)
  - sati_saga/audio/<shot_id>.wav (sliced cleanly from mastered Telugu voiceover)
  - sati_saga/final/captions.srt & captions.ass (4-6 word Telugu chunks, #FFD166 keyword highlight)
  - sati_saga/prompts/tholu_bommalata_prompts.json & .md (locked master prefix applied to every shot)
  - sati_saga/shorts_blueprint.json (9-chapter vertical Shorts split blueprint for 1080x1920)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"c:\Users\Santhosh\Downloads\6d")
PROJ = ROOT / "sati_saga"
VO_DIR = PROJ / "voiceover"
AUDIO_DIR = PROJ / "audio"
FINAL_DIR = PROJ / "final"
PROMPTS_DIR = PROJ / "prompts"
for d in (AUDIO_DIR, FINAL_DIR, PROMPTS_DIR):
    d.mkdir(parents=True, exist_ok=True)

SKILL_SCRIPTS = ROOT / "chatgpt_skills" / "epic-mythology-animation" / "scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))
import character_manager as cm

MASTER_PREFIX = (
    "Traditional Andhra Tholu Bommalata leather shadow puppet theatre art style, "
    "translucent stained goatskin leather silhouette puppets with intricate perforated "
    "filigree patterns and ornate traditional jewelry, visible brass pin-joints at "
    "shoulders, elbows, wrists, and neck, backlit stretched cotton screen with warm "
    "golden-amber radial glow fading into deep indigo-umber edges, subtle floating "
    "dust motes and embers, rich hand-painted mineral dyes in saffron, crimson, emerald, "
    "and gold, theatrical Indian epic storytelling aesthetic, no 3D CGI, no modern anime."
)

# Emotional Telugu keywords to highlight in #FFD166 inside subtitles
HIGHLIGHT_WORDS = {
    "సతీదేవి", "సతి", "శివుడు", "శివుడి", "మహాదేవుడు", "పరమశివుడి", "పరమేశ్వరా",
    "ఆదిశక్తి", "దక్షుడు", "దక్షుడి", "దక్ష", "దక్షా", "వీరభద్రుడు", "వీరభద్రుని",
    "మహాకాళి", "యోగాగ్ని", "ప్రళయాగ్ని", "ప్రళయం", "వివాహం", "సందేహం", "ప్రతిజ్ఞ",
    "శాపం", "శపిస్తున్నాను", "హెచ్చరికలు", "అవమానిస్తావో", "అవమానం", "త్యజిస్తాను",
    "శ్రీమహావిష్ణువు", "శ్రీరాముడి", "సీతాదేవి", "నందా", "కైలాసంలో", "కైలాసానికి",
    "దండకారణ్యానికి", "కనఖల్‌లో", "యజ్ఞం", "యజ్ఞాన్ని", "భస్మమైపోయింది", "భస్మం",
    "మేక", "అస్థుల", "పార్వతిగా", "తారకాసురుడు", "రుద్ర", "నందీశ్వరుడు", "దధీచి",
    "ప్రణామం", "ఆకాశవాణి", "నవదుర్గలు", "భద్రకాళి", "బ్రహ్మదేవుడు", "రెండో",
    "సమాధిలో", "నాశనానికి", "గర్జించింది", "కన్నీరు", "క్షోభ", "వరం", "తపస్సు",
}

# Chapter visual blueprints: (palette_key, lighting_key, center_hex, edge_hex, bg_file, shot_plans)
# Each shot plan: (cast_list, blocking_dict, effects_list, sound, objective, prompt_detail)
CHAPTER_PLANS = {
    1: {
        "palette": "divine", "lighting": "divine", "center_hex": "#F6C453", "edge_hex": "#1B263B",
        "bg": "bg/bg_ch01.png", "title_te": "అధ్యాయం 1 • రెండు హెచ్చరికలు", "title_en": "Two Warnings",
        "mood": "Divine / Prophecy", "audio_cue": "Tanpura drone + soft bansuri",
        "shots": [
            (["daksha", "parvati_glow"], {"daksha": {"x": 620, "y": 825, "facing": 1, "scale": 1.0}, "parvati_glow": {"x": 1240, "y": 790, "facing": -1, "scale": 1.06}},
             [{"name": "gold", "x": 1240, "y": 540, "count": 40}], "conch",
             "Daksha praying by ocean as luminous Adi Shakti appears",
             "Daksha Prajapati kneeling by backlit cosmic ocean waves, luminous Adi Shakti emerging inside a filigree golden solar halo."),
            (["sati", "shiva"], {"sati": {"x": 700, "y": 815, "facing": 1, "scale": 0.94}, "shiva": {"x": 1210, "y": 815, "facing": -1, "scale": 1.04}},
             [{"name": "petals", "x": 960, "y": 140, "count": 32}], "bell",
             "Sati performing Nanda Vrata vigil; Shiva appearing under crescent moon",
             "Young Devi Sati praying under a hanging crescent moon; Mahadeva Shiva emerging with glowing trident and crescent jata crown."),
            (["vishnu", "shiva", "sati"], {"vishnu": {"x": 450, "y": 820, "facing": 1, "scale": 0.95}, "shiva": {"x": 980, "y": 815, "facing": -1, "scale": 1.02}, "sati": {"x": 1420, "y": 820, "facing": -1, "scale": 0.94}},
             [{"name": "gold", "x": 960, "y": 520, "count": 35}], "wind",
             "Two warnings hanging silently over the sacred union",
             "Vishnu watching from the left, Shiva granting the boon, Sati receiving the vow under twin glowing omens in deep indigo-gold backlight."),
        ],
    },
    2: {
        "palette": "sunrise", "lighting": "sunrise", "center_hex": "#F6C453", "edge_hex": "#2B1B17",
        "bg": "bg/bg_ch02.png", "title_te": "అధ్యాయం 2 • శివ–సతి వివాహం", "title_en": "Shiva-Sati Wedding",
        "mood": "Celebration / Romance", "audio_cue": "Veena + festive shehnai undertone",
        "shots": [
            (["shiva", "nandi", "vishnu"], {"nandi": {"x": 740, "y": 845, "facing": 1, "scale": 1.02}, "shiva": {"x": 740, "y": 715, "facing": 1, "scale": 0.92}, "vishnu": {"x": 1340, "y": 815, "facing": -1, "scale": 0.98}},
             [{"name": "petals", "x": 960, "y": 150, "count": 38}], "conch",
             "Shiva's celestial wedding procession on Nandi",
             "Shiva riding sacred Nandi adorned in gold ornaments and glowing serpent necklace, Vishnu accompanying beneath marigold toran garlands."),
            (["shiva", "sati", "daksha"], {"daksha": {"x": 450, "y": 820, "facing": 1, "scale": 0.95}, "shiva": {"x": 900, "y": 815, "facing": 1, "scale": 1.02}, "sati": {"x": 1240, "y": 820, "facing": -1, "scale": 0.95}},
             [{"name": "gold", "x": 1070, "y": 540, "count": 42}], "bell",
             "Sacred wedding before the backlit agni altar",
             "Daksha joyfully placing Sati's hand in Shiva's before the sacred perforated wedding fire under a golden temple mandapam arch."),
            (["shiva", "sati"], {"shiva": {"x": 790, "y": 815, "facing": 1, "scale": 1.02}, "sati": {"x": 1150, "y": 820, "facing": -1, "scale": 0.95}},
             [{"name": "mist", "x": 960, "y": 760, "count": 20}], "wind",
             "Blissful ten thousand divine years on Kailash above clouds",
             "Shiva and Sati framed above backlit Himalayan clouds in warm amber light, subtle romantic stillness before departing toward Dandakaranya."),
        ],
    },
    3: {
        "palette": "moonlight", "lighting": "moonlight", "center_hex": "#4EA8DE", "edge_hex": "#0D1B2A",
        "bg": "bg/bg_ch03.png", "title_te": "అధ్యాయం 3 • సీతాదేవి రూపం", "title_en": "The Form of Sita",
        "mood": "Mystery / Doubt", "audio_cue": "Low tanpura + sparse wind chimes",
        "shots": [
            (["shiva", "sati", "rama"], {"shiva": {"x": 520, "y": 820, "facing": 1, "scale": 1.0}, "sati": {"x": 850, "y": 825, "facing": 1, "scale": 0.92}, "rama": {"x": 1390, "y": 820, "facing": -1, "scale": 0.98}},
             [{"name": "mist", "x": 960, "y": 750, "count": 24}], "forest",
             "Dandaka forest — Shiva bows to grieving prince Rama",
             "Moonlit cyan Dandaka forest arches; Shiva bowing gracefully toward Sri Rama carrying Kodanda bow, doubt flickering in Sati's silhouette."),
            (["sati", "rama"], {"sati": {"x": 680, "y": 820, "facing": 1, "scale": 0.96}, "rama": {"x": 1240, "y": 820, "facing": -1, "scale": 1.0}},
             [{"name": "gold", "x": 960, "y": 460, "count": 24}], "wind",
             "Sati tests Rama in Sita's form; Rama salutes Mother Sati",
             "Sati standing in Sita's guise facing serene Sri Rama whose raised joined hands salute her under a glowing cyan full moon halo."),
            (["shiva", "sati"], {"shiva": {"x": 690, "y": 815, "facing": 1, "scale": 1.02}, "sati": {"x": 1220, "y": 820, "facing": -1, "scale": 0.94}},
             [{"name": "mist", "x": 960, "y": 770, "count": 20}], "bell",
             "The silent vow fulfilled in Shiva's heart",
             "Wide solemn separation between Shiva closing his eyes in silent vow and Sati standing humbled in midnight blue backlit mist."),
        ],
    },
    4: {
        "palette": "battle", "lighting": "battle", "center_hex": "#E09F3E", "edge_hex": "#14080E",
        "bg": "bg/bg_ch04.png", "title_te": "అధ్యాయం 4 • ప్రయాగలో అవమానం", "title_en": "Humiliation at Prayag",
        "mood": "Rising Tension", "audio_cue": "Deep drone + slow tension pulse",
        "shots": [
            (["shiva", "sati", "daksha"], {"shiva": {"x": 560, "y": 830, "facing": 1, "scale": 0.98}, "sati": {"x": 850, "y": 830, "facing": 1, "scale": 0.90}, "daksha": {"x": 1350, "y": 815, "facing": -1, "scale": 1.06}},
             [{"name": "dust", "x": 960, "y": 760, "count": 22}], "wind",
             "Daksha enters the grand Prayag court; Shiva remains calm",
             "Burnt amber backlit Prayag court pillars; proud Daksha entering wrathfully pointing at serene Mahadeva and Sati."),
            (["daksha", "nandi", "shiva"], {"shiva": {"x": 460, "y": 820, "facing": 1, "scale": 0.96}, "nandi": {"x": 910, "y": 840, "facing": 1, "scale": 1.02}, "daksha": {"x": 1390, "y": 815, "facing": -1, "scale": 1.05}},
             [{"name": "sparks", "x": 1120, "y": 540, "count": 26}], "thunder",
             "Nandishvara curses Daksha's head to become a goat's",
             "Red-eyed Nandishvara rearing fiercely between Shiva and wrathful Daksha beneath burnt amber court arches and flickering sparks."),
            (["daksha", "vishnu"], {"daksha": {"x": 700, "y": 820, "facing": 1, "scale": 1.02}, "vishnu": {"x": 1280, "y": 820, "facing": -1, "scale": 0.98}},
             [{"name": "fire", "x": 960, "y": 760, "count": 24}], "conch",
             "Daksha prepares the great uninvited Kankhal Yagna",
             "Daksha burning with vengeance planning the grand yagna of 86,000 priests, excluding only Shiva and Sati."),
        ],
    },
    5: {
        "palette": "palace", "lighting": "palace", "center_hex": "#E09F3E", "edge_hex": "#2B1B17",
        "bg": "bg/bg_ch05.png", "title_te": "అధ్యాయం 5 • పిలుపు లేని యాగం", "title_en": "The Uninvited Yagna",
        "mood": "Pathos / Foreboding", "audio_cue": "Melancholic solo bansuri",
        "shots": [
            (["dadhichi", "daksha"], {"dadhichi": {"x": 680, "y": 825, "facing": 1, "scale": 0.98}, "daksha": {"x": 1260, "y": 815, "facing": -1, "scale": 1.02}},
             [{"name": "dust", "x": 960, "y": 760, "count": 20}], "wind",
             "Sage Dadhichi walks out warning Daksha of impending doom",
             "Kankhal grand yagna pavilion backlit in soft amber; ascetic sage Dadhichi raising his staff warning scornful Daksha."),
            (["shiva", "sati"], {"shiva": {"x": 680, "y": 815, "facing": 1, "scale": 1.02}, "sati": {"x": 1190, "y": 820, "facing": -1, "scale": 0.96}},
             [{"name": "mist", "x": 960, "y": 780, "count": 20}], "wind",
             "Shiva warns Sati not to go uninvited; Sati insists",
             "Somber warm umber framing of Shiva cautioning Sati with outstretched hand before sending her like a queen on Nandi."),
            (["sati", "nandi", "daksha"], {"nandi": {"x": 520, "y": 845, "facing": 1, "scale": 0.92}, "sati": {"x": 880, "y": 820, "facing": 1, "scale": 0.95}, "daksha": {"x": 1390, "y": 815, "facing": -1, "scale": 1.02}},
             [{"name": "dust", "x": 960, "y": 750, "count": 22}], "bell",
             "Sati arrives at Kankhal — Shiva has no share in the yagna",
             "Sati stepping past royal Nandi into Daksha's cold pavilion where every god has an offering except Mahadeva."),
        ],
    },
    6: {
        "palette": "fire", "lighting": "fire", "center_hex": "#D62828", "edge_hex": "#14080E",
        "bg": "bg/bg_ch06.png", "title_te": "అధ్యాయం 6 • యోగాగ్నిలో దేహత్యాగం", "title_en": "Yogagni Sacrifice",
        "mood": "Sacrifice / Climax", "audio_cue": "Bansuri fading into roaring low drone",
        "shots": [
            (["sati", "daksha"], {"sati": {"x": 680, "y": 815, "facing": 1, "scale": 1.0}, "daksha": {"x": 1270, "y": 815, "facing": -1, "scale": 1.02}},
             [{"name": "sparks", "x": 960, "y": 600, "count": 32}], "thunder",
             "Sati's thunderous rebuke to Daksha and silent assembly",
             "Soft amber shifting toward crimson ember; furious Sati confronting cold Daksha in stark shadow-puppet silhouette contrast."),
            (["sati_veil"], {"sati_veil": {"x": 960, "y": 820, "facing": 1, "scale": 1.08}},
             [{"name": "fire", "x": 960, "y": 620, "count": 48}, {"name": "gold", "x": 960, "y": 540, "count": 40}], "energy",
             "Sati drapes her veil and invokes inner Yogagni (no fire-pit jump)",
             "Centered backlit Devi Sati draped in translucent veil, golden-crimson Yogagni flames ascending purely from within her meditative yogic focus."),
            (["sati_veil", "daksha"], {"sati_veil": {"x": 760, "y": 820, "facing": 1, "scale": 0.94}, "daksha": {"x": 1350, "y": 820, "facing": -1, "scale": 0.98}},
             [{"name": "fire", "x": 760, "y": 560, "count": 46}, {"name": "sparks", "x": 960, "y": 500, "count": 38}], "thunder",
             "The first warning comes true; sky-voice condemns Daksha",
             "Crimson-black backlit hall illuminated by rising Yogagni embers as horrified Daksha recoils and fleeing ganas race toward Kailash."),
        ],
    },
    7: {
        "palette": "fire", "lighting": "fire", "center_hex": "#D62828", "edge_hex": "#14080E",
        "bg": "bg/bg_ch07.png", "title_te": "అధ్యాయం 7 • వీరభద్రుని ప్రళయం", "title_en": "Wrath of Virabhadra",
        "mood": "Cosmic Wrath", "audio_cue": "Intense pakhawaj / mridangam + brass swells",
        "shots": [
            (["shiva"], {"shiva": {"x": 960, "y": 815, "facing": 1, "scale": 1.10}},
             [{"name": "lightning", "x": 960, "y": 420, "count": 28}, {"name": "fire", "x": 960, "y": 640, "count": 40}], "thunder",
             "Shiva tears his matted jata lock and slams it on the mountain",
             "Crimson eclipse backlight; towering furious Mahadeva tearing a glowing lock of jata releasing seismic crimson-gold lightning."),
            (["virabhadra", "mahakali"], {"virabhadra": {"x": 700, "y": 825, "facing": 1, "scale": 1.06}, "mahakali": {"x": 1240, "y": 825, "facing": -1, "scale": 1.0}},
             [{"name": "fire", "x": 960, "y": 560, "count": 50}, {"name": "sparks", "x": 960, "y": 480, "count": 44}], "battle",
             "Thousand-armed Virabhadra and Mahakali emerge in fury",
             "Monumental multi-armed Virabhadra and fierce Mahakali rising side-by-side against cracked crimson ember sky and ringed eclipse sun."),
            (["virabhadra", "daksha"], {"virabhadra": {"x": 720, "y": 825, "facing": 1, "scale": 1.08}, "daksha": {"x": 1290, "y": 830, "facing": -1, "scale": 0.92}},
             [{"name": "shockwave", "x": 960, "y": 520, "count": 5}, {"name": "fire", "x": 1200, "y": 620, "count": 46}], "clash",
             "Destruction of Daksha's yagna and Daksha's beheading",
             "Virabhadra confronting terrified Daksha amidst exploding golden-crimson embers as his head is offered into the ruined yagna fire."),
        ],
    },
    8: {
        "palette": "temple", "lighting": "temple", "center_hex": "#F6C453", "edge_hex": "#1B263B",
        "bg": "bg/bg_ch08.png", "title_te": "అధ్యాయం 8 • మేక తల", "title_en": "The Goat Head",
        "mood": "Calm / Mercy", "audio_cue": "Warm veena + gentle flute",
        "shots": [
            (["shiva", "vishnu"], {"shiva": {"x": 720, "y": 820, "facing": 1, "scale": 1.02}, "vishnu": {"x": 1220, "y": 820, "facing": -1, "scale": 0.98}},
             [{"name": "gold", "x": 960, "y": 480, "count": 32}], "bell",
             "Serene Shiva beneath the giant hundred-yojana banyan tree",
             "Warm gold-indigo Kailash backlight; serene Mahadeva seated beneath a sweeping banyan tree canopy with hanging aerial roots, saluting Sri Maha Vishnu."),
            (["shiva", "daksha_goat"], {"shiva": {"x": 700, "y": 820, "facing": 1, "scale": 1.04}, "daksha_goat": {"x": 1230, "y": 825, "facing": -1, "scale": 0.98}},
             [{"name": "petals", "x": 960, "y": 140, "count": 28}, {"name": "gold", "x": 1100, "y": 540, "count": 28}], "conch",
             "Shiva revives Daksha with the sacrificial goat's head",
             "Merciful Mahadeva blessing the revived goat-headed Daksha fulfilling Nandishvara's curse in calm golden light."),
        ],
    },
    9: {
        "palette": "moonlight", "lighting": "moonlight", "center_hex": "#4EA8DE", "edge_hex": "#0D1B2A",
        "bg": "bg/bg_ch09.png", "title_te": "అధ్యాయం 9 • అస్థుల మాల", "title_en": "Garland of Bones",
        "mood": "Grief / Rebirth Hook", "audio_cue": "Solo mourning bansuri + echoing tanpura",
        "shots": [
            (["shiva"], {"shiva": {"x": 780, "y": 825, "facing": 1, "scale": 1.02}},
             [{"name": "mist", "x": 960, "y": 760, "count": 26}, {"name": "gold", "x": 780, "y": 520, "count": 22}], "wind",
             "Shiva wandering backlit Himalayan peaks in mourning",
             "Snowy cyan backlit Himalayan peaks under a deep midnight starfield; solitary mourning Mahadeva entering deep snow samadhi."),
            (["shiva", "parvati_glow"], {"shiva": {"x": 640, "y": 825, "facing": 1, "scale": 0.98}, "parvati_glow": {"x": 1360, "y": 760, "facing": -1, "scale": 0.88}},
             [{"name": "gold", "x": 1360, "y": 480, "count": 36}, {"name": "mist", "x": 960, "y": 780, "count": 22}], "conch",
             "Rebirth promise — distant glowing silhouette of Parvati",
             "Shiva in deep Himalayan meditation on the left; distant luminous golden-cyan silhouette of rebirth Parvati glowing on the high ridge — Part 2 hook."),
        ],
    },
}

def fmt_srt_time(s: float) -> str:
    ms = max(0, int(round(s * 1000)))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"

def fmt_ass_time(s: float) -> str:
    cs = max(0, int(round(s * 100)))
    return f"{cs // 360000}:{(cs // 6000) % 60:02d}:{(cs // 100) % 60:02d}.{cs % 100:02d}"

def highlight_chunk(words: list[str], ass_mode: bool = True) -> str:
    """Highlight at most 1 emotional keyword in #FFD166 gold (&H0066D1FF& in ASS BGR)."""
    if not ass_mode:
        return " ".join(words)
    highlighted = False
    out = []
    for w in words:
        clean = re.sub(r'[.,…!?"“”‘’—–:]', '', w).strip()
        if not highlighted and clean in HIGHLIGHT_WORDS:
            out.append(r"{\c&H0066D1FF&}" + w + r"{\c&H00F0F5FA&}")
            highlighted = True
        else:
            out.append(w)
    return " ".join(out)

def chunk_boundaries(boundaries: list[dict], chapter_offset_s: float, max_words: int = 5) -> list[dict]:
    """Group word boundaries into tight 3-6 word Telugu subtitle chunks."""
    chunks = []
    buf = []
    for b in boundaries:
        txt = b["text"].strip()
        if not txt:
            continue
        # If edge-tts returned SentenceBoundary, split it into proportional word chunks
        if b["type"] == "SentenceBoundary":
            ws = txt.split()
            dur = max(0.3, b["duration_s"])
            step = dur / max(1, len(ws))
            for i in range(0, len(ws), max_words):
                part = ws[i:i + max_words]
                t0 = chapter_offset_s + b["offset_s"] + i * step
                t1 = chapter_offset_s + b["offset_s"] + min(len(ws), i + max_words) * step
                chunks.append({"start": t0, "end": t1, "words": part})
        else:
            buf.append(b)
            # Flush on max_words or natural long pause / punctuation
            should_flush = (
                len(buf) >= max_words
                or txt.endswith((".", "?", "!", "…"))
                or (len(buf) >= 3 and txt.endswith((",", ";", ":")))
            )
            if should_flush:
                t0 = chapter_offset_s + buf[0]["offset_s"]
                t1 = chapter_offset_s + buf[-1]["offset_s"] + max(0.25, buf[-1]["duration_s"])
                chunks.append({"start": t0, "end": t1, "words": [x["text"].strip() for x in buf]})
                buf = []
    if buf:
        t0 = chapter_offset_s + buf[0]["offset_s"]
        t1 = chapter_offset_s + buf[-1]["offset_s"] + max(0.3, buf[-1]["duration_s"])
        chunks.append({"start": t0, "end": t1, "words": [x["text"].strip() for x in buf]})
    # Prevent micro-overlaps
    for i in range(len(chunks) - 1):
        if chunks[i]["end"] > chunks[i + 1]["start"] - 0.04:
            chunks[i]["end"] = max(chunks[i]["start"] + 0.18, chunks[i + 1]["start"] - 0.04)
    return chunks

def slice_wav(src: Path, dst: Path, start_s: float, dur_s: float):
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(src),
        "-ss", f"{start_s:.3f}", "-t", f"{dur_s:.3f}",
        "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(dst)
    ], check=True)

def main():
    manifest = json.loads((VO_DIR / "manifest.json").read_text(encoding="utf-8"))
    gap_s = manifest["gap_between_chapters_s"]

    all_shots = []
    all_chunks = []
    all_prompts = []
    shorts_bp = []
    all_cast = set()
    cursor = 0.0

    for ch in manifest["chapters"]:
        idx = ch["chapter"]
        plan = CHAPTER_PLANS[idx]
        ch_start = ch["start_s"]
        ch_dur = ch["duration_s"]
        # Add chapter silence tail into the last shot of the chapter except last
        effective_ch_dur = ch_dur + (gap_s if idx < 9 else 0.6)
        b_path = Path(ch["boundaries_json"])
        boundaries = json.loads(b_path.read_text(encoding="utf-8"))
        ch_chunks = chunk_boundaries(boundaries, ch_start, max_words=5)
        all_chunks.extend(ch_chunks)

        # Split chapter narration into len(plan["shots"]) contiguous shots
        n_shots = len(plan["shots"])
        local_bounds = [0.0]
        # Prefer splitting at nearest natural chunk end boundary
        chunk_ends = [c["end"] - ch_start for c in ch_chunks if 2.0 < (c["end"] - ch_start) < ch_dur - 2.0]
        for k in range(1, n_shots):
            target = ch_dur * (k / n_shots)
            if chunk_ends:
                best = min(chunk_ends, key=lambda x: abs(x - target))
                if best > local_bounds[-1] + 5.0 and best < ch_dur - 5.0:
                    local_bounds.append(round(best, 3))
                else:
                    local_bounds.append(round(target, 3))
            else:
                local_bounds.append(round(target, 3))
        local_bounds.append(round(effective_ch_dur, 3))

        src_wav = Path(ch["master_wav"])
        ch_shot_ids = []
        for s_idx, (cast, blocking, effects, sound, objective, prompt_detail) in enumerate(plan["shots"]):
            t0 = local_bounds[s_idx]
            t1 = local_bounds[s_idx + 1]
            dur = round(t1 - t0, 3)
            shot_id = f"C{idx:02d}_S{s_idx + 1:02d}"
            ch_shot_ids.append(shot_id)
            all_cast.update(cast)

            # Slice audio clip for this shot
            dst_wav = AUDIO_DIR / f"{shot_id}.wav"
            slice_wav(src_wav, dst_wav, t0, min(dur, ch_dur - t0))

            # Collect Telugu narration text inside this shot's time span
            abs_t0 = cursor
            abs_t1 = cursor + dur
            shot_words = []
            for c in ch_chunks:
                mid = 0.5 * (c["start"] + c["end"])
                if abs_t0 - 0.15 <= mid < abs_t1 + 0.15:
                    shot_words.extend(c["words"])
            narration = " ".join(shot_words)

            # Alternating slow push-in (1.0x -> 1.08x) / gentle pan
            if s_idx % 2 == 0:
                cam_from, cam_to = [960, 540, 1.00], [960, 520, 1.07]
            else:
                cam_from, cam_to = [940, 525, 1.06], [980, 535, 1.01]

            shot = {
                "scene_id": f"CH{idx:02d}",
                "shot_id": shot_id,
                "chapter": idx,
                "chapter_title_te": plan["title_te"],
                "chapter_title_en": plan["title_en"],
                "mood": plan["mood"],
                "center_hex": plan["center_hex"],
                "edge_hex": plan["edge_hex"],
                "bg_file": plan["bg"],
                "start": round(cursor, 3),
                "end": round(cursor + dur, 3),
                "duration": dur,
                "narration": narration,
                "dialogue": "",
                "characters": cast,
                "action": "hold" if s_idx == n_shots - 1 else "gesture",
                "expression": "calm" if idx in (1, 2, 8) else ("anger" if idx in (4, 7) else "grief"),
                "environment": "temple" if idx in (1, 2, 8) else ("forest" if idx == 3 else "ritual"),
                "camera": {
                    "angle": "wide" if len(cast) >= 3 else "medium",
                    "movement": "push" if s_idx % 2 == 0 else "pull",
                    "from": cam_from,
                    "to": cam_to,
                    "stop": 1.0,
                    "ease": "smooth",
                },
                "lighting": plan["lighting"],
                "palette": plan["palette"],
                "effects": effects,
                "sound": sound,
                "transition": "fade" if s_idx == n_shots - 1 else "cross_dissolve",
                "objective": objective,
                "blocking": blocking,
                "underlay": [{"file": plan["bg"], "at": [0, 0], "pivot": [0, 0], "depth": 0.25, "scale": 1.0}],
                "overlay": ([{"file": "props/yogagni.png", "at": [960, 770], "pivot": [170, 476], "depth": 1.0, "scale": 1.05}]
                            if idx == 6 and s_idx == 1 else []),
            }
            all_shots.append(shot)
            all_prompts.append({
                "shot_id": shot_id,
                "chapter": idx,
                "timecode": f"{cursor:.2f}s - {cursor + dur:.2f}s",
                "center_backlight": plan["center_hex"],
                "edge_vignette": plan["edge_hex"],
                "audio_bed_cue": plan["audio_cue"],
                "image_prompt": f"{MASTER_PREFIX} Chapter {idx} ({plan['title_en']}, {plan['mood']}). {prompt_detail} Center backlight {plan['center_hex']}, edge vignette {plan['edge_hex']}. 16:9 widescreen theatrical framing.",
                "i2v_motion_prompt": "Flat-plane 2D shadow-puppet motion only: subtle brass pin-joint pivots, gentle breathing sway, flickering oil-lamp screen backlight, slow parallax push-in 1.0x to 1.08x, drifting golden dust motes and embers, no 3D camera orbit.",
            })
            cursor += dur

        shorts_bp.append({
            "short_number": idx,
            "title_te": plan["title_te"],
            "title_en": plan["title_en"],
            "start_s": round(ch_start, 2),
            "end_s": round(ch_start + ch_dur, 2),
            "duration_s": round(ch_dur, 2),
            "format": "1080x1920 @ 30fps (vertical Short)",
            "subtitle_zone": "centered 65%-72% height, 3-6 words, 1 keyword in #FFD166",
            "shots": ch_shot_ids,
            "center_hex": plan["center_hex"],
            "edge_hex": plan["edge_hex"],
        })

    # Write chatgpt_skills story.json
    story_doc = {
        "title": "శివ–శక్తి భాగం 1 | సతీదేవి గాథ (Shiva-Shakti Part 1 | The Sati Saga)",
        "language": "te",
        "format": "landscape",
        "fps": 30,
        "codec": "h264",
        "style": "leather",
        "voice": True,
        "ambience": True,
        "edition": 2,
        "master_style_prefix": MASTER_PREFIX,
        "total_duration_s": round(cursor, 3),
        "shots": all_shots,
    }
    (PROJ / "story.json").write_text(json.dumps(story_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    # Lock all custom character identities via chatgpt_skills character_manager!
    locks = {}
    for cid in sorted(all_cast):
        cpath = PROJ / "characters" / f"{cid}.json"
        locks[cid] = cm.identity(PROJ, cpath)
    (PROJ / "identity.lock").write_text(json.dumps(locks, ensure_ascii=False, indent=2), encoding="utf-8")

    # Write SRT subtitles
    srt_lines = []
    for i, c in enumerate(all_chunks, 1):
        srt_lines.append(f"{i}\n{fmt_srt_time(c['start'])} --> {fmt_srt_time(c['end'])}\n{' '.join(c['words'])}\n")
    (FINAL_DIR / "captions.srt").write_text("\n".join(srt_lines), encoding="utf-8")

    # Write styled ASS subtitles (1920x1080 landscape, Nirmala UI Bold, #FFD166 keyword highlight)
    ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Nirmala UI,50,&H00F0F5FA,&H0066D1FF,&H00120B16,&H80000000,-1,0,0,0,100,100,0,0,1,3.5,2.0,2,120,120,68,1
Style: ChapterCard,Nirmala UI,56,&H0066D1FF,&H00FFFFFF,&H00120B16,&HA0000000,-1,0,0,0,100,100,1,0,1,4.0,3.0,8,100,100,82,1
Style: ChapterSub,Nirmala UI,32,&H00E8DCC8,&H00FFFFFF,&H00120B16,&H80000000,0,0,0,0,100,100,2,0,1,2.5,1.5,8,100,100,152,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ass_events = []
    # Chapter title cards (fade in/out over first 4.2s of each chapter)
    for ch in manifest["chapters"]:
        idx = ch["chapter"]
        plan = CHAPTER_PLANS[idx]
        t0 = fmt_ass_time(ch["start_s"] + 0.25)
        t1 = fmt_ass_time(ch["start_s"] + 4.8)
        ass_events.append(f"Dialogue: 2,{t0},{t1},ChapterCard,,0,0,0,,{{\\fad(500,700)}}{plan['title_te']}")
        ass_events.append(f"Dialogue: 2,{t0},{t1},ChapterSub,,0,0,0,,{{\\fad(500,700)}}{plan['title_en']}  •  {plan['mood']}")
    # Narration chunks
    for c in all_chunks:
        t0 = fmt_ass_time(c["start"])
        t1 = fmt_ass_time(c["end"])
        txt = highlight_chunk(c["words"], ass_mode=True)
        ass_events.append(f"Dialogue: 1,{t0},{t1},Default,,0,0,0,,{{\\fad(80,80)}}{txt}")

    (FINAL_DIR / "captions.ass").write_text(ass_header + "\n".join(ass_events) + "\n", encoding="utf-8")

    # Save master prompt sheet & vertical Shorts blueprint
    (PROMPTS_DIR / "tholu_bommalata_prompts.json").write_text(json.dumps(all_prompts, ensure_ascii=False, indent=2), encoding="utf-8")
    md_lines = [
        "# Tholu Bommalata Prompt Sheet — శివ–శక్తి భాగం 1 | సతీదేవి గాథ",
        "",
        "## Locked Master Style Prefix",
        f"> {MASTER_PREFIX}",
        "",
        "## Shot Prompts",
    ]
    for pr in all_prompts:
        md_lines.append(f"### {pr['shot_id']} ({pr['timecode']}) — Backlight `{pr['center_backlight']}` / `{pr['edge_vignette']}`")
        md_lines.append(f"- **Image Prompt:** {pr['image_prompt']}")
        md_lines.append(f"- **I2V Motion Prompt:** {pr['i2v_motion_prompt']}")
        md_lines.append(f"- **Audio Bed:** {pr['audio_bed_cue']}\n")
    (PROMPTS_DIR / "tholu_bommalata_prompts.md").write_text("\n".join(md_lines), encoding="utf-8")
    (PROJ / "shorts_blueprint.json").write_text(json.dumps(shorts_bp, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"[PROJECT] Built sati_saga/story.json with {len(all_shots)} shots ({cursor:.2f}s total)")
    print(f"[PROJECT] Locked {len(locks)} custom characters in sati_saga/identity.lock")
    print(f"[SUBS] Generated {len(all_chunks)} Telugu subtitle chunks -> captions.srt & captions.ass")

if __name__ == "__main__":
    main()
