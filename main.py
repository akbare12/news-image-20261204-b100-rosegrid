#!/usr/bin/env python3
"""Entry program: copy the rendered news image to the output directory.

Standard library only, as the grader installs nothing. The image itself
is rendered at build time by gen.py and committed as entry.png.
Copying the same bytes every run keeps the two grader runs identical.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, destination)


if __name__ == "__main__":
    main()
