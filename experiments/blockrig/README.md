# BLOXORA BlockRig evaluation (isolated)

This experiment is deliberately isolated on branch `experiments/blockrig-10s-test`. It does not modify the production `main` branch, the Town Story Engine workflow, or the Shadow Rule render.

## Candidate
- Upstream: https://github.com/dimasma0305/blockrig
- Template: https://github.com/dimasma0305/blockrig/tree/c44baf214dff5fab679ff35336efc7a334fdffb4/examples/template
- Pinned upstream revision: `c44baf214dff5fab679ff35336efc7a334fdffb4`
- License: MIT (upstream LICENSE inspected)
- Runtime: Node.js 20.19+ and Remotion/Three.js.
- Offline voice: Kokoro selected in the audio brief; model size and runner capacity still need validation before the first run.

## Test objective
Produce one 10-second, 1080x1920 Roblox-style clip featuring Kai, Steve and Mia in a classroom. The golden key must remain clearly visible. Compare it with the same scene rendered by Town Story Engine.

## Story and look
- Story: `docs/story.md`
- Visual and cast brief: `docs/visuals.md`
- Audio direction: `docs/audio.md`

## Quality gates
1. Copy the pinned upstream template into the isolated branch workflow.
2. Wire the named Kai/Steve/Mia cast rows into the actual scene implementation.
3. Implement the classroom and a recognizable metallic golden-key prop with visible pickup and float animation.
4. Run docs/type checks and staging validation.
5. Inspect still frames before rendering.
6. Render only the 10-second test and verify the MP4 artifact.
7. Compare the actual MP4 against Town Story Engine before deciding whether to adopt BlockRig.

## Current status
- [x] Isolated experiment branch created.
- [x] Upstream revision pinned.
- [x] Four-shot story and caption coverage corrected.
- [x] Named cast, visual and audio briefs written.
- [ ] Template copied into the experiment.
- [ ] Named cast wired into the scene.
- [ ] Classroom and golden-key prop implemented.
- [ ] Docs/type/staging checks passed.
- [ ] 10-second MP4 rendered and artifact verified.
- [ ] User reviewed side-by-side comparison.

**No MP4 exists yet.** The current branch contains the pinned evaluation specification, not a completed video.