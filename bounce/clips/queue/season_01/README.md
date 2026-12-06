# BLOXORA Season One — five-episode prep

This is the canonical five-episode batch for Kai, Steve and Mira. It lives on the isolated `experiments/blockrig-10s-test` branch; production `main` is untouched.

## Episode order
1. The Last Door
2. The Frozen Minute
3. The Copycat Friend
4. The Player in the Wall
5. The Last Server

## Character identity
- **Kai** uses the existing `kai` R6 avatar asset.
- **Steve** uses the existing `jax` R6 asset as the current internal alias.
- **Mira** uses the existing `mia` R6 asset as the current internal alias.

The story dialogue calls her Mira; the asset alias is only for compatibility with the bundled character directory. Do not redesign the locked character appearances in this workflow.

## Run
Pushing changes under this folder starts `.github/workflows/season-one-prep.yml`. It prepares each episode independently, creates the engine's clip folder, generates narration and timings, and uploads one artifact per episode.

**Important:** this first automated pass prepares scripts and narration only. Scene plans still need shot-by-shot staging and visual review before full-quality MP4 renders. It does not claim that five finished videos exist.
