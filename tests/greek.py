"""Test monotonic Greek, shared serif drawings and small math sizes."""
from io import BytesIO
from math import atan, degrees
from statistics import median
from pathlib import Path
from unicodedata import normalize
import json
import sys

from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
import uharfbuzz as hb


STYLES = {"Regular": 0, "Italic": 0x1D6E2, "Bold": 0x1D6A8, "BoldItalic": 0x1D71C}
VOWELS = "ΆΈΉΊΌΎΏΐΪΫάέήίΰϊϋόύώ"
WORDS = ("ΓΑ", "ΤΑ", "Θεωρία", "Άλγεβρα", "Μαΐου", "αϋπνία", "Πράξη",
         "συμμετρία", "φωνή", "λέξη", "ξένος", "γλώσσα", "ωμέγα", "κόσμος",
         "ά έ ή ί ό ύ ώ ϊ ϋ ΐ ΰ", "Ά Έ Ή Ί Ό Ύ Ώ Ϊ Ϋ", "΄ ΅ ; ·")


def outline(gs, name):
    pen = RecordingPen()
    gs[name].draw(pen)
    x, y = pen.value[0][1][0]
    pen = RecordingPen()
    gs[name].draw(TransformPen(pen, (1, 0, 0, 1, -x, -y)))
    return pen.value


def slant(gs, name, expected):
    """Estimate the body slant on long, straight stem edges."""
    angles = []
    first = last = None
    for cmd, points in outline(gs, name):
        if cmd == "moveTo":
            first = last = points[0]
            continue
        point = first if cmd == "closePath" else points[-1]
        if cmd in ("lineTo", "closePath"):
            dx, dy = point[0] - last[0], point[1] - last[1]
            if abs(dy) > 200:
                angle = degrees(atan(dx / dy))
                if abs(angle - expected) < 5:
                    angles.append(angle)
        last = point
    assert angles, name
    return median(angles)


def run(font, text, kern=True):
    b = hb.Buffer()
    b.add_str(text)
    b.direction, b.language, b.script = "ltr", "el", "Grek"
    hb.shape(font, b, {"kern": kern})
    assert all(i.codepoint for i in b.glyph_infos), text
    return tuple((i.codepoint, p.x_advance, p.x_offset, p.y_offset)
                 for i, p in zip(b.glyph_infos, b.glyph_positions))


def check(root):
    order = json.loads((root / "src/MathText.json").read_text(encoding="utf8"))["greek"]
    with TTFont(root / "build/otf/IntreccioMath-Regular.otf") as math:
        mc, mg = math.getBestCmap(), math.getGlyphSet()
        assert mc[ord("Ϋ")] != mc[ord("Ÿ")]
        for style, start in STYLES.items():
            target = 10 if "Italic" in style else 0
            for suffix in ("", ".s", ".ss"):
                angles = []
                for ch in "ΓΠΦΨβηιμρϕψ":
                    name = mc[start + order.index(ch) if start else ord(ch)]
                    angles.append(slant(mg, name + suffix, target))
                assert abs(median(angles) - target) < 0.3, (style, suffix, angles)
                assert all(abs(a - target) < 1.5 for a in angles), (style, suffix)
            records = []
            for folder, suffix in (("otf", "otf"), ("web", "woff2")):
                path = root / "build" / folder / f"Intreccio-{style}.{suffix}"
                with TTFont(path) as face:
                    tc, gs = face.getBestCmap(), face.getGlyphSet()
                    assert tc[ord("Ϋ")] != tc[ord("Ÿ")]
                    for i, ch in enumerate(order):
                        if ch in "∇∂":
                            continue
                        n = mc[start+i if start else ord(ch)]
                        assert outline(gs, tc[ord(ch)]) == outline(mg, n), (path, ch)
                        if ch.islower() or ch in "ΓΔΘΛΞΠϴΣΥΦΨΩ":
                            assert n + ".s" in mg and n + ".ss" in mg, n
                    face.flavor = None
                    data = BytesIO()
                    face.save(data)
                    font = hb.Font(hb.Face(data.getvalue()))
                    runs = {}
                    for word in (*VOWELS, *WORDS):
                        result = run(font, word)
                        assert run(font, normalize("NFD", word)) == result, (path, word)
                        if word in VOWELS and len(word) == 1:
                            assert len(result) == 1, (path, word)
                        runs[word] = result
                    assert runs["ΓΑ"] != run(font, "ΓΑ", False), path
                    records.append(runs)
            assert records[0] == records[1], style
            print(style, "passed Greek shaping and outline checks")


if __name__ == "__main__":
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
