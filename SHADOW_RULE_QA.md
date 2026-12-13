# The Shadow Rule — remaster quality gate

This file records the non-negotiable checks for every remaster of `bounce/clips/shadow_rule`.

## Character continuity
- Kai: teenage Roblox-style boy; short dark hair; blue hoodie; dark trousers; sneakers.
- Steve: teenage Roblox-style boy; brown hair; red jacket; black trousers; sneakers.
- Mira: teenage Roblox-style girl; long dark hair; purple jacket; dark trousers; sneakers.
- The same model/skin, hair, clothing colours and proportions must be used in every scene. Do not substitute generic cast members or recolour an avatar between shots.
- The scene-plan aliases (`kai`, `steve`, `mira`) must resolve to three distinct character assets. The shadow is a separate fourth actor.

## Story-object continuity
- There is exactly one story golden key. It may be staged as a prop and attached to Kai, but must not be rendered as two independent keys in the same shot.
- Keep the key visible when the narration says it is found, hidden, pointed at, confessed about, or returned. Do not introduce unrelated boxes or duplicate props.
- Keep the shadow as a separate creature/actor; never duplicate Kai to represent it.

## Shot and performance checks
- Every spoken beat must have matching visible action and the correct speaking/pointing character.
- Keep faces readable; avoid extreme face crops, blocked faces, overhead-only coverage, back-of-head framing and characters intersecting.
- Use a mix of establishing wides, medium two-shots and motivated close-ups. No static/repeated pose as a substitute for action.
- Preserve spatial continuity across cuts and use clear gestures for discovery, denial, warning, confession and return of the key.
- Keep the 9:16 master at 1080x1920, 24 fps, with legible timed captions and clean audio.

## Updated render workflow
1. Prepare the script and voice timings from the committed story.
2. Run `python make_video.py check shadow_rule`. This command now exits non-zero on blocking staging errors, so GitHub Actions stops before spending time rendering a broken plan.
3. Render the 15 scenes in three independent five-scene batches; preserve each batch artifact even if a later job fails.
4. Inspect a contact sheet and confirm all three character designs, face visibility, single-key continuity, shadow separation, scene order and caption placement.
5. Assemble only after the visual gate passes. If assembly fails, reuse the saved render artifacts rather than rerendering.
6. Verify duration, resolution, frame rate, audio stream and output file size before publishing.

## Important limitation
The workflow's automated staging check validates scene-plan logic; it cannot prove that the rendered pixels match the approved character reference images or detect every visual duplicate. A human visual review of the contact sheet remains mandatory. Do not mark the remaster publish-ready until that review passes.
