# BLOXORA Season One — production render

This folder is the single trigger for `.github/workflows/season-one-render.yml`.

The workflow renders five independent vertical MP4s at 1080×1920, with narration
normalized to 70 seconds per episode. It uses the bundled classic R6 avatars:

- Kai → `kai`
- Steve → `jax` (closest existing bundled boy avatar currently assigned)
- Mira → `mia` (closest existing bundled girl avatar currently assigned)

The character aliases are engine asset names, not character renames. The story scripts
continue to say Kai, Steve and Mira. This is a practical production cast using assets
already in the repository; it is not a claim that these avatars have been visually
approved as exact matches to the user's reference sheet.

Each matrix job uploads its own `bloxora-<episode>-70s-mp4` artifact containing
`episode_70s.mp4`, the staged plan and timing data, and render contact sheets.

Blender setup note: the render workflow uses the Blender 4.2 setup action with mirror fallback, because the direct official archive endpoint returned HTTP 403 on a GitHub-hosted runner. The production trigger was refreshed after that fix.
