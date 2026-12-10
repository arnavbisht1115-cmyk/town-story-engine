# Overnight execution log — five-episode Roblox Shorts

Date: 2026-12-09 (UTC)
Repository: https://github.com/arnavbisht1115-cmyk/town-story-engine
Working branch: `render-pilot-lowcost`

## Objective
Produce five genuine 70-second, vertical Roblox-style 3D story Shorts:
1. The Last Door
2. The Frozen Minute
3. The Copycat Friend
4. The Player in the Wall
5. The Last Server

## Completed work and evidence

- Confirmed all five episode source folders and `script.txt` files exist under `bounce/clips/queue/season_01/`.
- Inspected the current pilot workflow, render helper, story renderer, Blender renderer, and staging script.
- Confirmed the pipeline stages each episode, generates narration and word timings, runs character-visibility checks, renders actual Blender scenes using the repository's R6 Roblox-style avatar assets, combines frames with captions/audio, then encodes MP4.
- Confirmed cast mapping in staging is Kai -> kai, Steve -> jax, Mira -> nora.
- Updated `.github/workflows/season-one-render.yml` to process all five episodes using a two-job maximum, one segment render at a time, 540x960 preview rendering at 4 samples, and Lanczos upscale to 1080x1920. Each episode is normalized to 70 seconds and validated for file size, duration, dimensions, and both audio/video streams before it is uploaded.
- Workflow change committed to `render-pilot-lowcost`: `8530b6c3161c5e39e1ad58fab3545e74b2f145df`.
- Verified GitHub Actions run **#15**, run ID `48369299629`, was created from that push. At the first status check it was queued, with Episodes 1 and 2 in progress installing dependencies and Episodes 3–5 queued. This confirms the five-episode workflow actually started; it does not yet prove any MP4 has rendered.

## Failure analysis and self-fixes

### Previous run 47958469939
- Status: completed with conclusion `cancelled`.
- Successful steps: checkout, dependencies, Blender setup/version, Python setup, staging, narration/timing generation, and character visibility checks.
- The full-resolution Blender render step was cancelled. MP4 normalization, MP4 validation, and video upload were skipped.
- Only artifact found: `bloxora-pilot-last-door-qc`, 3,830 bytes. It is diagnostics, not a video.
- No render error log was available from the GitHub job record. Therefore the precise cause of cancellation cannot be established from the evidence; do not label it an OOM or a renderer bug without logs.

### Targeted change
- The failed pilot requested 1080x1920 rendering for every Blender frame. The revised workflow renders at 540x960, 4 samples, preview quality, then upscales the finished video to the required 1080x1920 Shorts canvas.
- This reduces native render cost, but the final 1080x1920 file is upscaled from 540x960; it does not contain native 1080x1920 render detail.
- Each episode remains a real 3D Blender render using the bundled character assets, not a slideshow or generated placeholder.
- No retry loop was added. The workflow has bounded job concurrency and the render helper's existing resource-failure retry behavior. Stop after three attempts per recurring error as requested.

## Current verification status

- Source scripts: verified present for all five episodes.
- Workflow YAML: written and committed; a live GitHub Actions run and its result still need to be checked.
- MP4 files: **none verified yet**.
- Character likeness/continuity: staging check previously passed, but final rendered frames have not been visually inspected. In particular, exact match to the user's supplied Kai/Steve/Mira references is not certified by staging alone.
- No secrets were read or written. No files were deleted. No force-pushes were used. No paid credits or external paid services were used.

## Remaining blockers / handoff

1. Verify whether commit `8530b6c3161c5e39e1ad58fab3545e74b2f145df` started a workflow run. If not, the GitHub connector available in this session has no workflow-dispatch action; a manual Actions run may be required.
2. If rendering is cancelled or fails, inspect full step logs and apply only a targeted fix. Do not repeatedly launch the same expensive full render.
3. Download and inspect each successful MP4/contact sheet before calling the season complete. Confirm exactly five MP4s, each 70 seconds, 1080x1920, playable with audio, and visually check no duplicate Kai, missing Steve, obscured Mira face, or unexplained random boxes.
4. If 540x960 upscaled quality is not acceptable, the user must choose whether to accept longer native 1080x1920 rendering or use the lower-cost output.



## Latest live check — 2026-12-09 18:04 UTC

- Run #15 / ID `48369299629`: GitHub reports overall status `queued` (run page: https://github.com/arnavbisht1115-cmyk/town-story-engine/actions/runs/48369299629).
- Job listing showed Episodes 1 and 2 had started and were installing system render dependencies; Episodes 3, 4, and 5 were queued. No step failures were reported at that check.
- Artifact listing was empty. No MP4 is available yet; the run is not complete.


## Follow-up check after user requested completion — 2026-12-09 18:11 UTC

- Run #15 still reports overall `queued`; Episodes 1 and 2 remain in the Blender render step; Episodes 3–5 remain queued due to `max-parallel: 2`.
- No artifacts have been uploaded, so there are still zero verified MP4s.
- Attempted to fetch full logs for both active jobs (IDs `148536798933` and `148536799079`). GitHub log-download endpoint returned HTTP 404 `BlobNotFound` for both. This is an observability limitation; it does not establish a render failure.
- No new retry was launched, because the two renders are still active and repeated triggering could waste runner capacity or cancel/queue work. Continue monitoring this same run rather than starting duplicate runs.


## Corrective rebuild — 2026-12-10

### Root cause confirmed from Episode 4 job log
- The Blender render and MP4 encode completed, but the MP4 was only **53.754 seconds**.
- The narration/mix duration printed by the render was approximately **51.75 seconds**.
- Root cause is in `bounce/tools/vo_prep.py`: `speed = min(1.25, max(1.0, d0 / target))`. The lower clamp of 1.0 prevented slowing narration when its natural duration was shorter than the requested 70 seconds. Thus `--target 70` did not actually produce 70-second narration for shorter scripts.
- This is a code defect, not evidence that the Blender render itself failed.

### Fixes committed
- Updated `bounce/tools/vo_prep.py` to calculate the actual tempo ratio `d0 / target`, allowing FFmpeg `atempo` to slow narration as well as speed it up.
- Added a safe supported tempo range (0.50–1.25) and a hard failure if the requested duration cannot be reached safely.
- Added a hard check that generated voice timing duration is within 0.25 seconds of the requested target.
- Updated `.github/workflows/season-one-render.yml` to verify every `timings.json` is 70.00 seconds (±0.25s) before staging checks or Blender rendering. This prevents wasting a full render on an incorrectly timed narration.
- Updated final MP4 padding to a 1-second safety tail; it no longer relies on adding only 2 seconds to a short render.
- Added `bounce/tools/vo_prep.py` to the workflow push-trigger paths.
- Voice timing fix commit: `ee6ee0b6677a9ec0364eeb6cc8d6b1eb77e91681`.
- Workflow validation commit: `dba049932d324c44ebc767bb9480e61f2b034629`.

### Rebuild status
- A new run must be confirmed from the latest workflow commit before reporting that rendering has restarted.
- No MP4 from the failed run is being represented as publish-ready.
- Final acceptance still requires five uploaded MP4 artifacts, each independently validated as 70 seconds, 1080×1920, with playable audio/video; visual review of the frames is still required for duplicate/missing characters and camera/prop issues.


### Additional visual-QC finding from the previous run
- Recovered the full `make_video.py check` output from all five previous jobs. The staging checker printed numerous picture/staging warnings (for example, missing wall/room/phone/camera/prop mappings) and Episode 2 reported actor overlaps.
- The workflow step nevertheless exited successfully because `cmd_check()` reports its problem count but does not return a failing exit code. Therefore the earlier phrase “character visibility checks passed” only means the check command ran; it does **not** certify the staged shots as visually correct.
- This is now explicitly recorded as a separate visual-QC blocker. The new run's 70-second narration gate fixes the confirmed duration defect, but it does not by itself prove character/prop/camera correctness. Final MP4s must still be inspected before publication.
- Current rebuild run: **#16**, ID `48557855591`, commit `dba049932d324c44ebc767bb9480e61f2b034629`. At first check, Episodes 1 and 2 were in progress, Episodes 3–5 queued, and no artifacts had been uploaded yet.
