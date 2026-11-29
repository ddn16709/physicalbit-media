# reelkit

The renderer behind the @physicalbit pixel-art reels from 010 on. It is
plain Python (Pillow + numpy) piped into ffmpeg.

- `pbcore.py` holds the shared look: HUD, title and step boxes, labels,
  guess countdown, music bed, sound effects, voiceover mix, and the encode
  (1080x1920, 30 fps, -17 LUFS).
- `r010_sea.py` and `r011_sky.py` hold one reel each: its scenes, its
  timeline and where each voiceover paragraph lands.
- `vo/` holds the chosen ElevenLabs takes (voice Udem, see
  `.claude/instagram/voice.md`).

```bash
python3 -I tools/reelkit/r010_sea.py /tmp/out --preview 1,5,10   # PNG frames to check layout
python3 -I tools/reelkit/r010_sea.py /tmp/out                    # full mp4
```

The first run downloads the Press Start 2P font (SIL OFL) into `build/`.
For a new reel, copy the closest `rNNN_*.py`, generate the voice, find its
pauses with `ffmpeg -af silencedetect=noise=-40dB:d=0.25`, and set `SEG`
and `SCN` from them.
