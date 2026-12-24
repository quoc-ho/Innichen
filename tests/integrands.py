"""Regression checks for the space to the right of an integral. Run from the release root."""
import argparse
import csv
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from fontTools.ttLib import TTFont
from math_test import paths, worker
from operators import ALTERNATES, STYLES, read_table

HERE = Path(__file__).resolve().parent
INDICES = ("", "_i", "_l", "_0", "_j", "_a", r"_{\gamma}", r"_{\ell}",
           r"_{\prime}", "_{.}", r"_{\imath}", "_{-}", "_{x}", "_W", r"_{\theta}")
TERMS = ("(x)", "[x]", r"\{x\}", r"\langle x\rangle", r"\lfloor x\rfloor",
         r"\lceil x\rceil", r"\lvert x\rvert", r"\lVert x\rVert",
         r"\left(x\right)", r"\bigl(x\bigr)", "|x|", r"\sqrt x", "x", "f", "j",
         r"\ell", r"\partial", r"\frac1x")


def formulas(rows, alternate):
    for cp, cmd in rows:
        if not (0x222B <= cp <= 0x2233 or 0x2A0C <= cp <= 0x2A1C):
            continue
        if alternate and cp not in ALTERNATES:
            continue
        for style in STYLES:
            for low in INDICES:
                for rhs in TERMS:
                    yield "\\" + style + "style \\" + cmd + low + " " + rhs


def wide_numerators():
    """These extreme cases need the optional automatic clearance correction."""
    for op in (r"\int", r"\iint", r"\iiint", r"\iiiint"):
        for low in (r"_{\prime}", "_{.}", "_i", "_l"):
            for capital in ("T", r"\mathbf{T}", r"\Psi"):
                yield r"\displaystyle " + op + low + r" \frac{" + capital + "}{x}"


def witnesses():
    """The order of these samples is used in check_positions."""
    for style in (r"\displaystyle ", r"\textstyle "):
        for expr in (r"\int_a^b", r"\int\limits_a^b", r"\oint_{C_r}"):
            for sep in (" ", r"\,", r"\!", r"\quad ", r"\mkern2mu "):
                yield style + expr + sep + r"f(t)\,dt"
    yield r"\displaystyle f(t)\,dt"
    yield r"\displaystyle f(t)\mkern1.5mu dt"
    yield r"\displaystyle \sum_{i=0}^n f(i)\,di"
    yield r"\displaystyle \prod_{k=1}^n x_k"
    yield r"\displaystyle \int_a^b \int_c^d x\,dx\,dy"


def read_positions(folder, count):
    positions = []
    with (folder / "batch0.csv").open() as stream:
        for i, row in enumerate(csv.reader(stream)):
            if i == count:
                break
            assert i == int(row[0])
            positions.append(list(map(int, row[1:])))
    assert len(positions) == count
    return positions


def check_positions(base, adjusted, em):
    # In a plain formula \, and the automatic thin space each add 3 mu.
    # The original differential and a locally narrower one differ by 1.5 mu.
    for p in (base, adjusted):
        assert abs((p[30][0] - p[31][0]) - em / 12) < 32
    for i in range(0, 30, 5):
        delta = base[i][0] - adjusted[i][0]
        assert 0 < delta < 0.6 * em, (i, delta / em)
        for j in range(i + 1, i + 5):
            assert base[j] == adjusted[j], ("manual space", j)
        # Integral, indices and vertical coordinates must be identical.
        assert base[i][1:-24] == adjusted[i][1:-24]
        assert base[i][1::4] == adjusted[i][1::4]
        assert base[i][2::4] == adjusted[i][2::4]
        assert base[i][4::4] == adjusted[i][4::4]
        assert all(abs(a - b - delta) <= 2 for a, b in zip(
            base[i][-22::4], adjusted[i][-22::4]))
    assert base[30:34] == adjusted[30:34], "differential or unrelated operator changed"
    assert base[34][0] > adjusted[34][0]


def run(root, points, alternate, quick):
    rows, _ = read_table()
    head = list(witnesses())
    cases = head if quick else head + list(formulas(rows, alternate))
    em = round(points * 65536)
    with TemporaryDirectory(prefix="intreccio-integrands-") as name:
        d = Path(name)
        engine = d / "distance"
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-O3",
                        f"-DINTRECCIO_EM_SP={em}", str(HERE / "mathdist.cpp"),
                        "-o", str(engine)], check=True)
        for source in (root / "samples/intreccio.sty", HERE / "measure.lua",
                       root / "build/otf/IntreccioMath-Regular.otf"):
            shutil.copy2(source, d)
        with TTFont(d / "IntreccioMath-Regular.otf") as font:
            paths(font, d / "outlines.txt")
        runs = []
        for with_setup in (False, True):
            trial = cases + (list(wide_numerators()) if alternate and with_setup else [])
            with (d / "batch0.tex").open("w", encoding="utf-8") as f:
                print(r"\documentclass[10pt]{article}\usepackage{amsmath,unicode-math}", file=f)
                if with_setup:
                    # Keep x_k in the product control identical in both runs.
                    # The independent index fitter is exercised in subscripts.py.
                    print(r"\def\IntreccioSkipSubscriptSpacing{}", file=f)
                    print(r"\usepackage[manual]{intreccio}", file=f)
                feature = ",RawFeature={+ss01;+ss07}" if alternate else ""
                print(r"\setmathfont[Path=./" + feature + "]{IntreccioMath-Regular.otf}", file=f)
                print(r"\tracinglostchars=3\begin{document}", file=f)
                print(r"\fontsize{%.5fpt}{%.5fpt}\selectfont" % (points, 1.25 * points), file=f)
                print(r'\directlua{outfile="batch0.csv" dofile("measure.lua")}', file=f)
                for i, expr in enumerate(trial):
                    print(r"\setbox0=\hbox{$" + expr + r"$}\directlua{measure(" + str(i) + ")}", file=f)
                print(r"\directlua{done()}\end{document}", file=f)
            stats = worker((d, 0, engine))
            print("alternate" if alternate else "default", "setup" if with_setup else "plain",
                  len(trial), "formulas", stats["pairs"], "pairs",
                  stats["contacts"], "contacts", flush=True)
            if stats["contacts"]:
                raise AssertionError(trial[stats["case"]])
            runs.append(read_positions(d, len(head)))
        check_positions(*runs, em)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--points", type=float, default=10)
    p.add_argument("--quick", action="store_true", help="Only check the spacing controls")
    a = p.parse_args()
    if not 5 <= a.points <= 60:
        p.error("Use a size from 5 through 60 points")
    for alt in (False, True):
        run(a.root.resolve(), a.points, alt, a.quick)
