"""Measure letter weight, slant, terminal height and the Th join in the four text cuts."""
from math import atan, degrees
from pathlib import Path
from statistics import median
from string import ascii_letters

import numpy as np
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.ttLib import TTFont

BASE = Path(__file__).resolve().parents[1] / "build" / "otf"
STYLES = ("Regular", "Italic", "Bold", "BoldItalic")


def contours(glyph):
    pen = RecordingPen()
    glyph.draw(pen)
    return pen.value


def edges(ops):
    """Return chord endpoints at 128 intervals per cubic."""
    lines = []
    t = np.linspace(0, 1, 129)[:, None]
    u = 1 - t
    for op, pts in ops:
        if op == "moveTo":
            first = prev = np.array(pts[0])
            continue
        if op == "curveTo":
            a, b, end = np.array(pts)
            p = u**3*prev + 3*t*u**2*a + 3*t**2*u*b + t**3*end
        else:
            end = first if op == "closePath" else np.array(pts[0])
            p = np.array([prev, end])
        lines.extend(zip(p[:-1], p[1:]))
        prev = end
    return np.array(lines)


def sections(edges, y):
    lo, hi = edges[:, 0], edges[:, 1]
    keep = (lo[:, 1] <= y) != (hi[:, 1] <= y)
    x, y0 = lo[keep].T
    x1, y1 = hi[keep].T
    return np.sort(x + (y-y0)*(x1-x)/(y1-y0)).reshape((-1, 2))


def stems(edge, low, high, i=0):
    ys = np.arange(low, high, 2) + .5
    vals = np.array([sections(edge, y)[i] for y in ys])
    widths = vals[:, 1] - vals[:, 0]
    centers = np.mean(vals, axis=1)
    slope = np.polyfit(ys, centers, 1)[0]
    return float(median(widths)), degrees(atan(slope))


def bowl_angle(edge):
    """Inclination between lower and upper bands, ignoring dots and accents."""
    def center(start):
        rows = [sections(edge, y) for y in np.arange(start, start + 80) + .5]
        return np.mean([(row[0, 0] + row[-1, 1]) / 2 for row in rows])

    return degrees(atan((center(335) - center(15)) / 320))


def check_short_stems(glyphs, names, label):
    """Sample the body only. A dot, shoulder or entry can bias the axis."""
    measures = [stems(edges(contours(glyphs[n])), 120, 300) for n in names]
    widths, angles = np.array(measures).T
    assert max(abs(angles - 10)) < .08, (label, names, angles)
    assert np.ptp(widths) < .6, (label, names, widths)
    print(label, "body angles", angles.round(3).tolist(),
          "widths", widths.round(2).tolist())


def check_tangent(previous, current, label):
    """Compare the incoming and outgoing handles at a smooth cubic join."""
    a, p, b = map(np.array, (previous[1], previous[2], current[0]))
    u, v = p - a, b - p
    turn = degrees(np.arctan2(u[0]*v[1] - u[1]*v[0], u @ v))
    assert abs(turn) < .6, (label, p, turn)


def check_ligatures(glyphs, style):
    """Check the last stem below the crossbar and the curves above it."""
    for name in ("fi", "fl", "ffi", "ffl"):
        ops = contours(glyphs[name])
        width, angle = stems(edges(ops), 125, 280, -1)
        ref, _ = stems(edges(contours(glyphs[name[-1]])), 125, 280)
        assert abs(angle - 10) < .1 and abs(width - ref) < 1, (style, name, angle, width)
        for (left, a), (right, b) in zip(ops, ops[1:]):
            if left == right == "curveTo" and a[2][1] > 665:
                check_tangent(a, b, (style, name))


def check_s_balance(glyph, label):
    """Check ink distribution, span after removing the slant, and smooth joins."""
    ops = contours(glyph)
    edge = edges(ops)
    x, y = edge.reshape(-1, 2).T
    middle = (y.min() + y.max()) / 2
    deskewed = x - np.tan(np.radians(10)) * y
    span = np.ptp(deskewed[y >= middle]) / np.ptp(deskewed[y <= middle])
    # Integrate strips of ink at half-unit offsets through both lobes.
    rows = np.arange(y.min(), y.max()) + .5
    ink = np.array([np.diff(sections(edge, h), axis=1).sum() for h in rows])
    ratio = ink[rows > middle].sum() / ink[rows < middle].sum()
    assert .94 < ratio < .98 and .96 < span < 1, (label, ratio, span)

    curves = [points for op, points in ops if op == "curveTo"]
    assert len(curves) == len(ops) - 2 and curves[-1][-1] == ops[0][1][0]
    for previous, current in zip(curves[-1:] + curves[:-1], curves):
        check_tangent(previous, current, label)
    print(label, "upper/lower ink and span", round(ratio, 3), round(span, 3))


def check(style):
    tt = TTFont(BASE / f"Intreccio-{style}.otf")
    glyphs = tt.getGlyphSet()
    out = {c: contours(glyphs[c]) for c in "Thiulnmdbkpo"}
    out["Th"] = contours(glyphs["T_h"])
    strokes = {c: edges(z) for c, z in out.items()}
    angle = 10 if "Italic" in style else 0
    if angle:
        check_short_stems(glyphs, ("i", "l", "u", "iogonek", "dotlessi", "uogonek", "uni01B0"), style)
        check_ligatures(glyphs, style)
        check_s_balance(glyphs["s"], style)
        reference = bowl_angle(strokes["o"])
        s_angle = bowl_angle(edges(contours(glyphs["s"])))
        for name in ("s", "sacute", "scircumflex", "scaron", "scedilla", "uni0219"):
            lean = bowl_angle(edges(contours(glyphs[name])))
            assert abs(lean - reference) < .25, (style, name, lean, reference)
        print(style, "s and o bowl angles", round(s_angle, 2), round(reference, 2))
    # Compare both stems above the arch, below the new bracket.
    sta, stb = stems(strokes["T"], 160, 485), stems(strokes["Th"], 160, 485)
    asc, asc2 = stems(strokes["h"], 451, 480), stems(strokes["Th"], 451, 480, 1)
    assert np.allclose(sta, stb)
    assert abs(asc2[1]-angle) < .25 and abs(asc[0]-asc2[0]) < 1.5
    assert all(abs(stems(strokes[n], 462, 565)[1]-angle) < .1 for n in "lhbkd")
    upper = {n: max(strokes[n][:, :, 1].flat) for n in strokes}
    assert len({upper[n] for n in "lhbdk"}) == 1
    assert upper["T"] == upper["Th"]
    crown = [x for op, pts in out["Th"] if pts for x,y in [pts[-1]] if y == upper["T"]]
    assert max(crown)-min(crown) > 450
    # A complete shoulder and its return must reuse the native h curves.
    shift = {"Regular":537, "Bold":559, "Italic":505, "BoldItalic":535}[style]
    lo, hi = (2, 13) if angle else (12, 25)
    excerpt = [(op,tuple((x+shift,y) for x,y in pts)) for op,pts in out["h"][lo:hi]]
    assert any(out["Th"][i:i+len(excerpt)] == excerpt for i in range(len(out["Th"])))
    weights = [stems(strokes[n], 118, 156)[0] for n in "ilnhmu"]
    print(style, "T and h width, slope", np.round([stb, asc2], 2).tolist(),
          "crest", upper["Th"], "body widths", np.round(weights, 2).tolist())
    cm = tt.getBestCmap()
    sample = ascii_letters + "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρστυφχψω"
    areas = {}
    for c in sample:
        pen = AreaPen(None)
        glyphs[cm[ord(c)]].draw(pen)
        areas[c] = pen.value
    return areas


def check_math_bowls():
    with TTFont(BASE / "IntreccioMath-Regular.otf") as tt:
        glyphs = tt.getGlyphSet()
        for o, s in (("u1D45C", "u1D460"), ("u1D490", "u1D494")):
            i, l = ("u1D456", "u1D459") if s == "u1D460" else ("u1D48A", "u1D48D")
            styles = ("", ".s", ".ss")
            if s == "u1D494":
                styles += (".sb", ".eb")
            for suffix in styles:
                angles = [bowl_angle(edges(contours(glyphs[n + suffix]))) for n in (o, s)]
                alternate = suffix in (".sb", ".eb")
                tolerance = 1.25 if alternate else .25
                assert abs(angles[0] - angles[1]) < tolerance, (s + suffix, angles)
                if not alternate:
                    check_s_balance(glyphs[s + suffix], s + suffix)
                # Avoid the wider entry and exit strokes of the small cuts.
                pair = [stems(edges(contours(glyphs[n + suffix])), 130, 265)[1]
                        for n in (i, l)]
                assert abs(pair[0] - pair[1]) < .1, (i + suffix, pair)
                if not alternate:
                    assert all(abs(a - 10) < .1 for a in pair), (i + suffix, pair)


if __name__ == "__main__":
    check_math_bowls()
    areas = {s:check(s) for s in STYLES}
    for base, heavy in [("Regular","Bold"), ("Italic","BoldItalic")]:
        ratios = [areas[heavy][c]/a for c,a in areas[base].items()]
        print(heavy, len(ratios), "Latin and Greek letters, ink area ratio min/median/max",
              np.round([min(ratios),median(ratios),max(ratios)],3).tolist())
        assert min(ratios)>1
