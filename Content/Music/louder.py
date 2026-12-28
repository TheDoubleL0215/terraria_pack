#!/usr/bin/env python3
"""Make chosen Music_N.ogg files louder. Originals are kept; results go into a 'louder' folder.

Needs ffmpeg on the PATH. Put this script next to the music files.
Usage:  python louder.py 10 13 20
        python louder.py 10 13 --db 9
        python louder.py 10 13 --dir "C:\\path\\to\\Content\\Music"
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def find_files(numbers, folder):
    for n in numbers:
        path = folder / f"Music_{n}.ogg"
        if path.is_file():
            yield path
        else:
            print(f"Not found: {path}")


def boost(src, db):
    out_dir = src.parent / "louder"
    out_dir.mkdir(exist_ok=True)
    dst = out_dir / src.name
    # The limiter stops the louder peaks from clipping (crackling).
    audio_filter = f"volume={db}dB,alimiter=limit=0.95:level=false"
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(src),
        "-vn", "-af", audio_filter,
        "-c:a", "libvorbis", "-q:a", "6",
        "-map_metadata", "0", "-map_metadata:s:a", "0:s:a",
        str(dst),
    ]
    if subprocess.run(cmd).returncode != 0:
        print(f"Failed: {src}")
        return False
    print(f"{src.name}: +{db} dB -> {dst}")
    return True


def main():
    parser = argparse.ArgumentParser(description="Make OGG files louder.")
    parser.add_argument("numbers", nargs="+", type=int,
                        help="track numbers, e.g. 10 13 for Music_10.ogg and Music_13.ogg")
    parser.add_argument("--dir", type=Path, default=Path("."),
                        help="folder with the music files (default: current folder)")
    parser.add_argument("--db", type=float, default=6.0,
                        help="gain in decibels (default: 6, about twice the amplitude)")
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg was not found. Install it and open a new terminal.")

    files = list(find_files(args.numbers, args.dir))
    if not files:
        sys.exit("None of those tracks were found.")

    results = [boost(f, args.db) for f in files]
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()