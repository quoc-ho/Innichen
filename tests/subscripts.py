"""Compare actual LuaLaTeX positions with and without subscript fitting."""
import csv
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
# Base and index in the glyph stream. LuaTeX emits an upper script first.
FIT = {
    r"\mathbf{y}_j": (0, 1), r"\mathbb{y}_j": (0, 1), r"y_j": (0, 1),
    r"\symbfit{y}_j": (0, 1), r"\gamma_j": (0, 1), r"v_j": (0, 1),
    r"\mathbf{v}_j": (0, 1), r"\mathbf{w}_j": (0, 1), r"\mathbf{p}_j": (0, 1),
    r"\mathbf{y}_j^2": (0, 2), r"\mathbf{y}_{j+1}": (0, 1),
    r"x_{\mathbf{y}_j}": (1, 2), r"V_j\Gamma": (0, 1),
}
KEEP = (r"\mathbf{x}_i", r"\mathbb{y}_{\symup b}", r"y_{\mkern2mu j}")


def placements(tmp, skip):
    tex = [r"\documentclass{article}"]
    if skip:
        tex.append(r"\def\IntreccioSkipSubscriptSpacing{}")
    tex.extend([r"\usepackage[manual]{intreccio}",
                r"\setmathfont[Path=./]{IntreccioMath-Regular.otf}",
                r"\begin{document}",
                r'\directlua{outfile="positions.csv" dofile("measure.lua")}'])
    keys = []
    for pt in (8, 10, 12, 14.4, 17.28, 20.74):
        tex.append(rf"\fontsize{{{pt}pt}}{{24pt}}\selectfont")
        for expr in (*FIT, *KEEP):
            tex.append(r"\setbox0=\hbox{$" + expr + r"$}\directlua{measure(%d)}" % len(keys))
            keys.append((pt, expr))
    tex.append(r"\directlua{done()}\end{document}")
    (tmp / "proof.tex").write_text("\n".join(tex))
    subprocess.run(["lualatex", "-halt-on-error", "-interaction=batchmode", "proof.tex"],
                   cwd=tmp, check=True)
    with (tmp / "positions.csv").open() as f:
        for key, row in zip(keys, csv.reader(f), strict=True):
            # Glyph ID, em size, x and y in scaled points.
            yield key, [tuple(map(int, row[i:i+4])) for i in range(2, len(row), 4)]


def main(root):
    with TemporaryDirectory() as folder:
        tmp = Path(folder)
        for source in (HERE / "measure.lua", root / "samples/intreccio.sty",
                       root / "build/otf/IntreccioMath-Regular.otf"):
            shutil.copy2(source, tmp)
        native = dict(placements(tmp, True))
        for key, after in placements(tmp, False):
            before = native[key]
            _, expr = key
            for a, b in zip(before, after, strict=True):
                assert a[:2] == b[:2] and a[3] == b[3], key
            if expr in KEEP:
                assert before == after, key
                continue
            base, index = FIT[expr]
            old = before[index][2] - before[base][2]
            new = after[index][2] - after[base][2]
            shift = (old - new) / before[base][1]
            # Catch both detached indices and over-tightening under sloping bases.
            assert .06 < shift < .12, (key, shift)
            if expr == r"\mathbf{y}_j^2":
                assert before[1] == after[1], key
            if expr == r"V_j\Gamma":
                assert after[-1][2] >= before[0][1] * .775, key
        print(f"Verified {len(native)} subscript placements with and without fitting.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
