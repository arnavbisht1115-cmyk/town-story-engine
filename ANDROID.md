# Android-only workflow (no paid software)

You do not need a laptop, Blender app, Claude Pro, or a paid video generator to use this repository.

## Make a video from an Android phone

1. Open this repository in Chrome or the GitHub app: https://github.com/arnavbisht1115-cmyk/town-story-engine
2. Open the **Actions** tab.
3. Choose **Render The Shadow Rule — Cinematic Remaster (70 seconds)**.
4. Tap **Run workflow** and confirm the branch is `main`.
5. Wait for the run to finish. A green check means the render and MP4 upload succeeded.
6. Open that run, scroll to **Artifacts**, and download **the-shadow-rule-70sec**.
7. Open the ZIP in Android Files and play `out.mp4`.

## For a new episode

Send the story idea and any changes to the cast in the ChatGPT conversation where this project is being maintained. The current workflow is hard-wired to the `shadow_rule` episode; for a different episode, the workflow must also be updated to point at that episode before rendering. ChatGPT can prepare those GitHub changes for you. You should not need to edit Python, install Blender, or use a terminal on your phone.

## Important limits

- GitHub Actions renders on GitHub's hosted computers; your Android phone does not render the 3D scenes.
- The workflow uses Blender, FFmpeg, and the bundled character/prop assets. It does not require paid AI credits.
- Free GitHub Actions availability and artifact retention are controlled by GitHub and can change. This is not unlimited rendering.
- The current film uses the repository's bundled Kai, Steve, and Mira avatar assets. It does not yet import the separate Gemini character images as rigged 3D models, so exact image-to-model identity is not guaranteed.
- A completed workflow is not proof of visual quality. Review the MP4 before treating an episode as finished.
