"""Compile Intreccio and Intreccio Math in a clean staging directory."""

import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
STYLES = ("Regular", "Italic", "Bold", "BoldItalic")


def install_file(source, destination):
    """Keep readers of an older memory-mapped font on the complete old file."""
    with TemporaryDirectory(prefix=".intreccio-", dir=destination.parent) as tmp:
        candidate = Path(tmp) / destination.name
        shutil.copyfile(source, candidate)
        os.replace(candidate, destination)


def build(destination, jobs=2, web=False):
    with TemporaryDirectory(prefix="intreccio-") as work:
        stage = Path(work)
        desktop = stage / "Desktop"
        text = [
            sys.executable,
            ROOT / "src/Intreccio/build.py",
            "--out",
            stage,
            "--jobs",
            str(jobs),
        ]
        if web:
            text.append("--web")
        subprocess.run(text, check=True)
        subprocess.run(
            [
                sys.executable,
                ROOT / "src/IntreccioMath/build.py",
                "--out",
                desktop / "IntreccioMath-Regular.otf",
            ],
            check=True,
        )
        names = [f"Intreccio-{s}.otf" for s in STYLES] + ["IntreccioMath-Regular.otf"]
        if not all((desktop / n).is_file() for n in names):
            raise RuntimeError("The staged font set is incomplete")
        target = destination / "otf"
        target.mkdir(parents=True, exist_ok=True)
        for file in [*(desktop / n for n in names), ROOT / "OFL.txt"]:
            install_file(file, target / file.name)
        for name in ("IntreccioMath-Setup.tex", "Intreccio-Paper.tex"):
            install_file(ROOT / "samples" / name, target / name)
        if web:
            folder = destination / "web"
            folder.mkdir(parents=True, exist_ok=True)
            for file in [*(stage / "Web").iterdir(), ROOT / "OFL.txt"]:
                install_file(file, folder / file.name)
        print("Five OpenType fonts written to", target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "build",
        help="Parent of otf/ and optional web/",
    )
    parser.add_argument(
        "--jobs", type=int, default=2, help="Number of parallel text compiler processes"
    )
    parser.add_argument(
        "--web",
        action="store_true",
        help="Also build the four text WOFF2 files and CSS",
    )
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("Use at least one worker")
    build(args.out.resolve(), args.jobs, args.web)
