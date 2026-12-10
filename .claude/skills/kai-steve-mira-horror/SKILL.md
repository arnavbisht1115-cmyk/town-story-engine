---
name: kai-steve-mira-horror
description: Plan, write, stage and quality-check the five-part Kai, Steve and Mira Roblox-style 3D horror Shorts series. Use whenever the user asks for this series, one of its episodes, or a 70-second cinematic horror short using these locked characters.
---

# Kai, Steve and Mira — 70-second horror production skill

This is the series-specific production contract. It adapts the general In This Town storytelling workflow to the user's five-episode, cinematic Roblox-style horror project. It is not a renderer and does not replace the engine's staging/render commands.

## Non-negotiable project defaults

- Five separate episodes, each **70 seconds**, vertical **9:16**.
- Roblox-inspired 3D with classic blocky proportions, square hands and readable faces.
- Family-friendly spooky mystery and cartoon peril only: no gore or graphic violence.
- The three recurring leads are the approved designs below. Do not redesign, glam up, recolor, or substitute them.
- Preserve the established episode order and continuity. Do not invent a new season premise when the user asks to continue this one.

### Locked character identity

| Story name | Engine asset alias | Locked visual identity |
|---|---|---|
| Kai | `kai` | Teen boy; black spiky/layered hair; black hoodie with cyan/neon-blue trim and bright blue B chest emblem; dark trousers; blue-white sneakers. |
| Steve | `jax` | Teen boy; messy chestnut-brown hair; happy/expressive face; royal-blue hoodie; dark trousers; blue-white sneakers. |
| Mira | `mia` | Teen girl; long wavy brown hair; pink bow; expressive face; white sleeveless top; blue gem pendant; pink heart-pattern skirt; white thigh-high socks; pink-white sneakers. |

The engine aliases are implementation details only. Dialogue, titles and credits call the characters Kai, Steve and Mira. The alias mapping must not cause a character swap. Read `CHARACTERS.md` and the season queue README before changing assets. Never rebuild or replace these assets without explicit approval.

## Canonical season order

1. **The Last Door** — a red door appears in Kai's bedroom; a silver key and a shadow-Kai warn the friends; the key returns in Steve's palm.
2. **The Frozen Minute** — a blue clock freezes the town; Kai and Steve can move; the clock is a countdown, and 13:13 remains after it breaks.
3. **The Copycat Friend** — a self-taking arcade camera creates a false Steve; Mira uses the camera flash to recover the real Steve; Kai's reflection remains wrong.
4. **The Player in the Wall** — tapping and blue screens reveal a copied town; a fourth player joins behind the friends.
5. **The Last Server** — the hidden server reveals the events were tests; the friends escape, but an ADMIN account using Kai's picture is online in his room.

These are the canonical story anchors. Preserve them when shortening or rewriting. Each episode should make sense on its own while rewarding viewers who watched the previous one.

## 70-second story architecture

Use this default timing map. Adjust individual cuts slightly to fit narration, but the complete finished MP4 must remain 70 seconds (the render workflow enforces the runtime).

| Time | Purpose | Required visual information |
|---|---|---|
| 0–4 s | Cold-open hook | Start inside the most unsettling event. Show the key object or impossible action immediately. No greeting or channel intro. |
| 4–12 s | Set the rule/problem | Establish where the characters are and what has changed. |
| 12–25 s | Personal discovery | Show Kai, Steve and/or Mira investigating; make the danger personal. |
| 25–39 s | Escalation | A new clue or threat changes the situation. Do not repeat the same reaction shot. |
| 39–51 s | False victory / reversal | The apparent solution fails or reveals a worse truth. |
| 51–65 s | Climax / reveal | Resolve the immediate action with a visible event, not dialogue alone. |
| 65–70 s | Sting / cliffhanger | One clear final image or line that connects to the next episode. End sharply. |

### Narration and dialogue

- Aim for roughly **145–180 spoken words** across 70 seconds, then use measured voice generation and word timings rather than trusting a hand-estimated word count.
- Keep dialogue lines short (normally 3–10 words); leave a readable beat for chat bubbles.
- The first spoken line should be immediate and specific. It should name the strange event or its consequence.
- Every sentence must have a visual counterpart. If the engine cannot show it, change the sentence or explicitly build and test the missing asset before rendering.
- Do not cram the original long-form story into 70 seconds. Keep only the strongest cause-and-effect beats.

## Shot and staging contract

Create a shot-by-shot plan before full rendering. A shot entry must state:

1. **Time range** and the exact narration/dialogue line.
2. **Cast list** — who is visible; never rely on implied presence.
3. **Set/location** — exact supported set name or a clearly identified new set to build.
4. **Props** — exact named prop, who holds/touches it, and when it appears/disappears.
5. **Action** — a visible verb for each character (look, point, run, reach, recoil, turn, grab, etc.).
6. **Face/emotion** — specify the expression and keep the face visible when the emotion matters.
7. **Camera** — wide/medium/close, angle and subject; use close-ups for clues, faces and important props.
8. **Continuity note** — where each character and prop is at the end of the shot.

Use a new meaningful visual about every 1–3 seconds. Avoid random cuts: every shot must advance the story, reveal a clue, or land a reaction. Keep characters separated with clear screen-space positions; do not place two actors at the same coordinates. Faces, hands and story-critical props must not be hidden, cropped or tiny.

### Duplicate and prop rules

- One Kai, one Steve and one Mira in ordinary scenes. Never create duplicate protagonists as a staging accident.
- A deliberate copy/clone is allowed only when the episode script calls for it (notably the Copycat Steve in episode 3 and the three copied figures in episode 4). Mark it explicitly as a **story duplicate**, visually distinguish its position and role, and keep the real character identifiable.
- One silver key in episode 1. Track it shot to shot; it must not multiply, float, or change hands without an on-screen action.
- Every other important prop (red door, blue clock, camera, phone, server screens) must have one clear owner/location and continuity.
- No decorative/random boxes, unexplained cubes, placeholder props, or unrelated background objects. If an object is not in the shot plan, remove it.

## Engine compatibility and checks

Before staging, read:
- `bounce/STORY_PIPELINE.md`
- the plan format and verb list in `bounce/tools/plan_story.py`
- `examples/demo/plan.json`
- `bounce/clips/queue/season_01/README.md`

Use only existing sets, props and verbs unless a missing asset is explicitly added and tested. Do not claim a picture is supported merely because a keyword appears in the script.

Run the engine's check command and fix every reported issue. A command that exits successfully is not proof that the scene is visually correct if it only prints warnings. Then render a low-resolution preview and inspect every contact sheet. Specifically verify:
- Kai, Steve and Mira match the locked designs and correct engine aliases.
- The correct characters appear in each shot; no missing Steve or hidden Mira face.
- No unintended duplicate characters or props.
- No actor overlaps, merged bodies, blocked faces or back-of-head-only coverage.
- Key props are visible, correctly held/placed and continuous.
- Sets match the narration; no random boxes or unsupported placeholder scenes.
- Camera framing shows the action and keeps important details legible.
- Hook, escalation, reveal and ending are understandable without relying on audio alone.

Do not proceed to the full-quality render while staging problems remain. If an automated checker cannot detect a visual defect, record it as a manual QC failure rather than calling the preview approved.

## Publishing package

For each episode, prepare:
- Three original title options (under 60 characters).
- One thumbnail concept: one expressive lead face, one key story prop, no more than three words of text.
- A two-sentence spoiler-free description.
- Tags: `#roblox #robloxhorror #robloxstory #intown` plus 2–3 episode-specific tags.

Do not copy another creator's plot, character names, dialogue or thumbnail. Remix broad genre conventions into this original season.

## Final delivery truth rules

A script, narration file, queued job, successful staging step, or partial render is **not** a finished video. Call an episode complete only after its MP4 artifact exists and has been checked for duration, vertical resolution, playable audio/video streams and visual continuity. Call the season complete only when all five separate MP4s pass those checks. State any unverified checks plainly.
