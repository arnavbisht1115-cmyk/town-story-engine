# BLOXORA — Blox Studio 3D proof

This is an isolated 12-second proof-of-pipeline using Beta Version Blox Studio's Blender renderer.

- Uses a real Blender scene and animated 3D characters, not image cutouts or a slideshow.
- Tests Kai, Steve and Mira in a street scene, with a custom glowing golden-key prop, camera changes, reactions, narration, captions and music.
- The character colours and silhouettes are an initial approximation from the supplied references. This test does **not** claim pixel-identical clothing, hair accessories or final character models.
- This is a quality and runtime test only. It does not replace the current Shadow Rule pipeline.

The workflow checks out the upstream Blox Studio kit into a temporary workspace, installs Blender 5.2.5 and its Python dependencies, renders this project, verifies the MP4 and uploads the video plus a stills sheet and logs as a GitHub Actions artifact.
