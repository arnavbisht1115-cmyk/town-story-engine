# BLOXORA BlockRig evaluation (isolated)

This experiment is deliberately isolated on branch `experiments/blockrig-10s-test`. It does not modify the production `main` branch, the Town Story Engine workflow, or the Shadow Rule render.

## Candidate

- Upstream: https://github.com/dimasma0305/blockrig
- Template: https://github.com/dimasma0305/blockrig/tree/main/examples/template
- License: MIT (verify current upstream license before redistribution)
- Current upstream package version inspected: 0.3.0
- Runtime: Node.js 20.19+ and Remotion/Three.js; the template's first offline voice run downloads about 1.6 GB of models.

## Test objective

Produce one 10-second, 1080x1920 Roblox-style clip featuring Kai, Steve and Mia in a classroom. The golden key must remain clearly visible. Compare it with the same scene rendered by Town Story Engine.

## Quality gates

1. Confirm the template installs and its documentation compiler passes.
2. Confirm all three characters are visually distinct and maintain appearance between shots.
3. Confirm readable faces and expressions, visible golden key, believable movement, and camera framing.
4. Confirm voice timing, captions, music/SFX and 9:16 output.
5. Inspect still frames before any full render; render only the short test.
6. Compare the actual MP4 against Town Story Engine before deciding whether to adopt BlockRig.

## Character look targets

- Kai: teal/blue hoodie, dark hair; carries the golden key.
- Steve: red/dark outfit; expressive friend.
- Mia: purple/pink outfit; sharp reaction shots.

These are target art directions, not yet verified custom Roblox avatar assets. Do not substitute unrelated stock presets and call them Kai, Steve or Mia.

## Current status

- [x] Isolated experiment branch created.
- [x] Story and visual acceptance criteria drafted.
- [ ] Template copied and pinned to a known upstream commit.
- [ ] Custom cast and classroom scene implemented.
- [ ] Docs/type/staging checks passed.
- [ ] 10-second MP4 rendered and artifact verified.
- [ ] User reviewed side-by-side comparison.

**Important:** This commit is preparation only. No render has been launched and no MP4 exists yet. The offline voice models are large; do not start a long render until install, scene and still-frame checks pass.
