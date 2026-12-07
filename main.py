"""Entrypoint for the Astral Age Sprint entry.

make.fun runs this program (Python 3.13, standard library only) in a sandbox
with no network. It hands in the sheet of stills of the entry's video:
keyframes.jpg, made from video.mp4 with the commands in RULES.txt, is copied
to /output/entry.png and its path is printed.
"""

import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    shutil.copyfile(os.path.join(here, "keyframes.jpg"), out)
    print(out)


if __name__ == "__main__":
    main()
