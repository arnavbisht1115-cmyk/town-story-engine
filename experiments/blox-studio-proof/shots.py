"""BLOXORA proof: a short, real Blender 3D story test for Kai, Steve and Mira."""
import json, os

CAST = {
    "Kai": dict(skin=[0.82, 0.66, 0.52], shirt=[0.035, 0.045, 0.075],
                pants=[0.025, 0.03, 0.05], shoes=[0.04, 0.06, 0.1],
                hair="spiky", hair_color=[0.012, 0.012, 0.018],
                sleeves="long", extras=["pocket"], height=1.0),
    "Steve": dict(skin=[0.88, 0.70, 0.56], shirt=[0.025, 0.28, 0.82],
                  pants=[0.07, 0.09, 0.14], shoes=[0.04, 0.18, 0.48],
                  hair="short", hair_color=[0.20, 0.10, 0.045],
                  sleeves="long", height=1.0),
    "Mira": dict(skin=[0.92, 0.73, 0.60], shirt=[0.96, 0.94, 0.91],
                 pants=[0.92, 0.24, 0.52], shoes=[0.96, 0.92, 0.94],
                 hair="long", hair_color=[0.20, 0.085, 0.035],
                 sleeves="short", height=0.96),
    "Shadow": dict(skin=[0.025, 0.02, 0.045], shirt=[0.012, 0.01, 0.025],
                   pants=[0.012, 0.01, 0.025], shoes=[0.01, 0.01, 0.02],
                   hair="spiky", hair_color=[0.005, 0.004, 0.012],
                   height=1.12),
}

THINGS = {
    "golden_key": [
        ["block", "#FFD447", [0.30, 1.45, 0.25], [0, 0, 0.95], {"glow": 3.5, "metal": True}],
        ["ball", "#FFE98A", 0.40, [0, 0, 1.85], {"glow": 3, "metal": True}],
        ["block", "#FFD447", [0.65, 0.24, 0.24], [0.18, 0, 0.34], {"metal": True}],
        ["block", "#FFD447", [0.22, 0.24, 0.48], [0.38, 0, 0.55], {"metal": True}],
    ]
}

PLACES = {
    "ClocktowerStreet": dict(
        base="Street",
        props=[
            ["golden_key", -1.4, 1.2, 25, {"name": "golden_key", "in_clear": True}],
            ["lamp_post", 8, 4, 0],
            ["crate", -8, 4, 0],
        ],
    )
}

def A(who, at, **kw):
    return dict(who=who, at=at, **kw)

def S(t0, t1, text, cam, subject, actors, **kw):
    return dict(t0=t0, t1=t1, text=text, set="ClocktowerStreet",
                cam=cam, subject=subject, actors=actors, **kw)

shots = [
    S(0.0, 2.3, "In this town, every lie grows your shadow.",
      "ws", "Kai", [
          A("Kai", [-2.6, -1.0], anim="idle", face="neutral", yaw=18),
          A("Steve", [2.6, -1.0], anim="idle", face="smile", yaw=-18),
          A("Mira", [0.0, 2.5], anim="wave", face="smile", yaw=0),
      ], move="creep", mood="sunny"),
    S(2.3, 4.6, "Kai found a glowing golden key.",
      "ins", "golden_key", [
          A("Kai", [-0.2, -1.4], anim="think", face="curious", yaw=0),
          A("Mira", [3.2, 0.5], anim="idle", face="curious", yaw=-35),
      ], focus="golden_key", move="push", mood="sunny"),
    S(4.6, 6.9, "Steve asked, did you take it?",
      "two", "Steve", [
          A("Kai", [-1.8, -1.0], anim="idle", face="worried", yaw=15),
          A("Steve", [1.8, -1.0], anim="point", face="think", yaw=-15,
            talk=[0, 99]),
          A("Mira", [0.0, 2.6], anim="idle", face="think", yaw=0),
      ], move="push", mood="sunny"),
    S(6.9, 9.2, "Kai smiled. I never touched that key.",
      "mcu", "Kai", [
          A("Kai", [-1.8, -1.0], anim="talk", face="smug", yaw=0,
            talk=[0, 99]),
          A("Steve", [1.8, -1.0], anim="idle", face="confused", yaw=-25),
          A("Mira", [0.0, 2.6], anim="shock", face="shock", yaw=0),
      ], move="creep", mood="sunny"),
    S(9.2, 12.0, "Behind him, his shadow stood up and waved.",
      "ws", "Shadow", [
          A("Kai", [-1.8, -1.0], anim="shock", face="scared", yaw=0),
          A("Shadow", [2.0, -0.8], anim="wave", face="angry", yaw=0,
            fx=["smoke@0.2"]),
          A("Mira", [0.0, 2.6], anim="scared", face="scared", yaw=0),
      ], move="crash_in", mood="night", flash=True, impact=0.35),
]

spec = dict(
    dur=12.0,
    voice="am_michael",
    voice_speed=1.04,
    keys=["lie", "golden key", "never", "shadow"],
    music=[[0, "playful"], [0.55, "suspense"], [0.78, "dark"]],
    cast=CAST,
    things=THINGS,
    places=PLACES,
    shots=shots,
)
json.dump(spec, open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                  "timed.json"), "w", encoding="utf8"), indent=2)
print("BLOXORA proof:", len(shots), "shots,", spec["dur"], "seconds")
