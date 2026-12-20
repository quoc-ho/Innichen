"""Build Intreccio Math from its own master, independently of the text family."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from compiler import compile_face

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=HERE.parents[1] / "build/otf/IntreccioMath-Regular.otf",
    )
    args = parser.parse_args()
    compile_face(HERE / "master", args.out.resolve(), math=True)
