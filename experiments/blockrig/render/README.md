# Golden Key 10-second render

This is an isolated Remotion + Three.js prototype in the BlockRig experiment branch. It is a Roblox-inspired block-character scene built specifically to render a verifiable MP4 while the upstream BlockRig template's custom scene integration remains unresolved. It is **not** claimed to be a native BlockRig render.

Run from this directory with Node 20.19+:
`npm install`
`npm run render`

The GitHub Actions workflow creates offline narration with espeak-ng and renders the 10-second, 1080x1920, 30 fps MP4.


Render workflow trigger check: source package and composition are committed; the Actions job is configured to build an offline narration track, render the MP4, verify duration and upload the artifact.
