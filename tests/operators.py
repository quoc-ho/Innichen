"""Check large operators, size selection and limit placement with LuaLaTeX."""

import argparse
import csv
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from fontTools.ttLib import TTFont
from math_test import paths, worker

HERE = Path(__file__).resolve().parent
ALTERNATES = {0x2140, *range(0x222B, 0x2234), 0x2A0C, 0x2A11}
STYLES = ("display", "text", "script", "scriptscript")
LIMITS = (
    ("i", "j"), ("0", r"\infty"), ("V", "T"), ("W", "W"),
    ("x", "y"), ("f", "f"), ("j", "k"), ("i=0", "n"),
    ("i_j", "j^2"), ("V", "i_j"), (r"\ell", r"\chi"),
    (r"\Gamma", r"\Delta"), (r"\alpha", r"\beta"), ("2", "1"),
    ("n", r"j_{\ell}"), ("T", r"\Theta"),
)


def read_table():
    name = subprocess.check_output(["kpsewhich", "unicode-math-table.tex"], text=True)
    source = Path(name.strip()).read_text(encoding="utf-8")
    rows = re.findall(r'UnicodeMathSymbol\{"([0-9A-F]+)\}\{\\(\S+?)\s*\}\{\\mathop\}', source)
    result = [(int(c, 16), name) for c, name in rows]
    if len(result) < 62 or not ALTERNATES.issubset(dict(result)):
        raise ValueError("Expected the large operators in unicode-math 0.8r or later.")
    alpha = re.findall(r'UnicodeMathSymbol\{"([0-9A-F]+)\}\{\\\S+?\s*\}\{\\mathalpha\}', source)
    alphabet = {int(c, 16) for c in alpha}
    if len(alphabet) < 1043:
        raise ValueError("Expected a full mathematical alphabet.")
    return result, sorted(alphabet | set(range(48, 58)) | set(range(0x1D7CE, 0x1D800)))


def cases(rows, alternate):
    for code, name in rows:
        if alternate and code not in ALTERNATES:
            continue
        for style in STYLES:
            op = "\\" + style + "style \\" + name + " "
            for mode in (r"\limits", r"\nolimits", ""):
                for low, high in LIMITS:
                    yield code, style, op + mode + "_{" + low + "}^{" + high + "}"
                for index in ("_{W}", "^{j}", "_{f}", "^{V}"):
                    yield code, style, op + mode + index
            for suffix in (" x", " T", " f", " A", " V", " (x)", " j", " dx",
                           " F", " g", " x_i^2", "_{j}^{n}x"):
                yield code, style, op + suffix


def integral_indices(rows, alternate, alphabet):
    """Exercise every explicit math letter and digit as an integral subscript."""
    for code, name in rows:
        if code not in range(0x222B, 0x2234) and code not in range(0x2A0B, 0x2A1D):
            continue
        if alternate and code not in ALTERNATES:
            continue
        for style in STYLES:
            op = "\\" + style + "style \\" + name + r"\nolimits"
            for char in alphabet:
                sub = r'_{\Umathchar 0 0 "%X }' % char
                for high in ("", "^{i_j}"):
                    yield code, style, op + sub + high


def check_selection(tmp, samples, font, alternate):
    """Check the glyph actually emitted by the engine, including alternate designs."""
    cmap = font.getBestCmap()
    forms = set()
    seen = set()
    with (tmp / "batch0.csv").open() as stream:
        for row in csv.reader(stream):
            index = int(row[0])
            code, style, formula = samples[index]
            names = [font.getGlyphName(int(g)) for g in row[2::4]]
            head = cmap[code]
            if alternate:
                head = "uni2140.gm" if code == 0x2140 else f"uni{code:04X}.var"
            selected = [n for n in names if n == head or n.startswith(head + ".")]
            if len(selected) != 1:
                raise AssertionError((formula, names))
            actual = selected[0]
            if code == 0x2A0B:
                expected = head + (".dsp" if style == "display" else "")
                if actual != expected:
                    raise AssertionError((formula, expected, actual))
            if code == 0x222E and style != "display" and actual != head:
                raise AssertionError((formula, actual))
            forms.add(actual)
            seen.add(index)
    if len(seen) != len(samples):
        raise AssertionError("LuaLaTeX did not emit every formula.")
    return len(forms)


def run(tmp, rows, engine, font, points, setup, alternate, alphabet=None):
    items = list(integral_indices(rows, alternate, alphabet) if alphabet else cases(rows, alternate))
    mode = ("alternate" if alternate else "default") + (" with setup" if setup else " plain")
    features = ",RawFeature={+ss01;+ss07}" if alternate else ""
    with (tmp / "batch0.tex").open("w", encoding="utf-8") as out:
        print(r"\documentclass[10pt]{article}", file=out)
        print(r"\usepackage{amsmath,unicode-math}", file=out)
        if setup:
            print(r"\input{IntreccioMath-Setup.tex}", file=out)
        print(r"\setmathfont[Path=./" + features + "]{IntreccioMath-Regular.otf}", file=out)
        print(r"\tracinglostchars=3\begin{document}", file=out)
        print(r'\directlua{outfile="batch0.csv" dofile("measure.lua")}', file=out)
        print(r"\fontsize{%.6fpt}{%.6fpt}\selectfont" % (points, 1.25 * points), file=out)
        for i, (_, _, formula) in enumerate(items):
            print(r"\setbox0=\hbox{$" + formula + r"$}\directlua{measure(" + str(i) + ")}", file=out)
        print(r"\directlua{done()}\end{document}", file=out)
    try:
        stats = worker((tmp, 0, engine))
    except subprocess.CalledProcessError:
        log = tmp / "batch0.log"
        if log.exists():
            print(log.read_text(errors="replace")[-2500:])
        raise
    count = check_selection(tmp, items, font, alternate)
    print(f"{mode} • {len(items):,} formulas, {count} forms, {stats['pairs']:,} pairs, "
          f"{stats['contacts']:,} contacts, minimum {stats['min_gap']:.3f} per 1,000", flush=True)
    if stats["contacts"]:
        print("Inspect", items[stats["case"]][2])
    return stats["contacts"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path)
    parser.add_argument("--points", type=float, default=10)
    parser.add_argument("--all-indices", action="store_true",
                        help="Use the extended integral index set without the optional setup.")
    args = parser.parse_args()
    if not 5 <= args.points <= 60:
        parser.error("Select a size between 5 and 60 points")
    rows, alphabet = read_table()
    with TemporaryDirectory(prefix="intreccio-operators-") as work:
        tmp = Path(work).resolve()
        engine = tmp / "mathdist"
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-O3",
                        f"-DINTRECCIO_EM_SP={round(65536 * args.points)}",
                        str(HERE / "mathdist.cpp"), "-o", str(engine)], check=True)
        shutil.copy2(HERE / "measure.lua", tmp)
        shutil.copy2(args.release / "samples/IntreccioMath-Setup.tex", tmp)
        source = args.release / "build/otf/IntreccioMath-Regular.otf"
        shutil.copy2(source, tmp)
        with TTFont(source) as font:
            paths(font, tmp / "outlines.txt")
            if args.all_indices:
                hits = sum(run(tmp, rows, engine, font, args.points, False, alternate, alphabet)
                           for alternate in (False, True))
            else:
                hits = sum(run(tmp, rows, engine, font, args.points, setup, alternate)
                           for alternate in (False, True) for setup in (False, True))
    return int(hits > 0)


if __name__ == "__main__":
    raise SystemExit(main())
