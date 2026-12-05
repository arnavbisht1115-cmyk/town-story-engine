# Audio pipeline

The Null Crown uses [rany2/edge-tts](https://github.com/rany2/edge-tts), an open-source Python interface to Microsoft Edge's online neural text-to-speech service.

- Upstream: https://github.com/rany2/edge-tts
- Install: `pip install edge-tts` (already listed in project requirements)
- Runtime: CPU-only GitHub Actions runner; no GPU or API key required.
- Edge TTS is an online service, not an offline model. Availability and voice catalogue are controlled by Microsoft.

## Multi-speaker rendering

Each episode has a `dialogue.json` file with ordered `segments`; each segment contains a `speaker` tag and `text`. `audio_tools/multivoice.py` renders each segment using a fixed neural voice, joins the segments, and writes `audio/vo_raw.mp3`. The existing `make_video.py voice` step then aligns the complete soundtrack for word-level captions.

Fixed voice assignments:
- Narrator: en-US-ChristopherNeural
- Kai: en-US-AndrewNeural
- Steve: en-US-BrianNeural
- Mira: en-US-AvaNeural
- The Curator: en-US-RogerNeural
- Mother's memory: en-US-JennyNeural
- Mysterious girl: en-US-AnaNeural

A voice-render failure stops the build rather than silently making every character share one voice.
