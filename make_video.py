#!/usr/bin/env python3
"""Build video.mp4 and keyframes.jpg for the Astral Age Sprint entry.

Pipeline (all original art, generated for this entry):
  1. Eight AI-generated 1152x2048 stills in assets/shotN.webp — one per shot,
     all picturing the same original character: a hooded traveller in a deep
     violet cloak with silver trim, face hidden in shadow.
  2. Each still becomes a ~6.4 s shot with a slow Ken Burns zoom/pan
     (ffmpeg zoompan), crossfaded 0.75 s into the next shot.
  3. Original ambient audio is synthesised with ffmpeg: layered sine pads
     (drone + A-major-ish chord + high shimmer) with slow tremolo, echo and
     fade in/out. No borrowed music.
  4. Output: 1080x1920, 30 fps, H.264 + AAC, ~45.75 s.
  5. keyframes.jpg is made from video.mp4 with the exact commands from
     the competition RULES.txt (8 stills, tile 4x2, 1004x886).

Run:  python3 make_video.py   (needs ffmpeg/ffprobe on PATH)
"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
VIDEO = os.path.join(ROOT, "video.mp4")
SHEET = os.path.join(ROOT, "keyframes.jpg")

FPS = 30
SHOT = 6.5           # seconds per shot clip (incl. crossfade overlap)
XFADE = 0.75          # crossfade seconds between shots
N_SHOTS = 8
W, H = 1080, 1920

# Per-shot camera move: (zoom start, zoom end, x expression, y expression).
# Alternating push-in / pull-out and drifting pans so no two shots move alike.
MOVES = [
    (1.00, 1.10, "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"),          # push in, centre
    (1.10, 1.00, "(iw-iw/zoom)/2", "0"),                       # pull out, top
    (1.00, 1.12, "0", "(ih-ih/zoom)/2"),                       # push in, left
    (1.12, 1.02, "(iw-iw/zoom)", "(ih-ih/zoom)"),              # pull out, bottom-right
    (1.00, 1.10, "(iw-iw/zoom)/2", "(ih-ih/zoom)"),            # push in, bottom
    (1.10, 1.00, "0", "0"),                                    # pull out, top-left
    (1.02, 1.12, "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"),          # push in, centre
    (1.10, 1.00, "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"),          # pull out, centre
]

FRAMES = int(SHOT * FPS)


def run(cmd, **kw):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True, **kw)


def build_shots(workdir):
    """Render each still into a shot clip with a slow zoom/pan."""
    clips = []
    for i in range(1, N_SHOTS + 1):
        z0, z1, x, y = MOVES[i - 1]
        step = (z1 - z0) / FRAMES
        # zoompan evaluates 'z' per output frame; 'on' is the frame number.
        zoom = f"{z0}+{step:.6f}*on" if step >= 0 else f"{z0}{step:.6f}*on"
        clip = os.path.join(workdir, f"shot{i}.mp4")
        vf = (
            f"scale=1152:2048,"
            f"zoompan=z='{zoom}':x='{x}':y='{y}':d={FRAMES}:s={W}x{H}:fps={FPS},"
            f"format=yuv420p"
        )
        run([
            "ffmpeg", "-v", "error", "-y", "-loop", "1",
            "-i", os.path.join(ASSETS, f"shot{i}.webp"),
            "-vf", vf, "-frames:v", str(FRAMES),
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            clip,
        ])
        clips.append(clip)
    return clips


def build_video(clips, workdir):
    """Crossfade the shot clips and mix in synthesised ambient audio."""
    total = SHOT + (N_SHOTS - 1) * (SHOT - XFADE)   # 45.75 s
    inputs, filters = [], []
    for c in clips:
        inputs += ["-i", c]
    # xfade chain: shot 0 is the base, each next fades in over XFADE.
    cur = "[0:v]"
    offset = SHOT - XFADE
    for i in range(1, N_SHOTS):
        out = f"[x{i}]"
        filters.append(
            f"{cur}[{i}:v]xfade=transition=fade:duration={XFADE}"
            f":offset={offset:.3f}{out}"
        )
        cur = out
        offset += SHOT - XFADE
    filters.append(f"{cur}format=yuv420p[vout]")

    # Original ambient score: layered sine pads, slow tremolo, echo, fades.
    # Drone (55 + 110 Hz) + chord (220, 277.18, 329.63 Hz) + shimmer (880 Hz).
    pad_srcs = []
    freqs = [
        (55.00, 0.50, 0.10), (110.00, 0.35, 0.13),
        (220.00, 0.22, 0.17), (277.18, 0.18, 0.19),
        (329.63, 0.18, 0.23), (440.00, 0.10, 0.29),
        (880.00, 0.05, 0.31),
    ]
    for j, (f, vol, trem) in enumerate(freqs):
        pad_srcs.append(
            f"sine=frequency={f}:sample_rate=44100:duration={total:.3f},"
            f"volume={vol},tremolo=f={trem}:d=0.6[a{j}]"
        )
    mix = "".join(f"[a{j}]" for j in range(len(freqs)))
    filters.append(";".join(pad_srcs))
    filters.append(
        f"{mix}amix=inputs={len(freqs)}:normalize=0,"
        f"aecho=0.8:0.7:120:0.25,"
        f"afade=t=in:st=0:d=3,afade=t=out:st={total - 4:.3f}:d=4,"
        f"volume=0.6[aout]"
    )
    filtergraph = ";".join(filters)
    run([
        "ffmpeg", "-v", "error", "-y", *inputs,
        "-filter_complex", filtergraph,
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k",
        "-t", f"{total:.3f}", VIDEO,
    ])
    return total


def build_sheet(workdir):
    """Make keyframes.jpg with the exact commands from RULES.txt."""
    dur = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", VIDEO],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    d = float(dur)
    for i in range(8):
        t = (i + 0.5) * d / 8
        run([
            "ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}",
            "-i", VIDEO, "-frames:v", "1",
            "-vf", ("scale=248:441:force_original_aspect_ratio=decrease,"
                    "pad=248:441:(ow-iw)/2:(oh-ih)/2:black"),
            os.path.join(workdir, f"still-{i}.png"),
        ])
    run([
        "ffmpeg", "-v", "error", "-y",
        "-i", os.path.join(workdir, "still-%d.png"),
        "-vf", "tile=4x2:padding=4:color=black",
        "-frames:v", "1", "-q:v", "3", SHEET,
    ])


def main():
    workdir = os.path.join(ROOT, ".build")
    os.makedirs(workdir, exist_ok=True)
    clips = build_shots(workdir)
    total = build_video(clips, workdir)
    print(f"video: {VIDEO} ({total:.2f} s)")
    build_sheet(workdir)
    print(f"sheet: {SHEET}")
    print("done")


if __name__ == "__main__":
    sys.exit(main())
