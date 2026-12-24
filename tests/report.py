"""Validate and summarize the current tests/run.sh measurement directory."""
import csv
import hashlib
import json
from pathlib import Path

from fontTools.ttLib import TTFont

LOGS = Path("logs")
ROOT = Path("Intreccio")
STYLES = ("Regular", "Italic", "Bold", "BoldItalic", "Math")
MODES = ("native", "light", "unhinted", "automatic")


def summarize(style, sample, checks, raster):
    data = json.loads((LOGS / f"{style}.json").read_text())
    assert not any(data[k] for k in ("issues", "bearings", "hintoverlap", "raster")), style
    assert not any(k[0] == "uni2113" for k in data["kinks"]), style
    assert not sample["blank"] and not sample["ell"]["split48"] and not sample["ell"]["lost48"], style

    filename = "IntreccioMath-Regular.otf" if style == "Math" else f"Intreccio-{style}.otf"
    with TTFont(ROOT / "build/otf" / filename) as font:
        gid = font.getGlyphID("uni2113")
        metrics = [len(font.getGlyphOrder()), len(font.getBestCmap()), gid, font["hmtx"]["uni2113"][0]]

    pairs = [None, None, None]
    if style != "Math":
        result = json.loads((LOGS / f"final{style}.json").read_text())
        contacts = sum(row[-2] == 0 for k in ("narrow", "prior") for row in result[k])
        pairs = [result["total"], result["box"], contacts]
    stats = data["stats"]
    checks.writerow([
        style, *metrics, stats["ink"], stats["contours"], stats["cubics"], stats["joins"],
        len(data["kinks"]), len(data["issues"]), len(data["bearings"]), stats["stems"],
        stats["masks"], len(data["hintoverlap"]), stats["rasters"], len(data["raster"]), *pairs,
    ])
    with (LOGS / f"{style}-raster.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            if int(row["gid"]) == gid:
                raster.writerow([style, row["band"], MODES[int(row["mode"])], row["n"],
                                 row["blank"], row["lost48"], row["split48"], row["fill48"]])


def main():
    samples = json.loads((LOGS / "islandstats.json").read_text())
    with (LOGS / "checks.csv").open("w", newline="") as summary, \
         (LOGS / "ell-raster.csv").open("w", newline="") as ell:
        checks = csv.writer(summary, lineterminator="\n")
        checks.writerow(("style glyphs encoded ell_gid ell_advance inked contours cubics curve_joins "
                         "angle_candidates geometry_faults incorrect_bearings hint_stems masks "
                         "conflicting_hints renders blank_renders text_pairs measured_candidates contacts").split())
        raster = csv.writer(ell)
        raster.writerow("style pixels_per_em_floor mode samples blank missing48 split48 filled48".split())
        for style in STYLES:
            summarize(style, samples[style], checks, raster)

    with (LOGS / "SHA256SUMS.txt").open("w") as manifest:
        for pattern in ("build/otf/*.otf", "build/web/*.woff2"):
            for path in sorted(ROOT.glob(pattern)):
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                print(digest, path.relative_to(ROOT), sep="  ", file=manifest)
    print("Verification complete.")


if __name__ == "__main__":
    main()
