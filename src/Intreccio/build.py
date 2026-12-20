"""Build the four Intreccio text styles, optionally including WOFF2."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from compiler import compile_face

STYLES = ("Regular", "Italic", "Bold", "BoldItalic")


def render(style, out, web):
    target = out / "Desktop" / f"Intreccio-{style}.otf"
    compile_face(HERE / "masters" / style, target)
    if web:
        import struct
        from fontTools.ttLib import TTFont
        from fontTools.ttLib.woff2 import compress

        output = out / "Web" / target.with_suffix(".woff2").name
        compress(target, output)
        # The WOFF2 header stores two integers. The OpenType revision is 16.16.
        with TTFont(target) as font:
            version = font["name"].getDebugName(5).removeprefix("Version ")
        major, minor, *patch = map(int, version.split("."))
        minor = 100 * minor + (patch[0] if patch else 0)  # 1.3.1 is revision 1.301.
        with output.open("r+b") as stream:
            if stream.read(4) != b"wOF2":
                raise ValueError("Expected a WOFF2 header")
            stream.seek(24)
            stream.write(struct.pack(">HH", major, minor))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "build")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--web", action="store_true")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("Use at least one job")
    if args.web:
        (args.out / "Web").mkdir(exist_ok=True, parents=True)
        shutil.copyfile(HERE / "Intreccio.css", args.out / "Web/Intreccio.css")
    with ProcessPoolExecutor(max_workers=min(args.jobs, 4)) as workers:
        jobs = [workers.submit(render, s, args.out.resolve(), args.web) for s in STYLES]
        for job in jobs:
            job.result()
