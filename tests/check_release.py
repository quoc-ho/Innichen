"""Check one or more Intreccio distribution archives before publishing."""
import sys
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


def check_archive(path):
    with ZipFile(path) as archive:
        names = archive.namelist()
        for name in names:
            entry = PurePosixPath(name.replace("\\", "/").casefold())
            if entry.stem == "changelog":
                raise ValueError(f"Keep the changelog outside release ZIPs: {name}")
            if "audit" in str(entry) or "results" in entry.parts:
                raise ValueError(f"Keep reports and generated results outside release ZIPs: {name}")
            if entry.suffix == ".pdf" and not (
                entry == PurePosixPath("doc/intreccio.pdf")
                or entry.name in {"intreccio-specimen.pdf", "intreccio-glyphs.pdf"}
            ):
                raise ValueError(f"Unexpected release PDF: {name}")
        if len(names) != len(set(names)):
            raise ValueError(f"Duplicate member in {path}")
        damaged = archive.testzip()
        if damaged is not None:
            raise ValueError(f"CRC failure in {damaged}")
    print(f"{Path(path).name} passed ({len(names)} entries)")


if __name__ == "__main__":
    if not sys.argv[1:]:
        raise SystemExit("Usage: python tests/check_release.py archive.zip [archive.zip ...]")
    for filename in sys.argv[1:]:
        check_archive(filename)
