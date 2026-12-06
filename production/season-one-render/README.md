# BLOXORA Season One — production render

The workflow renders five independent vertical MP4s at 1080×1920, with narration
normalized to 70 seconds per episode.

The cast uses the closest bundled classic R6 avatars visible in the repository lineup:
- Kai → `remy`: closest available spiky dark-haired boy; outfit is orange rather than Kai's locked black/cyan hoodie.
- Steve → `jax`: blue hoodie matches Steve's outfit; hair is blond rather than chestnut.
- Mira → `nora`: long brown hair and skirt are closer to Mira's silhouette; outfit is purple/blue rather than white/pink.

These are practical stand-ins so the project can proceed without waiting for custom modelling.
The story dialogue and on-screen character names remain Kai, Steve and Mira. These assets are
not exact matches to the user's reference sheet and should be visually reviewed before calling
them final character designs.

Each matrix job uploads its own `bloxora-<episode>-70s-mp4` artifact containing
`episode_70s.mp4`, the staged plan and timing data, and render contact sheets.

Renderer compatibility patch: the scene renderer now selects Blender 4.2+'s EEVEE_NEXT engine identifier. The workflow was retriggered after this fix.
