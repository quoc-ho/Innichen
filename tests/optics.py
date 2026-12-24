"""Check italic pair classes and the optical alternates used in indices."""
from io import BytesIO
from itertools import product
from pathlib import Path
import sys
from unicodedata import normalize

from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont
import uharfbuzz as hb


def font_for_shaping(tt):
    """Shape both web and desktop fonts through the same SFNT path."""
    data = BytesIO()
    tt.flavor = None
    tt.save(data)
    return hb.Font(hb.Face(data.getvalue()))


def shape(font, word, script="Latn", **features):
    buf = hb.Buffer()
    buf.add_str(word)
    buf.guess_segment_properties()
    buf.script = script
    hb.shape(font, buf, features)
    assert all(i.codepoint for i in buf.glyph_infos), word
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset)
            for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def italic(root, style, ordinary, stroked):
    # Each group shares the same right profile at the height of s.
    target = {}
    for letters, k in [("oòóôõöōŏőȫȭȯȱọỏốồổỗộ", ordinary),
                       ("ơớờởỡợ", -39), ("ø", stroked), ("ǿ", -19)]:
        for left, right in product(letters, "sśŝşšș"):
            target[left + right] = k
    assert len(target) == 168
    # Check both sides of s and the stem rhythm in lilies.
    regular, bold = (
        {"us": -10, "si": -15, "is": 1, "so": -34, "su": -19, "ss": -36,
         "il": -7, "li": -24, "sl": -33, "ls": -7, "gs": -62, "rs": -46},
        {"us": 1, "si": -7, "is": 9, "so": -28, "su": -9, "ss": -34,
         "il": -5, "li": -21, "sl": -32, "ls": 0, "gs": -56, "rs": -44},
    )
    target.update(regular if style == "Italic" else bold)
    for folder, ext in [("otf", "otf"), ("web", "woff2")]:
        with TTFont(root / "build" / folder / f"Intreccio-{style}.{ext}") as tt:
            font = font_for_shaping(tt)
        runs = {}
        for word, expected in target.items():
            run = shape(font, word)
            assert len(run) == 2 and run == shape(font, normalize("NFD", word)), (style, word)
            plain = shape(font, word, kern=False)
            delta = sum(q[1] for q in run) - sum(q[1] for q in plain)
            assert delta == expected, (style, word, expected, delta)
            runs[word] = run
        # The ordinary neighbors of s must retain both adjustments in a word.
        for left, middle, right in product("gilors", "sśŝşšș", "ilosu"):
            word = left + middle + right
            run = shape(font, word)
            assert len(run) == 3 and run == shape(font, normalize("NFD", word)), (style, word)
            first = shape(font, word[:2])
            last = shape(font, word[1:])
            assert run == first[:1] + last, (style, word, run)
            runs[word] = run
        if ext == "otf":
            desktop = runs
        else:
            assert desktop == runs, style
    print(style, len(target), "pairs and", len(desktop) - len(target),
          "triples passed in OTF and WOFF2, NFC and NFD")


def paths(gs, name):
    pen = RecordingPen()
    gs[name].draw(pen)
    contours = []
    current = []
    for op, args in pen.value:
        current.append((op, args))
        if op == "closePath":
            contours.append(current)
            current = []
    assert not current
    return contours


def indices(root):
    fraktur = "𝔄𝔅ℭ𝔇𝔈𝔉𝔊ℌℑ𝔍𝔎𝔏𝔐𝔑𝔒𝔓𝔔ℜ𝔖𝔗𝔘𝔙𝔚𝔛𝔜ℨ"
    fraktur += "".join(map(chr, range(0x1D51E, 0x1D538)))
    letters = fraktur + "𝖨𝗂𝗅𝚤𝚥"
    assert len(set(letters)) == 57
    with TTFont(root / "build" / "otf" / "IntreccioMath-Regular.otf") as tt:
        font = font_for_shaping(tt)
        gs = tt.getGlyphSet()
        cmap = tt.getBestCmap()
        for c in letters:
            names = []
            for level, suffix in enumerate(("", ".s", ".ss")):
                run = shape(font, c, "Math", ssty=level)
                assert len(run) == 1
                name = tt.getGlyphName(run[0][0])
                assert name == cmap[ord(c)] + suffix, (c, name)
                names.append(name)
            widths = [tt["hmtx"][name][0] for name in names]
            assert widths[0] < widths[1] < widths[2], (c, widths)
            if c in fraktur:
                drawings = [paths(gs, n) for n in names]
                assert drawings[0] != drawings[1] != drawings[2], names
        # Large surrounding text can select a full-size glyph inside a
        # subscript. Include its receiving kern in the horizontal budget.
        for c in "𝖨𝗂𝗅𝚤":
            gid = tt.getGlyphID(cmap[ord(c)])
            advance = font.get_glyph_h_advance(gid)
            for height in (-100, 0, 250, 500):
                kern = font.get_math_glyph_kerning(gid, hb.OTMathKern.TOP_LEFT, height)
                assert 254 <= advance + kern <= 256, (c, height, advance, kern)
        for dotless, dotted in [("𝚤", "𝑖"), ("𝚥", "𝑗")]:
            for suffix in (".s", ".ss"):
                bare = paths(gs, cmap[ord(dotless)] + suffix)
                full = paths(gs, cmap[ord(dotted)] + suffix)
                assert len(bare) == 1 and len(full) == 2 and bare[0] in full
    print("Math passed for 57 letters in three sizes and four shared stems")


if __name__ == "__main__":
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    italic(root, "Italic", -43, -25)
    italic(root, "BoldItalic", -39, -26)
    indices(root)
