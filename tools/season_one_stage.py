#!/usr/bin/env python3
"""Story-aware staging for BLOXORA Season One.

Each narration sentence becomes a beat, but actions are chosen from the actual story event.
The engine's automatic coverage then cuts every <=2.2s; explicit actions are timed to words.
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

CAST = {"kai": "kai", "steve": "jax", "mira": "mia",
        "shadow_kai": "kai", "copy_steve": "jax",
        "copy_kai": "kai", "copy_mira": "mia"}

def clean_script(source):
    raw = source.read_text(encoding="utf-8").strip()
    lines = raw.splitlines()
    if lines and lines[0].strip().isupper() and len(lines[0].split()) <= 8:
        lines = lines[1:]
    return re.sub(r"\s+", " ", " ".join(lines)).strip()

def choose_set(line):
    s = line.lower()
    if any(w in s for w in ("bedroom", "bed ", "under his bed", "wall", "door", "hallway", "window", "room")):
        return "bedroom"
    if any(w in s for w in ("school", "classroom", "class ", "bell", "locker")):
        return "school_hall_night" if any(w in s for w in ("dark", "after school", "exactly 13:13")) else "school_hall"
    if any(w in s for w in ("town square", "town", "clock", "street", "road", "outside", "rain")):
        return "park"
    if any(w in s for w in ("arcade", "server", "screen", "admin", "game", "player", "copy", "computer", "photograph", "camera")):
        return "baseplate_night"
    return "bedroom"

def actors_for(sentence):
    s = sentence.lower()
    if "friends" in s or "everyone" in s or "they " in s or "three friends" in s:
        return ["kai", "steve", "mira"]
    names = [n for n in ("kai", "steve", "mira") if n in s]
    return names or ["kai", "steve", "mira"]

def base_positions(names):
    slots = {"kai": [-3.2, -0.2, 12], "steve": [0.0, 1.0, 0], "mira": [3.2, -0.2, -12],
             "shadow_kai": [0.0, -3.5, 180], "copy_steve": [3.0, -2.5, 180],
             "copy_kai": [-3.0, -2.5, 180], "copy_mira": [0.0, -3.5, 180]}
    return {n: slots[n] for n in names}

def action(who, verb, at="w0", **kw):
    return {"who": who, "do": verb, "at": at, **kw}

def story_actions(ep, s, names):
    t = s.lower()
    out = []
    def add(who, verb, at="w0", **kw):
        if who not in [x["who"] for x in out]:
            out.append(action(who, verb, at, **kw))
        else:
            out.append(action(who, verb, at, **kw))

    # Core physical beats: movement, interaction, reaction and consequence.
    if any(x in t for x in ("appears", "opens", "flashes", "ticks", "knocks", "starts scratching", "lights up")):
        add("kai", "backwards", dist=1.8, dur=0.65)
        add("mira", "shock", at="w1")
        add("steve", "turn", at="w2", yaw=35)
    if any(x in t for x in ("arrive", "race", "runs", "run ", "chase", "escape", "rush", "jump through")):
        add("kai", "run", at="w0", to=[1.0, -1.0])
        add("steve", "run", at="w1", to=[-1.5, -1.0])
        add("mira", "run", at="w2", to=[3.0, -1.5])
    if any(x in t for x in ("touches", "grabs", "pulls", "reaches", "turns it", "throws", "smashes", "slams")):
        focus = "mira" if "mira" in t else ("steve" if "steve" in t else "kai")
        add(focus, "walk", at="w0", to=[0.0, -2.8])
        add(focus, "point", at="w2", xy=[0.0, -3.5], face="determined")
        add(focus, "look", at="w4", turn=22, nod=12)
    if any(x in t for x in ("whisper", "voice", "hears", "tapping", "counting down", "screams")):
        add("kai", "shock", at="w0")
        add("steve", "look", at="w1", turn=55)
        add("mira", "look", at="w2", turn=-55)
    if any(x in t for x in ("finds", "notices", "sees", "spots", "discovers", "message")):
        focus = "mira" if "mira" in t else ("steve" if "steve" in t else "kai")
        add(focus, "point", at="w1", xy=[0.0, -3.0], face="shock")
        add("kai" if focus != "kai" else "steve", "look", at="w2", turn=28)
    if any(x in t for x in ("falls", "fell", "tumbles", "drops out")):
        add("steve" if "steve" in t else "kai", "fall", at="w2", face="fear")
    if any(x in t for x in ("freezes", "frozen", "stops time", "stands still")):
        for n in names:
            if n in ("steve", "mira"):
                add(n, "pose", at="w0", pose={"torso.pitch": -8, "head.nod": 4}, face="shock")
    if any(x in t for x in ("turn", "turns", "look", "looks", "stares", "points")):
        focus = "mira" if "mira" in t else ("steve" if "steve" in t else "kai")
        add(focus, "look", at="w0", turn=38)
    if any(x in t for x in ("asks", "says", "tells", "whispers")):
        focus = "mira" if "mira" in t else ("steve" if "steve" in t else "kai")
        add(focus, "wave", at="w1", side="r", face="worried")
    if not out:
        focus = "mira" if "mira" in t else ("steve" if "steve" in t else "kai")
        add(focus, "look", at="w0", turn=18, nod=8)
        add(focus, "face", at="w1", face="worried" if ep in ("01", "03", "04", "05") else "confused")
    return out

def story_props(s):
    t = s.lower()
    props = []
    if "door" in t:
        props.append({"prop": "red_door", "name": "red door", "pos": [0.0, -4.5, 0.0], "yaw": 0,
                      "scale": 1.0})
    if "camera" in t or "photo" in t or "photograph" in t:
        props.append({"prop": "camera", "name": "camera", "pos": [0.8, -1.0, 0.0]})
    if "throws the silver key" in t:
        props.append({"prop": "golden_key", "name": "silver key", "pos": [3.0, -1.0, 0.0],
                      "scale": 0.55, "path": [["w0", 3.0, -1.0, 0], ["w5", -5.0, -6.0, 0]]})
    return props

def story_sound_and_fx(s):
    t = s.lower()
    events = []
    def sound(name, at="w0", gain=0.55):
        events.append({"do": "sfx", "name": name, "at": at, "gain": gain})
    def fx(kind, at="w0", **params):
        events.append({"do": "fx", "kind": kind, "at": at, **params})

    # Sound IDs below are already used by the renderer; no invented audio filenames.
    if any(w in t for w in ("door slams", "slams shut", "crashes", "smashes", "hits the floor")):
        sound("thud", "w1", 0.85)
        fx("impact", "w1", pos=[0.0, -4.0, 0.2], radius=1.8, n=8)
        fx("dust", "w1", pos=[0.0, -4.0, 0.0], n=8, spread=1.5, size=0.5)
    elif any(w in t for w in ("knocks", "knocking", "scratching", "tapping")):
        sound("hit_soft_light", "w1", 0.45)
        fx("impact", "w1", pos=[0.0, -4.0, 1.0], radius=0.8, n=4)
    if any(w in t for w in ("opens the door", "door opens", "door swings", "opens slowly")):
        sound("whoosh", "w1", 0.45)
        fx("dust", "w2", pos=[0.0, -4.0, 0.0], n=5, spread=1.0, size=0.35)
    if any(w in t for w in ("key", "keyhole")):
        sound("sparkle", "w1", 0.45)
        fx("sparkle", "w1", pos=[0.0, -2.5, 2.0], n=4, area=0.8, size=0.8)
    if any(w in t for w in ("camera flashes", "takes a photo", "mira grabs the camera")):
        sound("ui_toggle", "w1", 0.65)
        fx("flash", "w1", color="#ffffff", half=1.5, peak=0.55, frames=5)
    if any(w in t for w in ("appears", "materializes", "shadowy version", "copycat", "fake steve")):
        sound("ui_pop", "w1", 0.65)
        fx("flash", "w1", color="#ef4444", half=2.0, peak=0.32, frames=6)
        fx("sparkle", "w1", pos=[0.0, -3.0, 2.5], n=5, area=1.2)
    if any(w in t for w in ("runs", "races", "chases", "escapes", "rushes")):
        sound("whoosh", "w1", 0.4)
    if any(w in t for w in ("falls", "fell", "tumbles", "drops out")):
        sound("thud", "w2", 0.8)
        fx("impact", "w2", pos=[0.0, -1.0, 0.2], radius=1.4, n=7)
        fx("dust", "w2", pos=[0.0, -1.0, 0.0], n=7, spread=1.3, size=0.45)
    if any(w in t for w in ("screams", "jumpscare", "jumps out", "lunges")):
        sound("punch_light", "w1", 0.75)
        fx("flash", "w1", color="#ef4444", half=2.0, peak=0.48, frames=5)
    return events


def story_look(set_name, sentence):
    t = sentence.lower()
    if set_name == "school_hall":
        return "hall_night" if any(w in t for w in ("dark", "shadow", "midnight", "after hours", "flicker")) else "hall"
    if set_name in ("bedroom", "baseplate_night"):
        return "night" if any(w in t for w in ("shadow", "dark", "midnight", "horror", "screams", "glowing")) else ("room" if set_name == "bedroom" else "night")
    return None


def story_signs(s):
    t = s.lower()
    if "one minute left" in t:
        return [{"text": "ONE MINUTE LEFT", "pos": [0, -2, 7], "show": "w0", "color": "#38bdf8", "size": 1.0}]
    if "13:13" in t:
        return [{"text": "13:13", "pos": [0, -2, 6], "show": "w0", "color": "#38bdf8", "size": 1.25}]
    if "player one is still inside" in t:
        return [{"text": "PLAYER ONE IS STILL INSIDE", "pos": [0, -2, 7], "show": "w0", "color": "#60a5fa", "size": 0.9}]
    if "player four has joined" in t:
        return [{"text": "PLAYER FOUR HAS JOINED", "pos": [0, -2, 7], "show": "w0", "color": "#60a5fa", "size": 0.9}]
    if "admin" in t or "online in your room" in t:
        return [{"text": "ADMIN  •  ONLINE", "pos": [0, -2, 7], "show": "w0", "color": "#ef4444", "size": 1.0}]
    return []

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
    ep_match = re.search(r"season1_(\d{2})_", a.clip)
    ep = ep_match.group(1) if ep_match else "01"
    sentences = [s.strip() for s in re.findall(r"[^.!?]+[.!?]+|[^.!?]+$", text) if s.strip()]
    beats = []
    for sentence in sentences:
        set_name = choose_set(sentence)
        names = actors_for(sentence)
        if ep == "01" and "shadowy version" in sentence.lower():
            names = ["kai", "shadow_kai"]
        if ep == "03" and any(x in sentence.lower() for x in ("second steve", "copycat", "fake steve")):
            names = ["kai", "steve", "mira", "copy_steve"]
        if ep == "04" and "three figures" in sentence.lower():
            names = ["kai", "steve", "mira", "copy_kai", "copy_steve", "copy_mira"]
        if ep == "04" and "copy of kai" in sentence.lower():
            names = ["kai", "copy_kai"]
        beat = {
            "text": sentence,
            "set": set_name,
            "place": base_positions(names),
            "life": [0, 0] if set_name in ("bedroom", "baseplate_night", "school_hall_night") else [3, 1],
            "do": story_actions(ep, sentence, names),
        }
        beat["do"].extend(story_sound_and_fx(sentence))
        beat["look"] = story_look(set_name, sentence)
        beat["props"] = story_props(sentence)
        beat["signs"] = story_signs(sentence)
        low = sentence.lower()
        if "finds a small silver key" in low or "keyhole" in low:
            beat["do"].append(action("kai", "hold", at="w1", item="golden_key"))
        if "key is resting there" in low or "steve looks at his palm" in low:
            beat["do"].append(action("steve", "hold", at="w1", item="golden_key"))
        if "camera flashes" in low and "mira" in names:
            beat["do"].append(action("mira", "photo", at="w1", item="camera"))
        if "mira grabs the camera" in low:
            beat["do"].append(action("mira", "photo", at="w1", item="camera", target="copy_steve"))
        if "phone lights up" in low or "phone screen" in low:
            beat["do"].append(action("kai", "hold", at="w1", item="phone"))
        if ep == "01" and "shadowy version" in sentence.lower():
            beat["do"].append(action("shadow_kai", "point", at="w1", xy=[-3.2, -0.2], face="angry"))
            beat["do"].append(action("kai", "backwards", at="w2", dist=1.5, dur=0.55))
        if ep == "03" and "second steve" in sentence.lower():
            beat["do"].append(action("copy_steve", "shock", at="w1"))
            beat["do"].append(action("steve", "backwards", at="w2", dist=1.5, dur=0.6))
        if ep == "04" and "three figures" in sentence.lower():
            for n in ("copy_kai", "copy_steve", "copy_mira"):
                beat["do"].append(action(n, "pose", at="w1", pose={"rarm.swing": 35}, face="neutral"))
        if ep == "05" and "jump through" in sentence.lower():
            for n in ("kai", "steve", "mira"):
                if n in names:
                    beat["do"].append(action(n, "jump", at="w2", dx=0.0, dy=-1.5, height=2.0))
        beats.append(beat)
    if not beats:
        raise SystemExit("No usable story beats were found.")
    (clip / "plan.json").write_text(json.dumps({"cast": CAST, "beats": beats}, indent=2), encoding="utf-8")
    (clip / "story.py").write_text(STUB, encoding="utf-8")
    print(f"Prepared {a.clip}: {len(beats)} story-staged beats, cast={CAST}")
if __name__ == "__main__":
    main()
