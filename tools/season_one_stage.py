#!/usr/bin/env python3
"""Prepare a Season One episode for the Town Story Engine's real 3D renderer.

Creates a 70-second-ready clip folder with sentence-level staging and the closest
bundled classic Roblox cast already present in this repository.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUB = '''import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import plan_story
FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))
'''

CAST = {"kai": "remy", "steve": "jax", "mira": "nora"}
POSITIONS = {"kai": [-4.2, 0.0, 0], "steve": [0.0, 0.0, 0], "mira": [4.2, 0.0, 0]}

def choose_set(line):
    s = line.lower()
    if any(w in s for w in ("bedroom", "bed ", "wall", "door", "under his bed", "phone", "home")):
        return "bedroom"
    if any(w in s for w in ("school", "classroom", "class ", "bell", "locker", "teacher")):
        return "school_hall_night" if any(w in s for w in ("midnight", "dark", "abandoned", "after school")) else "school_hall"
    if any(w in s for w in ("town square", "town", "clock", "street", "road", "outside")):
        return "park"
    if any(w in s for w in ("arcade", "server", "screen", "admin", "game", "player", "copy", "computer")):
        return "baseplate_night"
    return "bedroom"

def clean_script(source):
    raw = source.read_text(encoding="utf-8").strip()
    lines = raw.splitlines()
    if lines and lines[0].strip().isupper() and len(lines[0].split()) <= 8:
        lines = lines[1:]
    return re.sub(r"\s+", " ", " ".join(lines)).strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--clip", required=True)
    a = ap.parse_args()
    source = (ROOT / a.source).resolve()
    clip = ROOT / "bounce" / "clips" / a.clip
    clip.mkdir(parents=True, exist_ok=True)
    (clip / "audio").mkdir(exist_ok=True)
    text = clean_script(source)
    if not text:
        raise SystemExit("Episode script is empty after removing its title.")
    (clip / "script.txt").write_text(text + "\n", encoding="utf-8")
    sentences = [s.strip() for s in re.findall(r"[^.!?]+[.!?]+|[^.!?]+$", text) if s.strip()]
    beats = []
    for i, sentence in enumerate(sentences):
        set_name = choose_set(sentence)
        beat = {
            "text": sentence,
            "set": set_name,
            "place": POSITIONS,
            "life": [0, 0] if set_name in ("bedroom", "baseplate_night", "school_hall_night") else [4, 2],
        }
        words = sentence.lower()
        actions = []
        if i == 0:
            # A clear, moving first-second hook: Kai recoils from the first supernatural reveal.
            actions.append({"who": "kai", "do": "backwards", "dist": 3.2, "dur": 0.9, "at": "w0"})
            actions.append({"who": "mira", "do": "shock", "at": "w0"})
        else:
            if any(w in words for w in ("runs", "run ", "races", "race ", "chase", "rushes", "sprints")):
                actions.append({"who": "kai", "do": "run", "to": [1.5, 0.0], "at": "w0"})
            if any(w in words for w in ("falls", "fell", "tumbles", "dropped")):
                actions.append({"who": "kai", "do": "fall", "face": "fear", "at": "w0"})
            if any(w in words for w in ("whispers", "whispered", "screams", "shouts", "appears", "reveals", "turns")):
                focus = "mira" if "mira" in words else ("steve" if "steve" in words else "kai")
                actions.append({"who": focus, "do": "shock", "at": "w0"})
            if any(w in words for w in ("looks", "stares", "notices", "hears", "watches")):
                focus = "mira" if "mira" in words else ("steve" if "steve" in words else "kai")
                actions.append({"who": focus, "do": "look", "turn": 35, "at": "w0"})
        if actions:
            beat["do"] = actions
        beats.append(beat)
    if not beats:
        raise SystemExit("No usable story beats were found.")
    (clip / "plan.json").write_text(json.dumps({"cast": CAST, "beats": beats}, indent=2), encoding="utf-8")
    (clip / "story.py").write_text(STUB, encoding="utf-8")
    print(f"Prepared {a.clip}: {len(beats)} staged beats, cast={CAST}")

if __name__ == "__main__":
    main()
