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


def story_shots(sentence, names):
    """Director coverage: focus on the action and cut to the reacting character."""
    t = sentence.lower()
    shots = []
    def add(at, who, size="medium", height="chest", az=18, follow=False):
        shots.append({"at": at, "on": who, "size": size, "height": height, "az": az, "follow": follow})
    if any(x in t for x in ("calls steve", "calls steve and mira", "calls his friends")):
        add("w0", "kai", "close", "chest", 12)
        if "steve" in t: add("w3", "steve", "close", "chest", -18)
        if "mira" in t: add("w6", "mira", "close", "chest", 22)
    elif any(x in t for x in ("runs", "run ", "chase", "escape", "rush", "arrive", "race")):
        add("w0", "kai", "wide", "ground", 48, True)
        add("w3", "steve" if "steve" in names else "kai", "medium", "chest", -35, True)
    elif any(x in t for x in ("whisper", "voice", "knock", "tapping", "scratching", "screams")):
        add("w0", "kai", "close", "chest", -15)
        add("w2", "mira" if "mira" in names else "steve", "close", "chest", 25)
        add("w4", "kai", "wide", "high", 55)
    else:
        focus = "mira" if "mira" in t else ("steve" if "steve" in t else "kai")
        add("w0", focus, "medium", "chest", 18)
        add("w3", focus, "close", "chest", -24)
    return shots

def add_physical_actions(sentence, names, actions):
    """Add explicit physical beats instead of leaving named events to generic idle motion."""
    t = sentence.lower()
    present = set(names)
    def add(who, verb, at="w0", **kw):
        if who in present: actions.append(action(who, verb, at, **kw))
    if any(x in t for x in ("calls steve", "calls steve and mira", "calls his friends")):
        add("kai", "hold", "w0", item="phone")
        add("kai", "look", "w1", turn=12, nod=5)
        add("steve", "hold", "w0", item="phone")
        add("steve", "look", "w1", turn=20)
        add("mira", "hold", "w0", item="phone")
        add("mira", "look", "w1", turn=-18)
    if "arrive" in t or "arrives" in t:
        add("steve", "run", "w0", to=[0.5, -1.8])
        add("mira", "run", "w1", to=[2.0, -1.5])
        add("kai", "turn", "w2", yaw=35)
    if any(x in t for x in ("knocks", "knock", "tapping", "scratching")):
        add("kai", "shock", "w0", face="fear")
        add("steve", "look", "w1", turn=45)
        add("mira", "look", "w2", turn=-45)
    if "touches the red paint" in t or "touches the paint" in t:
        add("mira", "walk", "w0", to=[0.0, -2.8])
        add("mira", "pose", "w2", pose={"torso.pitch": 18, "rarm.swing": 72, "rarm.raise": -8}, face="curious")
    if "finds a small silver key" in t:
        add("kai", "walk", "w0", to=[-1.0, -2.0])
        add("kai", "pose", "w1", pose={"torso.pitch": 38, "head.nod": 18, "rarm.swing": 72}, face="curious")
        add("kai", "hold", "w3", item="silver_key")
    if "turns it in the keyhole" in t or "turns the key" in t:
        add("kai", "walk", "w0", to=[0.0, -3.2])
        add("kai", "hold", "w1", item="silver_key")
        add("kai", "pose", "w3", pose={"torso.pitch": 8, "rarm.swing": 35}, face="determined")
    if "throws the silver key" in t:
        add("mira", "pose", "w0", pose={"torso.twist": 25, "rarm.swing": 160, "rarm.raise": -25}, face="determined")
    if "looks at his palm" in t or "key is resting there" in t:
        add("steve", "hold", "w0", item="silver_key")
        add("steve", "look", "w1", turn=-8, nod=20)
        add("kai", "look", "w2", turn=25)
        add("mira", "shock", "w3", face="shock")
    if "freezes the entire town" in t or "everything freezes" in t:
        add("kai", "run", "w0", to=[1.5, -1.0])
        add("steve", "pose", "w0", pose={"torso.pitch": -8}, face="shock", keep=True)
        add("mira", "pose", "w0", pose={"head.turn": 14}, face="shock", keep=True)
    if "swaps steve's backpack" in t or "rubber duck" in t:
        add("kai", "walk", "w0", to=[0.0, -1.8])
        add("kai", "point", "w2", xy=[0.0, -2.0], face="mischievous")
        add("steve", "look", "w4", turn=25, face="confused")
    if "wallpaper" in t or "pulls the wallpaper" in t:
        add("kai", "walk", "w0", to=[0.0, -2.5])
        add("kai", "pose", "w2", pose={"torso.pitch": 20, "rarm.swing": 78}, face="shock")
        add("steve", "backwards", "w3", dist=1.0, dur=0.5)
        add("mira", "backwards", "w4", dist=1.0, dur=0.5)
    if "jump through" in t:
        for who in ("kai", "steve", "mira"): add(who, "jump", "w1", dx=0.0, dy=-1.5, height=2.0)
    return actions

def story_props(s):
    t = s.lower()
    props = []
    if "door" in t:
        door = {"prop": "red_door", "name": "red door", "pos": [0.0, -4.5, 0.0], "yaw": 0}
        if any(w in t for w in ("opens", "swings open")):
            door["path"] = [["w0", 0.0, -4.5, 0], ["w5", 0.0, -4.5, 72]]
        elif any(w in t for w in ("slams shut", "slam the door", "shut the door")):
            door["path"] = [["w0", 0.0, -4.5, 72], ["w4", 0.0, -4.5, 0]]
        props.append(door)
    if any(w in t for w in ("clock", "clock face", "clock hands")):
        props.append({"prop": "wall_clock", "name": "clock", "pos": [0.0, -4.5, 4.0], "yaw": 0})
    if "finds a small silver key" in t:
        props.append({"prop": "silver_key", "name": "silver key", "pos": [-5.8, -3.0, 0.05],
                      "show": "w0", "hide": "w1", "scale": 0.75})
    if "throws the silver key" in t:
        props.append({"prop": "silver_key", "name": "silver key", "pos": [3.0, -1.0, 0.0],
                      "scale": 0.75, "path": [["w0", 3.0, -1.0, 0], ["w5", -5.0, -6.0, 0]]})
    if any(w in t for w in ("computer screens", "biggest screen", "screen shows", "glowing blue screen")):
        for x in (-4.0, 0.0, 4.0):
            props.append({"prop": "server_screen", "name": "screen", "pos": [x, -4.5, 0.0], "yaw": 0})
    return props


def story_sound_and_fx(s):
    t = s.lower()
    events = []
    def sound(name, at="w0", gain=0.55):
        events.append({"do": "sfx", "name": name, "at": at, "gain": gain})
    def fx(kind, at="w0", **params):
        events.append({"do": "fx", "kind": kind, "at": at, **params})

    # Episode 1: red door, knocks, whisper, key, shadow and scratching wall.
    if "door" in t and any(w in t for w in ("appears", "opens", "vanish", "vanishes", "slam", "shut")):
        sound("door_creak" if any(w in t for w in ("opens", "appears")) else "door_slam", "w2", 0.72)
        fx("red_glow", "w2", pos=[0.0, -4.0, 2.8], color="#ef3340", radius=1.8, frames=26)
        fx("flicker", "w2", pos=[0.0, -2.0, 5.0], color="#ef4444", energy=420, frames=20)
    if any(w in t for w in ("knocks", "knock", "tapping", "scratching")):
        if "three slow knocks" in t:
            sound("knock", "w1", 0.72)
            sound("knock", "w4", 0.72)
            sound("knock", "w7", 0.72)
        else:
            sound("knock", "w1", 0.72)
        fx("impact", "w1", pos=[0.0, -4.0, 1.8], radius=0.9, n=5, frames=3)
    if any(w in t for w in ("whisper", "whispers", "voice says", "mouthing")):
        sound("whisper", "w2", 0.55)
        fx("fog", "w0", pos=[0.0, 0.0, 5.0], size=[34.0, 24.0, 11.0], density=0.009, color="#6f7895")
    if "key" in t or "keyhole" in t:
        sound("key_jingle", "w2", 0.7)
        fx("sparkle", "w2", pos=[0.0, -4.0, 2.8], n=5, area=0.35, size=0.65)
    if any(w in t for w in ("shadowy version", "copycat", "second steve", "three figures", "copy of kai")):
        sound("sting", "w1", 0.8)
        fx("glitch", "w1", frames=9, strength=0.8)
        fx("red_glow", "w1", pos=[0.0, -2.5, 3.0], color="#ff2738", radius=1.2, frames=22)
        fx("eyes", "w1", pos=[0.0, -2.4, 3.2], color="#ff2738", radius=0.12, frames=24)
    if any(w in t for w in ("scratching", "crack spreads", "crack")):
        sound("scratch", "w1", 0.6)
        fx("dust", "w1", pos=[0.0, -3.5, 2.5], n=8, spread=1.0, size=0.35)

    # Episode 2: backwards clock, time-freeze ticks, frozen rain, final strike.
    if "clock" in t or "tick" in t or "ticks" in t or "13:13" in t:
        sound("clock_tick", "w1", 0.58)
        fx("blue_glow", "w1", pos=[0.0, -4.0, 4.0], color="#38bdf8", radius=1.6, frames=24)
    if any(w in t for w in ("freezes", "frozen", "freeze", "stops time")):
        sound("heartbeat", "w1", 0.55)
        fx("glitch", "w1", frames=7, strength=0.55)
        fx("fog", "w0", pos=[0.0, 0.0, 5.0], size=[34.0, 24.0, 11.0], density=0.007, color="#6582a8")
    if any(w in t for w in ("smashes", "smash", "breaks the clock")):
        sound("impact_sting", "w2", 0.9)
        fx("impact", "w2", pos=[0.0, -4.0, 3.0], radius=2.0, n=12, frames=4)
        fx("dust", "w2", pos=[0.0, -4.0, 3.0], n=9, spread=1.4, size=0.45)

    # Episode 3: camera shutter, photo duplication, copycat glitch and reversal.
    if any(w in t for w in ("camera flashes", "photo flashes", "takes a photo", "grabs the camera")):
        sound("camera_shutter", "w1", 0.78)
        fx("flash", "w1", color="#ffffff", half=1.5, peak=0.8, frames=6)
    if any(w in t for w in ("photo", "photograph", "extra person", "copycat", "second steve", "fake steve")):
        sound("glitch", "w1", 0.68)
        fx("glitch", "w1", frames=10, strength=0.75)
        fx("blue_glow", "w1", pos=[0.0, -2.5, 3.0], color="#60a5fa", radius=1.0, frames=18)
    if any(w in t for w in ("tumbles out", "trapped inside", "pounding")):
        sound("impact_sting", "w2", 0.82)
        fx("impact", "w2", pos=[0.0, -1.0, 1.0], radius=1.5, n=9)

    # Episode 4: wall taps, usernames typing, screens, copies and door reveal.
    if any(w in t for w in ("tapping", "counting down", "crack", "wallpaper")):
        sound("knock", "w1", 0.65)
        fx("impact", "w1", pos=[0.0, -3.0, 2.0], radius=0.8, n=5)
    if any(w in t for w in ("screen", "message", "username", "types itself", "player one", "player four")):
        sound("glitch", "w1", 0.7)
        fx("glitch", "w1", frames=8, strength=0.7)
        fx("blue_glow", "w1", pos=[0.0, -3.0, 3.0], color="#38bdf8", radius=1.5, frames=20)
    if any(w in t for w in ("three figures", "copy of kai", "raises one hand")):
        sound("sting", "w1", 0.8)
        fx("red_glow", "w1", pos=[0.0, -3.0, 2.8], color="#ef4444", radius=1.2, frames=22)
        fx("eyes", "w1", pos=[0.0, -2.8, 3.1], color="#ef4444", radius=0.12, frames=24)

    # Episode 5: server-room power, UI confirmation, world break-up and final reveal.
    if any(w in t for w in ("computer screens", "biggest screen", "admin", "server")):
        sound("electrical_hum", "w0", 0.45)
        fx("blue_glow", "w1", pos=[0.0, -3.0, 3.0], color="#38bdf8", radius=1.7, frames=30)
        fx("fog", "w0", pos=[0.0, 0.0, 5.0], size=[34.0, 24.0, 11.0], density=0.009, color="#53647e")
    if any(w in t for w in ("break into square pieces", "shuts down", "screen goes black")):
        sound("glitch", "w1", 0.8)
        fx("glitch", "w1", frames=14, strength=0.9)
        fx("impact", "w1", pos=[0.0, -2.0, 2.0], radius=1.7, n=10)
    if any(w in t for w in ("phone lights up", "friend request", "online in your room")):
        sound("phone_buzz", "w1", 0.8)
        fx("blue_glow", "w1", pos=[0.0, -1.0, 2.0], color="#60a5fa", radius=0.8, frames=18)
        fx("glitch", "w2", frames=6, strength=0.6)

    # Footsteps are generated by the engine's surface-aware Foley pass for walking/running.
    if any(w in t for w in ("runs", "race", "races", "chase", "escapes", "rushes")):
        sound("whoosh", "w1", 0.35)
    if any(w in t for w in ("falls", "fell", "tumbles", "slams", "crashes")):
        sound("thud", "w2", 0.8)
        fx("impact", "w2", pos=[0.0, -1.0, 0.2], radius=1.5, n=8)
    if any(w in t for w in ("screams", "jumpscare", "lunges")):
        sound("impact_sting", "w1", 0.9)
        fx("flash", "w1", color="#ef4444", half=2.0, peak=0.48, frames=5)
        fx("glitch", "w1", frames=7, strength=0.85)
    return events


def story_look(set_name, sentence):
    t = sentence.lower()
    if set_name in ("school_hall", "school_hall_night"):
        return "hall_night" if any(w in t for w in ("dark", "shadow", "midnight", "after hours", "flicker", "whisper", "tapping")) else "hall"
    if set_name in ("bedroom", "baseplate_night"):
        return "night" if any(w in t for w in ("shadow", "dark", "midnight", "horror", "screams", "glowing", "whisper", "scratching")) else ("room" if set_name == "bedroom" else "night")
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
        beat["do"] = add_physical_actions(sentence, names, beat["do"])
        beat["shots"] = story_shots(sentence, names)
        beat["do"].extend(story_sound_and_fx(sentence))
        beat["look"] = story_look(set_name, sentence)
        beat["props"] = story_props(sentence)
        beat["signs"] = story_signs(sentence)
        low = sentence.lower()
        if "finds a small silver key" in low or "keyhole" in low:
            beat["do"].append(action("kai", "hold", at="w1", item="silver_key"))
        if "key is resting there" in low or "steve looks at his palm" in low:
            beat["do"].append(action("steve", "hold", at="w1", item="silver_key"))
        if "find a strange camera" in low and "kai" in names:
            beat["do"].append(action("kai", "hold", at="w2", item="camera"))
        if "camera flashes" in low and "mira" in names:
            beat["do"].append(action("mira", "photo", at="w1", item="camera"))
        if "mira grabs the camera" in low:
            beat["do"].append(action("mira", "photo", at="w1", item="camera", target="copy_steve"))
        if "group selfie" in low and "kai" in names:
            beat["do"].append(action("kai", "selfie", at="w2", face="worried"))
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
        if ep == "02" and "smashes the clock with a stone" in low:
            beat["do"].append(action("kai", "hold", at="w0", item="stone"))
            beat["do"].append(action("kai", "walk", at="w1", to=[0.0, -3.0]))
            beat["do"].append(action("kai", "pose", at="w2", pose={"rarm.swing": 135, "rarm.raise": -18, "torso.pitch": -12}, face="angry"))
            beat["do"].append(action("kai", "pose", at="w4", pose={"rarm.swing": -28, "rarm.raise": 4, "torso.pitch": 10}, face="angry"))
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

# Production pass: cinematic horror staging, timed VFX, close-up inserts and synced sound cues.

# Trigger final all-episode cinematic horror production pass.
