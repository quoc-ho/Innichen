"""Recreate the Intreccio LuaLaTeX index and accent tests from installed tools."""

import argparse
import csv
import os
import shutil
import string
import subprocess
import tempfile
import unicodedata as ud
from pathlib import Path
from types import SimpleNamespace
from concurrent.futures import ThreadPoolExecutor
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen

HERE = Path(__file__).resolve().parent
SUITES = ("quick", "ell", "terminals", "grid", "latin", "other", "symbols", "commands", "nested")

italic = lambda c: (
    0x210E
    if c == "h"
    else (0x1D434 + string.ascii_uppercase.index(c))
    if c.isupper()
    else 0x1D44E + string.ascii_lowercase.index(c)
)


def cases(phase, f, cuts=None):
    codes = sorted(
        {
            c
            for c in f.cmap
            if (
                (32 < c < 127 and chr(c).isalnum())
                or (0x391 <= c <= 0x3FF and ud.category(chr(c)).startswith("L"))
                or (0x2100 <= c < 0x2150 and ud.category(chr(c)) == "Lu")
                or 0x1D400 <= c <= 0x1D7FF
            )
        }
        | {
            0x210E,
            0x210F,
            0x2113,
            0x212F,
            0x2202,
            0x2207,
            0x221E,
            0x2205,
            0x222B,
            0x220F,
            0x2211,
            0x2297,
            0x2200,
            0x2203,
            0x22C0,
            0x22C1,
            0x222A,
            0x2229,
            0x22C3,
            0x22C2,
            0x222C,
            0x2230,
            0x2032,
            0x2020,
            0x27E9,
            0x5D,
            0x7D,
            0x29,
            0x2309,
            0x230B,
        }
    )
    probe = list(
        dict.fromkeys(
            [italic(c) for c in "ijnkmltfpgqhxuryWVATLXJYFIKMPQOZ"]
            + [ord(c) for c in "01234579+*=()ABCWTXIKVYfj"]
            + [
                0x1D6FC,
                0x1D70B,
                0x1D714,
                0x1D703,
                0x1D709,
                0x1D6FD,
                0x1D6FE,
                0x1D6FF,
                0x1D700,
                0x1D701,
                0x1D702,
                0x1D704,
                0x1D712,
                0x1D70C,
                0x1D713,
                0x2032,
                0x221E,
                0x2202,
                0x2212,
                0x2113,
                0x211D,
                0x2124,
                0x1D53D,
                0x1D49C,
                0x1D4AA,
                0x1D4BB,
                0x1D400,
                0x1D43D,
                0x1D483,
                0x1D487,
                0x1D473,
                0x1D486,
                0x1D48B,
                0x1D490,
                0x1D46B,
            ]
        )
    )

    def char(code):
        assert code in f.cmap, hex(code)
        return '\\Umathchar0 0 "%X ' % code

    if phase == 2:
        probe = (
            [italic(c) for c in "abcedosvzBCDEGHNRSU"]
            + [ord(c) for c in "6DHLNOPYZhtpsjilmnrq"]
            + [
                0x1D7D9,
                0x1D4C1,
                0x1D4BB,
                0x1D7E2,
                0x212C,
                0x1D51E,
                0x1D517,
                0x1D50D,
                0x1D50B,
                0x1D4DE,
                0x1D506,
                0x1D405,
                0x1D40D,
                0x1D470,
                0x1D44E,
                0x1D481,
                0x1D483,
                0x1D485,
                0x1D487,
                0x1D489,
                0x1D490,
                0x1D6E2,
                0x1D6F7,
                0x1D6E4,
                0x1D6EC,
                0x1D71C,
                0x1D73C,
                0x1D70D,
                0x1D70E,
                0x1D70F,
                0x1D711,
                0x1D715,
                0x1D719,
                0x1D71B,
                0x2135,
                0x2136,
                0x2137,
                0x2606,
                0x2661,
            ]
        )
        probe = [x for x in dict.fromkeys(probe) if x in f.cmap]
    if phase == 4:
        # Symbols used as tensor indices, duals, adjoints and labelled variables.
        marks = "†‡*∗⋆★☆⋄◇∘⨯⊤⊥⊙⊕⊗♣♥♠♦♢♧♡♤∧∨⚬∘⊛⋅▸↗↘⋈∙≡±∓×÷≤≥<>=∼≃≅→←↔⇒⇐⇔↪↠↑↓∂∇∀∃∩∪⊔⊓∫∑∏∞∅∈∋ℵℶℷℸ℘ℓ℧ℑℜℏℇ℀⌈⌉⌊⌋‖|⋯…⋮⋱ℂℍℕℙℚℝℤⅈⅉⅆℯ℘₪£¥€%#&:;.,!?‘’“”⁎⁑'′″‴⁗‵‶‷♭♯♮✓✗♁☀○●▲△▽▼◆□■⊞⊠ℱℛ𝒪∖∝≠≫≪⋖⋗⊆⊇⊂⊃⊸⋏⋎⟂⊟⟨⟩⟦⟧⟪⟫❨❩⨀⨁⨂∐↺↻↙↖⟶↽⇀★§¶"
        probe = [ord(m) for m in dict.fromkeys(marks) if ord(m) in f.cmap]
    if phase == 3:
        # Permute the paired subscript through all codes for every base.
        if cuts == "count":
            yield len(codes)
            return
        for p, c in enumerate(codes):
            if cuts and not cuts[0] <= p < cuts[1]: continue
            g = char(c)
            for j, k in enumerate(codes):
                t = char(k)
                w = char(codes[(j + 183 + p) % len(codes)])
                for label, style in (("", ""), ("s", "\\scriptstyle ")):
                    yield label + "u", style + g + "^" + t
                    yield label + "d", style + g + "_" + t
                    yield label + "p", style + g + "^" + t + "_" + w
        return
    for p, c in enumerate(codes):
        g = char(c)
        for j, k in enumerate(probe):
            t = char(k)
            yield "u", g + "^" + t
            yield "d", g + "_" + t
            yield "p", g + "^" + t + "_" + char(probe[(j * 17 + 3 + p) % len(probe)])
            if j % 3 == 0:
                yield (
                    "s",
                    "\\scriptstyle "
                    + g
                    + "^"
                    + t
                    + "_"
                    + char(probe[(j * 13 + 6 + p) % len(probe)]),
                )
        for suf in [
            "_i^2",
            "_j^k",
            "_n^{k+1}",
            "_{i_j}^{m^2}",
            "^{{T_i}}_{a^j}",
            "^{\\prime\\prime}_i",
            "_{j^2}^{k_l}",
            "_i^{\\infty}",
            "_{i}^{2}f",
            "^{j}_{i}V",
            "^f_iT",
            "_j^iA",
        ]:
            yield "n", g + suf


def examples(phase):
    letter = [c for c in string.ascii_letters] + [
        chr(92) + s
        for s in "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi pi rho sigma tau upsilon phi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega varepsilon vartheta varpi varrho varsigma varphi partial ell hbar infty".split()
    ]
    other = [
        chr(92) + s
        for s in "int iint iiint oint sum prod coprod bigcup bigcap bigwedge bigvee bigoplus bigotimes bigodot biguplus bigsqcup".split()
    ]
    scripts = [
        "i",
        "j",
        "k",
        "m",
        "n",
        "r",
        "s",
        "t",
        "0",
        "1",
        "2",
        "3",
        "f",
        "T",
        "W",
        "V",
        r"\alpha",
        r"\beta",
        r"\gamma",
        r"\phi",
        r"\prime",
        r"\ast",
        r"\infty",
        r"\star",
        "n+1",
        "i_j",
        "j^2",
        r"\dagger",
        r"\vee",
        r"\circ",
        r"\bullet",
        r"\ell",
    ]
    for idx, l in enumerate(letter):
        for i, upper in enumerate(scripts):
            below = scripts[(i * 13 + 7 + idx) % len(scripts)]
            for sty in ["", "\\textstyle ", "\\scriptstyle "]:
                for accent in [
                    "",
                    "\\hat",
                    "\\tilde",
                    "\\bar",
                    "\\vec",
                    "\\dot",
                    "\\widehat",
                    "\\widetilde",
                ]:
                    # Real macro calls in ordinary grouped alphabets with double indices.
                    term = accent + "{" + l + "}" if accent else l + " "
                    yield (
                        "variable" if not accent else accent[1:],
                        sty + term + "_{" + below + "}^{" + upper + "}",
                    )
    for j, l in enumerate(other):
        for i, upper in enumerate(scripts):
            for lower in scripts:
                for sty in ["", "\\textstyle ", "\\scriptstyle "]:
                    for placement in ["\\limits", "\\nolimits"]:
                        yield (
                            "operator-" + placement[1:],
                            sty + l + placement + "_{" + lower + "}^{" + upper + "}",
                        )
    for i, l in enumerate(letter):
        body = [
            l,
            r"\frac{" + l + "}{m}",
            r"\sum_{s=0}^n " + l + "_s",
            r"\frac{1}{1+\frac{1}{" + l + "}}",
        ]
        for j, b in enumerate(body):
            for n in ["2", "p", "n", "3", "m", "a", "k+1", "n^2"]:
                for sty in ["", "\\textstyle ", "\\scriptstyle "]:
                    yield "root", sty + "\\sqrt[" + n + "]{" + b + "}"
                    yield "delim", sty + "\\left(" + b + "\\right)_{" + n + "}^{j}"


def extra(phase):
    letters = list(string.ascii_letters) + [
        chr(92) + s
        for s in "alpha beta gamma zeta theta xi pi rho phi psi omega Gamma Delta Theta Sigma Phi Omega varepsilon vartheta varpi varrho varphi partial ell hbar".split()
    ]
    accents = [chr(92) + s for s in "hat bar vec dot tilde widehat widetilde".split()]
    upper = [
        "i",
        "j",
        "m",
        "n",
        "0",
        "2",
        "f",
        "T",
        "W",
        "V",
        r"\alpha",
        r"\gamma",
        r"\prime",
        r"\ast",
        r"\infty",
        r"\star",
        "i_j",
        "j^2",
        r"\dagger",
        r"\vee",
    ]
    for p, a in enumerate(accents):
        for j, l in enumerate(letters):
            g = a + "{" + l + "}"
            for k, c in enumerate(upper):
                h = "^{" + c + "}"
                yield "one", g + h
                yield "one-small", "\\scriptstyle " + g + h
                yield "nested", "A_{" + g + h + "}"
                yield "twice", "B_{" + g + h + "_{k}}^{2}"
                yield "following", g + h + "T"
                if k % 4 == 0:
                    yield "multiple", a + "{" + l + " f}" + h + "_{j}"
                    yield "nested2", "A^{" + g + h + "_{i}}_{j}"
    other = [chr(92) + s for s in "int iint iiint oint".split()]
    for op in other:
        for l in letters:
            for u in ["i_j", "i_{k^2}", "j_2", "T_{j}", "W_{k}", "n_{i_j}", "1", "f", "j"]:
                for sty in ["", "\\textstyle ", "\\scriptstyle "]:
                    yield "bounds", sty + op + "\\nolimits_{" + l + "}^{" + u + "}"


def suite(name, font):
    if name == "ell":
        for size in ("",r"\scriptstyle "):
            for base in [r"\ell",r"\hbar",r"\wp",r"\partial",r"\nabla",r"\alpha",r"\symtt{m}",r"\symbf{S}"]:
                for idx in ["i","j","k","2","T","V","W","f",r"\ell",r"\chi",r"\phi",r"\alpha",r"\Gamma",r"i_j",r"j^2"]:
                    for pattern in ["^X","_X","^X_{j}","_X^{2}"]:
                        yield "script",size+base+pattern.replace("X","{"+idx+"}")
                    for cmd in (r"\hat",r"\widetilde",r"\vec",r"\bar"):
                        yield "accent",size+cmd+"{"+base+"}^{"+idx+"}_{i}"
            for base in list(string.ascii_letters)+[r"\mathbb{Q}",r"\overline{\mathbb{Q}}",r"\ell",r"\hbar",r"\chi"]:
                for pattern in (r"_{\ell}",r"^{\ell}",r"_{i_\ell}^{j^\ell}",r"^{\ell_i}_{\ell^2}"):
                    yield "ell",size+base+pattern
        return
    if name == "terminals":
        for base in [r"\sym"+style+"{"+c+"}" for c in "CGSs" for style in ("up","it","bfup","bfit")]+[r"\zeta",r"\mathcal{I}"]:
            for e in ["i","j","f","C","G","S","s","T","V","W","2",r"\zeta",r"\symup{C}",r"\symbfup{S}",r"i_{j}"]:
                for cmd in ("",r"\scriptstyle "):
                    for fmt in ["^X","_X","^X_{j}","_X^{2}"]:
                        yield "script",cmd+base+fmt.replace("X","{"+e+"}")
                    for a in (r"\hat",r"\widetilde",r"\bar"):
                        yield "accent",cmd+a+"{"+base+"}^{"+e+"}_{i}"
        return
    if name == "commands":
        yield from examples(1)
    elif name == "nested":
        yield from extra(1)
    elif name == "quick":
        # Fast regression sample, not included in the full run count.
        for expr in [
            r"\hat{f}^2_i",
            r"\hbar_i^2",
            r"\widehat f_k^W",
            r"\oint\nolimits_{V}^{i_j}\omega",
            r"\widetilde{\ell}_1^{i_j}",
            r"\vec i_W^\dagger",
            r"\sqrt[n]{\frac{1}{3}}",
            r"X^{j_\ell}_{i^2}",
            r"V_{\symsfup{l}}\Gamma",
            r"V_{\symsfup{i}}\symbfup{D}",
            r"V_{\symsfup{l}}\symbfup{Y}",
            r"\symbfit{V}_{\symsfup{I}}\symbfup{Y}",
            r"\scriptstyle V_{\symsfup{l}}\Gamma",
            r"\scriptstyle V_{\symsfup{i}}\symbfup{Y}",
            r"\scriptstyle V_{\symbfsfup{i}}\symbfit{\Upsilon}",
            r"M_{\symfrak{p}}^{\symfrak{m}}",
            r"\mathfrak{m}_{A_{\mathfrak{p}}}",
            r"\symfrak{M}_{\imath}^{\jmath}",
            r"\symfrak{M}_{\jmath}^{\imath}",
        ]:
            yield name, expr
    else:
        yield from cases(dict(grid=3, latin=1, other=2, symbols=4)[name], font)


def paths(font, filename):
    gs = font.getGlyphSet()
    with filename.open("w") as out:
        for i, name in enumerate(font.getGlyphOrder()):
            pen = RecordingPen()
            gs[name].draw(pen)
            row = [str(i)]
            for op, pts in pen.value:
                row.append(
                    {
                        "moveTo": "M",
                        "lineTo": "L",
                        "curveTo": "C",
                        "closePath": "Z",
                        "endPath": "Z",
                    }[op]
                )
                row.extend(str(x) for pt in pts for x in pt)
            print(" ".join(row), file=out)


def worker(args):
    temp, index, engine = args
    name = "batch" + str(index)
    subprocess.run(
        ["lualatex", "-halt-on-error", "-interaction=batchmode", name + ".tex"],
        cwd=temp,
        check=True,
    )
    stats = {"pairs": 0, "contacts": 0, "min_gap": 110.0, "close": []}
    with (temp / (name + ".csv")).open() as src:
        with subprocess.Popen(
            [str(engine), "outlines.txt"],
            cwd=temp,
            stdin=src,
            stdout=subprocess.PIPE,
            text=True,
        ) as proc:
            rows = csv.reader(proc.stdout)
            assert next(rows)[9] == "gap"
            for row in rows:
                gap = float(row[9])
                stats["pairs"] += 1
                stats["contacts"] += int(gap == 0.0)
                if gap < 16 and len(stats["close"]) < 10: stats["close"].append(row)
                if gap < stats["min_gap"]:
                    stats["min_gap"] = gap
                    stats["case"] = int(row[0])
            if proc.wait():
                raise RuntimeError("Outline measurement failed")
    return stats


def check(opts, tmp, engine, font, name):
    preamble = r"""\documentclass[10pt]{article}
\usepackage{amsmath,unicode-math}
\input{IntreccioMath-Setup.tex}
\setmathfont[Path=./]{IntreccioMath-Regular.otf}
\tracinglostchars=3
\begin{document}
\directlua{outfile="batchINDEX.csv" dofile("measure.lua")}
"""
    if opts.points != 10:
        preamble += r"\fontsize{%.6fpt}{%.6fpt}\selectfont" % (
            opts.points, opts.points * 1.3
        ) + "\n"
    batches = []
    for i in range(opts.jobs):
        dst = (tmp / f"batch{i}.tex").open("w", encoding="utf-8")
        dst.write(preamble.replace("INDEX", str(i)))
        batches.append(dst)
    for j, (_, expr) in enumerate(suite(name, font)):
        batches[j % opts.jobs].write(
            r"\setbox0=\hbox{$\displaystyle "
            + expr
            + r"$}\directlua{measure("
            + str(j)
            + ")}\n"
        )
    for dst in batches:
        dst.write("\\directlua{done()}\\end{document}\n")
        dst.close()
    nt = j + 1
    print(f"{name} • {nt:,} expressions", flush=True)
    work = [(tmp, i, engine) for i in range(opts.jobs)]
    with ThreadPoolExecutor(max_workers=opts.jobs) as pool:
        rows = list(pool.map(worker, work))
    best = min(rows, key=lambda d: d["min_gap"])
    count = sum(d["pairs"] for d in rows)
    hits = sum(d["contacts"] for d in rows)
    print(
        f"{name} • {count:,} measured pairs, {hits:,} contacts, "
        f"minimum {best['min_gap']:.3f} per 1,000 at case {best.get('case', '–')}",
        flush=True,
    )
    for sub in rows:
        for pair in sub["close"]:
            print("gap under 16", name, *pair, flush=True)
    return nt, count, hits


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("release", type=Path, help="Intreccio release folder")
    p.add_argument("--suite", default="quick", choices=(*SUITES, "all", "settings"))
    p.add_argument("--jobs", default=2, type=int, choices=range(1, 9))
    p.add_argument("--points",type=float,default=10.0,help="TeX text size in points")
    o = p.parse_args()
    if not 5 <= o.points <= 60:
        p.error("Select a size between 5 and 60 points")
    runs = SUITES[1:] if o.suite == "all" else [o.suite]
    if o.suite == "settings":
        runs = ["commands", "nested"]
    with tempfile.TemporaryDirectory(prefix="intreccio-check-") as tmp_name:
        tmp = Path(tmp_name).resolve()
        engine = tmp / "mathdist"
        subprocess.run(
            [
                os.environ.get("CXX", "c++"),
                "-std=c++17",
                "-O3",
                "-DINTRECCIO_EM_SP=" + str(round(65536 * o.points)),
                str(HERE / "mathdist.cpp"),
                "-o",
                str(engine),
            ],
            check=True,
        )
        shutil.copy2(HERE / "measure.lua", tmp)
        shutil.copy2(o.release / "samples/IntreccioMath-Setup.tex", tmp)
        path = tmp / "IntreccioMath-Regular.otf"
        shutil.copy2(o.release / "build/otf" / path.name, path)
        tt = TTFont(path)
        if tt["head"].unitsPerEm != 1000 or tt["maxp"].numGlyphs > 9000:
            raise ValueError("This check expects a 1,000-unit em and at most 9,000 glyphs")
        paths(tt, tmp / "outlines.txt")
        data = SimpleNamespace(cmap=tt.getBestCmap())
        results = [check(o, tmp, engine, data, s) for s in runs]
        n, pairs, hits = map(sum, zip(*results))
        print(f"Total • {n:,} expressions, {pairs:,} glyph pairs, {hits:,} contacts")
        return int(hits != 0)


if __name__ == "__main__":
    raise SystemExit(main())
