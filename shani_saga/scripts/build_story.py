"""Build story.json, identity.lock, and character JSON cards for Shani Saga
using the Epic Mythology Animation Studio V2 schema.
Exact timing synced to shani_saga/audio/voice.mp3 (389.49s, Telugu narration).
NO subtitles are generated or burned into the final video.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHARS_DIR = ROOT / "characters"
CHARS_DIR.mkdir(parents=True, exist_ok=True)

CAST = {
    "shani": {
        "id": "shani",
        "name": "Lord Shani (Shanaishchara)",
        "role": "God of Karma and Justice",
        "skin": "3b3d5c",
        "palette": {"metal": "c99b44", "cloth": "1e2547", "sash": "4b2c5e", "hair": "151324", "accent": "e9c46a"},
        "motif": "ringed_saturn_disc",
        "weapon": "iron_danda",
    },
    "shani_boy": {
        "id": "shani_boy",
        "name": "Young Shani",
        "role": "Rejected child of Surya and Chhaya",
        "skin": "353652",
        "palette": {"metal": "b9924b", "cloth": "272a4a", "sash": "51335f", "hair": "141122", "accent": "f0cf7d"},
        "motif": "crescent_dot",
        "weapon": None,
    },
    "surya": {
        "id": "surya",
        "name": "Lord Surya",
        "role": "Sun God riding the seven-horse golden chariot",
        "skin": "e89447",
        "palette": {"metal": "f5c14d", "cloth": "b83924", "sash": "f29b2e", "hair": "2c1512", "accent": "fff1a8"},
        "motif": "twenty_four_ray_sun",
        "weapon": "lotus_scepter",
    },
    "sanjna": {
        "id": "sanjna",
        "name": "Devi Sanjna",
        "role": "Daughter of Vishwakarma and consort of Surya",
        "skin": "d89668",
        "palette": {"metal": "e9aa46", "cloth": "b93b30", "sash": "e5a13d", "hair": "1e131e", "accent": "fff0a6"},
        "motif": "sun_lotus",
        "weapon": None,
    },
    "chhaya": {
        "id": "chhaya",
        "name": "Devi Chhaya",
        "role": "Living shadow born from Sanjna",
        "skin": "5c5070",
        "palette": {"metal": "b69a74", "cloth": "3d2c54", "sash": "6e487a", "hair": "16101f", "accent": "c9a7eb"},
        "motif": "eclipse_rim",
        "weapon": None,
    },
    "yama": {
        "id": "yama",
        "name": "Yamadharmaraja",
        "role": "Lord of Dharma and son of Surya & Sanjna",
        "skin": "4b6359",
        "palette": {"metal": "e0a742", "cloth": "7d1f26", "sash": "c4462d", "hair": "16121b", "accent": "ffd166"},
        "motif": "horned_crown",
        "weapon": "kala_danda",
    },
    "shiva": {
        "id": "shiva",
        "name": "Lord Shiva (Parameshwara)",
        "role": "Bestower of Shani's boon of impartial justice",
        "skin": "6b8ca8",
        "palette": {"metal": "e6b355", "cloth": "b66a2e", "sash": "2a4e73", "hair": "1c1828", "accent": "e8f3ff"},
        "motif": "crescent_moon_jata",
        "weapon": "trishula",
    },
    "vishwakarma": {
        "id": "vishwakarma",
        "name": "Vishwakarma",
        "role": "Divine architect who tempered Surya's radiance",
        "skin": "cb8d5f",
        "palette": {"metal": "efb952", "cloth": "b36829", "sash": "e4c078", "hair": "e8dfd0", "accent": "fff2b8"},
        "motif": "golden_wheel",
        "weapon": "chisel",
    },
    "ravana": {
        "id": "ravana",
        "name": "Ravana",
        "role": "Ten-headed king of Lanka who feared Shani's gaze",
        "skin": "6e4a44",
        "palette": {"metal": "dfb048", "cloth": "781d25", "sash": "b83924", "hair": "191119", "accent": "ff8a5b"},
        "motif": "ten_crowns",
        "weapon": "chandrahas",
    },
    "hanuman": {
        "id": "hanuman",
        "name": "Lord Hanuman",
        "role": "Mighty Vanara devotee of Rama",
        "skin": "d96832",
        "palette": {"metal": "f2be49", "cloth": "a8261e", "sash": "f4a938", "hair": "7c2f17", "accent": "fff0a6"},
        "motif": "curling_tail",
        "weapon": "gada",
    },
    "vikramaditya": {
        "id": "vikramaditya",
        "name": "King Vikramaditya",
        "role": "Renowned ruler of Ujjain tested by Shani",
        "skin": "c48155",
        "palette": {"metal": "ebb44a", "cloth": "7c2130", "sash": "d16230", "hair": "1d131d", "accent": "ffe399"},
        "motif": "royal_sun_crest",
        "weapon": "talwar",
    },
    "princess": {
        "id": "princess",
        "name": "Princess",
        "role": "Enchanted by Vikramaditya's midnight song",
        "skin": "d79c73",
        "palette": {"metal": "ecc057", "cloth": "246e68", "sash": "c84654", "hair": "1b121c", "accent": "ffecb3"},
        "motif": "lotus_veil",
        "weapon": None,
    },
    "shani_wife": {
        "id": "shani_wife",
        "name": "Shani's Consort",
        "role": "Spoke the fateful gaze curse in righteous anger",
        "skin": "c88a68",
        "palette": {"metal": "e8b44c", "cloth": "7a2256", "sash": "286b72", "hair": "17111e", "accent": "ffe8a3"},
        "motif": "diya_flame",
        "weapon": None,
    },
    "devotee": {
        "id": "devotee",
        "name": "Devotee",
        "role": "Worshippers offering sesame oil on Saturday",
        "skin": "bd7d54",
        "palette": {"metal": "dfad4d", "cloth": "a8562b", "sash": "d98c38", "hair": "1d141b", "accent": "ffe79e"},
        "motif": "namaskar",
        "weapon": None,
    },
    "stranger": {
        "id": "stranger",
        "name": "Mysterious Horse Trader",
        "role": "Stranger who brought the ill-fated black steed",
        "skin": "5f4e59",
        "palette": {"metal": "9e8d75", "cloth": "243545", "sash": "4d3257", "hair": "15101a", "accent": "b39ddb"},
        "motif": "hooded_cloak",
        "weapon": None,
    },
    "guard": {
        "id": "guard",
        "name": "Royal Guard",
        "role": "City guard who arrests Vikramaditya",
        "skin": "8c5c45",
        "palette": {"metal": "d4a448", "cloth": "5e2a2c", "sash": "99432d", "hair": "1b1318", "accent": "f0ce7a"},
        "motif": "spear",
        "weapon": "spear",
    },
    "astronomer": {
        "id": "astronomer",
        "name": "Ancient Indian Astronomer",
        "role": "Observed Saturn's slow 29.5-year orbit",
        "skin": "b67d57",
        "palette": {"metal": "e6b554", "cloth": "a6672b", "sash": "e3d0a8", "hair": "e4dccf", "accent": "fff2bc"},
        "motif": "armillary",
        "weapon": None,
    },
}

SHOT_SPECS = [
    # (shot_id, scene_id, act, start, end, bg, palette, lighting, chars, action, objective)
    ("S01", "A1", 1, 0.00, 10.30, "bg_shani_shrine.jpg", "indigo_gold", "twilight", ["devotee"], "worship_oil", "Devotees pour sesame oil on Shani's black stone idol and light lamps"),
    ("S02", "A1", 1, 10.30, 23.25, "bg_shani_shrine.jpg", "indigo_amber", "ritual", ["shani", "devotee"], "reveal_shani", "People avert eyes and step back as Lord Shani's silhouette reveals"),
    ("S03", "A1", 1, 23.25, 35.70, "bg_celestial_court.jpg", "crimson_gold", "storm", ["shani", "ravana"], "fear_gaze", "Kings tremble and ten-headed Ravana recoils before Shani's gaze"),
    ("S04", "A1", 1, 35.70, 48.50, "bg_shani_shrine.jpg", "plum_moon", "dusk", ["shani", "shani_boy"], "dissolve_child", "Terrifying deity dissolves into the lonely child his father rejected"),

    ("S05", "A2", 2, 48.50, 60.00, "bg_solar_sky.jpg", "solar_gold", "sunrise", ["surya"], "chariot_ride", "Lord Surya rides his golden chariot pulled by seven galloping horses"),
    ("S06", "A2", 2, 60.00, 74.65, "bg_solar_sky.jpg", "solar_amber", "glare", ["surya", "sanjna"], "heat_shield", "Sanjna shields her burning eyes from Surya's intense solar radiance"),
    ("S07", "A2", 2, 74.65, 88.05, "bg_solar_sky.jpg", "gold_violet", "glare", ["sanjna", "chhaya"], "shadow_split", "Sanjna brings her own shadow to life as her twin Chhaya Devi"),
    ("S08", "A2", 2, 88.05, 107.65, "bg_palace_sun.jpg", "amber_plum", "dawn2", ["sanjna", "chhaya", "surya"], "handoff_depart", "Sanjna entrusts children to Chhaya and departs unseen by Surya"),

    ("S09", "A3", 3, 107.65, 119.10, "bg_solar_sky.jpg", "scorch_gold", "noon", ["chhaya"], "chhaya_penance", "Chhaya performs fierce penance in blazing sun without shade or water"),
    ("S10", "A3", 3, 119.10, 134.00, "bg_palace_sun.jpg", "amber_shadow", "dusk", ["chhaya", "shani_boy", "surya"], "birth_reject", "Dark-as-amavasya baby Shani is born and rejected by Lord Surya"),
    ("S11", "A3", 3, 134.00, 143.55, "bg_palace_sun.jpg", "amber_plum", "dusk", ["chhaya", "shani_boy", "yama"], "partial_love", "Chhaya favors her own children while turning cold toward Yama"),
    ("S12", "A3", 3, 143.55, 152.50, "bg_palace_sun.jpg", "crimson_ember", "storm", ["yama", "chhaya"], "yama_curse", "Angry Yama raises his foot and Chhaya casts a crimson curse bolt"),

    ("S13", "A4", 4, 152.50, 163.45, "bg_palace_sun.jpg", "gold_violet", "drama", ["yama", "surya", "chhaya"], "truth_revealed", "Yama weeps to Surya who confronts Chhaya and uncovers the truth"),
    ("S14", "A4", 4, 163.45, 168.55, "bg_forest_sanctum.jpg", "emerald_gold", "dawn_mist", ["surya", "sanjna"], "mare_forest", "Surya finds Sanjna disguised as a golden mare in the sacred forest"),
    ("S15", "A4", 4, 168.55, 182.50, "bg_cosmic_forge.jpg", "forge_gold", "fire", ["vishwakarma", "surya"], "forge_weapons", "Vishwakarma trims Surya's heat forging Sudarshana Chakra, Trishula, Vel"),
    ("S16", "A4", 4, 182.50, 193.95, "bg_palace_sun.jpg", "warm_split", "dusk", ["surya", "sanjna", "yama", "shani_boy"], "reunion_lonely", "Surya and family reunite warmly while young Shani stands alone in shadow"),

    ("S17", "A5", 5, 193.95, 202.60, "bg_kashi_ghats.jpg", "indigo_gold", "night", ["shani_boy"], "kashi_tapasya", "Young Shani walks to Kashi and meditates through years of cycles"),
    ("S18", "A5", 5, 202.60, 218.80, "bg_kashi_ghats.jpg", "cyan_gold", "divine", ["shiva", "shani"], "shiva_boon", "Lord Shiva manifests bestowing the golden Scales of Justice upon Shani"),
    ("S19", "A5", 5, 218.80, 227.40, "bg_kashi_ghats.jpg", "gold_indigo", "dawn2", ["shani", "devotee"], "lord_justice", "Shani rises as impartial Karma-phala Nyayadhisha balancing all souls"),
    ("S20", "A5", 5, 227.40, 240.40, "bg_navagraha_cosmos.jpg", "cosmic_indigo", "starlight", ["shani"], "crow_cosmos", "Shanaishchara rides his black crow slowly among the nine Navagrahas"),

    ("S21", "A6", 6, 240.40, 257.00, "bg_chamber_night.jpg", "teal_amber", "lamp", ["shani", "shani_wife"], "wife_curse", "Meditating Shani ignores his waiting wife who raises her arm in curse"),
    ("S22", "A6", 6, 257.00, 263.00, "bg_ram_setu.jpg", "sunset_crimson", "heroic", ["hanuman", "shani"], "tail_wrap", "Mighty Hanuman wraps his curling tail tightly around Shani"),
    ("S23", "A6", 6, 263.00, 271.20, "bg_ram_setu.jpg", "ember_storm", "action", ["hanuman", "shani"], "boulder_slam", "Hanuman leaps across Ram Setu dragging Shani over jagged boulders"),
    ("S24", "A6", 6, 271.20, 289.40, "bg_ram_setu.jpg", "gold_amber", "warm", ["hanuman", "shani", "devotee"], "oil_vow", "Hanuman soothes Shani with oil; Shani vows to spare Hanuman devotees"),

    ("S25", "A7", 7, 289.40, 309.85, "bg_ujjain_court.jpg", "royal_crimson", "dusk", ["vikramaditya", "shani"], "court_pride", "Proud Vikramaditya mocks Shani in court under Shani's cold gaze"),
    ("S26", "A7", 7, 309.85, 320.50, "bg_desert_hills.jpg", "moon_indigo", "night", ["stranger", "vikramaditya"], "horse_vanish", "Wild black horse bolts across moonlit hills and vanishes in smoke"),
    ("S27", "A7", 7, 320.50, 328.75, "bg_ujjain_court.jpg", "shadow_amber", "lamp", ["vikramaditya", "guard"], "necklace_arrest", "Priceless necklace disappears; guards seize shocked King Vikramaditya"),
    ("S28", "A7", 7, 328.75, 338.05, "bg_ujjain_night.jpg", "somber_indigo", "dusk", ["vikramaditya"], "oil_press", "Humbled king turns the oil-press wheel for seven and a half long years"),
    ("S29", "A7", 7, 338.05, 349.40, "bg_ujjain_night.jpg", "lamp_gold", "night", ["vikramaditya", "princess"], "lamps_ignite", "Midnight song ignites oil lamps across Ujjain as the princess listens"),
    ("S30", "A7", 7, 349.40, 365.50, "bg_ujjain_court.jpg", "divine_gold", "sunrise", ["shani", "vikramaditya"], "boon_restore", "Selfless king prays for others; moved Shani restores crown and kingdom"),

    ("S31", "A8", 8, 365.50, 380.70, "bg_navagraha_cosmos.jpg", "cosmic_gold", "starlight", [], "saturn_orbit", "Golden-ringed Saturn glides slowly along its 29.5-year solar orbit"),
    ("S32", "A8", 8, 380.70, 389.49, "bg_navagraha_cosmos.jpg", "cosmic_amber", "starlight", ["astronomer"], "astronomers_end", "Ancient Indian astronomers gaze up at gleaming Saturn in quiet awe"),
]


def main():
    locks = {}
    for cid, meta in CAST.items():
        p = CHARS_DIR / f"{cid}.json"
        blob = json.dumps(meta, ensure_ascii=False, indent=2)
        p.write_text(blob, encoding="utf-8")
        locks[cid] = hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]

    (ROOT / "identity.lock").write_text(json.dumps(locks, indent=2), encoding="utf-8")

    shots = []
    for sid, sc_id, act, t0, t1, bg, pal, light, chars, action, obj in SHOT_SPECS:
        shots.append({
            "scene_id": sc_id,
            "shot_id": sid,
            "act": act,
            "start": round(t0, 2),
            "end": round(t1, 2),
            "duration": round(t1 - t0, 2),
            "bg_file": bg,
            "palette": pal,
            "lighting": light,
            "characters": chars,
            "action": action,
            "objective": obj,
            "subtitles": False,
            "transition": "fade" if sid in ("S04", "S08", "S16", "S20", "S24", "S30", "S32") else "cut",
            "audio_cue": (
                "bell" if sid in ("S01", "S24") else
                "thunder" if sid in ("S03", "S12", "S18") else
                "energy" if sid in ("S07", "S15", "S30") else
                "wind" if sid in ("S17", "S20", "S26", "S31") else
                "none"
            ),
        })

    story = {
        "title": "The Story of Lord Shani (Shanaishchara)",
        "language": "te",
        "format": "landscape",
        "width": 1920,
        "height": 1080,
        "fps": 24,
        "codec": "h264",
        "style": "leather",
        "edition": 2,
        "subtitles": False,
        "audio_voice": "audio/voice.mp3",
        "total_duration": 389.49,
        "shots": shots,
    }
    (ROOT / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Built story.json ({len(shots)} shots, {shots[-1]['end']}s) and {len(CAST)} character cards.")


if __name__ == "__main__":
    main()
