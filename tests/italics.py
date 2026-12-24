"""Verify both italic text weights in desktop, web and optional LuaLaTeX runs."""
import argparse
from io import BytesIO
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from unicodedata import normalize

from fontTools.ttLib import TTFont
import uharfbuzz as hb

# Nominal space and unbroken specimen passage, in design units.
GOALS = {"Italic": (222, 76986), "BoldItalic": (236, 83701)}
PASSAGE = (
    "From the middle of the footbridge you can see three islands. "
    "The nearest is almost level with the water. At high tide only a fringe "
    "of grass remains, and the white birds that gather there seem to be "
    "standing on the sea."
)
WORDS = (
    "il li ill lilies listless", "songs wings roofs succession", "şșs ểš ǿś ớŝ",
    "os us si is so su ss", "music inside a house", "sśŝşšș", "ısı ūs sí șu",
    "A bridge in the morning light", "Almost home", "Theorem", "minimum",
    "recreation", "first office", "o’clock", "a valley in Wales", "Venice",
    "Thị trấn nhỏ bên sông", "Thuyền về bến", "không thường", "tổ ốc thông",
    "Thương nhớ", "traveller", "deft", "ff fb fj ft ffi ffl ffk",
    "A quiet evening", "bên kia sông", "Tôi yêu tiếng Việt",
    "We went back by the bridge at dusk", "re ra to te os om po un tt ll",
    "Twice Yo To Vo Te We", "finest effect", "abc def ghi", "a a",
)


def shape(font, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = "en"
    hb.shape(font, buf)
    assert all(i.codepoint for i in buf.glyph_infos), text
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset)
            for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def width(run):
    return sum(g[1] for g in run)


def check_fonts(root):
    widths = {}
    for style, (space, passage) in GOALS.items():
        for directory, ext in (("otf", "otf"), ("web", "woff2")):
            source = root / "build" / directory / f"Intreccio-{style}.{ext}"
            with TTFont(source) as font:
                assert font["head"].unitsPerEm == 1000
                for cp in (0x20, 0xA0):
                    assert font["hmtx"][font.getBestCmap()[cp]][0] == space
                font.flavor = None
                data = BytesIO()
                font.save(data)
            face = hb.Font(hb.Face(data.getvalue()))
            runs = {w: shape(face, w) for w in (*WORDS, PASSAGE)}
            for w, run in runs.items():
                assert shape(face, normalize("NFD", w)) == run, (source, w)
                assert width(shape(face, w.replace(" ", "\xa0"))) == width(run)
                widths[style, w] = width(run)
            assert widths[style, PASSAGE] == passage, (style, widths[style, PASSAGE])
            if ext == "otf":
                desktop = runs
            else:
                assert desktop == runs, style
        print(style, "passed for OTF, WOFF2, spaces and Unicode normalization")
    return widths


def check_tex(root, widths, directory):
    src = [r"\documentclass{article}\usepackage{fontspec}", r"\tracinglostchars=3"]
    engines = ("Node", "HarfBuzz")
    for style in GOALS:
        filename = f"Intreccio-{style}.otf"
        shutil.copyfile(root / "build" / "otf" / filename, directory / filename)
        for engine in engines:
            src.append(r"\newfontfamily\x%s%s[Path=./,Renderer=%s]{%s}"
                       % (engine, style, engine, filename))
    src.extend((r"\begin{document}", r"\frenchspacing"))
    records = []
    for engine in engines:
        for style in GOALS:
            src.append(r"{\x%s%s\fontsize{10}{12}\selectfont" % (engine, style))
            for text in WORDS:
                src.append(r"\setbox0=\hbox{%s}\typeout{MEASURE %d \number\wd0}"
                           % (text, len(records)))
                records.append((engine, style, text))
            src.append("}")
    src.append(r"\end{document}")
    (directory / "width.tex").write_text("\n".join(src), encoding="utf-8")
    proc = subprocess.run(["lualatex", "-interaction=nonstopmode", "-halt-on-error",
                           "width.tex"], cwd=directory, stdout=subprocess.PIPE)
    if proc.returncode:
        raise RuntimeError(proc.stdout.decode(errors="replace")[-2000:])
    log = (directory / "width.log").read_text(encoding="utf-8", errors="replace")
    values = re.findall(r"MEASURE (\d+) (\d+)", log)
    assert [int(i) for i, _ in values] == list(range(len(records)))
    for i, value in values:
        engine, style, text = records[int(i)]
        # Convert scaled points at 10 pt to thousandths of an em.
        error = int(value) * 1000 / (10 * 65536) - widths[style, text]
        assert abs(error) <= .25, (engine, style, text, error)
    print(len(values), "LuaLaTeX width checks passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="top of the full distribution")
    parser.add_argument("--tex", action="store_true", help="also run LuaLaTeX")
    args = parser.parse_args()
    measured = check_fonts(args.root)
    if args.tex:
        with tempfile.TemporaryDirectory() as folder:
            check_tex(args.root, measured, Path(folder))
