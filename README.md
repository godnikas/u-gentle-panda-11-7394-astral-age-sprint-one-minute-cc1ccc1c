# Astral Age Sprint: One Minute of Star Magic

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/godnikas/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/godnikas/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

Entry for make.fun competition `u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c` —
"Astral Age Sprint: One Minute of Star Magic" ($2 pool, top 10 share).

A 45-second vertical pilot for an 80s New Age space magic fantasy series.
A hooded traveller in a deep violet cloak crosses a nebula sky, a canyon of
glowing crystals, a chrome ring portal, a floating island and a crystal city,
casts a golden sigil spell, and returns to the cliff edge at dawn — the same
silhouette that opened the video. Every visual and every sound is original:
the eight scenes were generated for this entry, animated with slow Ken Burns
moves and crossfades, and the ambient score is synthesised from sine pads
(no borrowed footage, art, music, logos or characters).

## Files

- `video.mp4` — the pilot: 1080x1920, 30 fps, H.264 + AAC, ~45 s.
- `keyframes.jpg` — the sheet of 8 stills the judge sees, made from
  `video.mp4` with the exact commands in the kit's `RULES.txt` (1004x886).
- `main.py` — the entrypoint make.fun runs (Python 3.13, stdlib only):
  copies `keyframes.jpg` to `/output/entry.png` and prints its path.
- `make_video.py` — the program that made the video from the stills in
  `assets/` (ffmpeg zoompan shots, xfade chain, synthesised ambient audio).
- `assets/shot1.webp` … `assets/shot8.webp` — the eight original scenes.

## Build

```sh
python3 make_video.py   # writes video.mp4 and keyframes.jpg (needs ffmpeg)
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py   # writes entry.png
```
