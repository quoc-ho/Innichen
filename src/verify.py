"""Run from any directory after building. Uses only the pinned build packages."""

from pathlib import Path
from unicodedata import normalize
import hashlib
import json
import sys

from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
import uharfbuzz as hb

from compiler import read, path_commands

ROOT = Path(__file__).resolve().parent.parent
FACES = {"Regular": 2135, "Italic": 2093, "Bold": 2090, "BoldItalic": 2080, "Math": 8222}


def shape(font, text, **features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features)
    return [
        (g.codepoint, p.x_advance, p.y_advance, p.x_offset, p.y_offset)
        for g, p in zip(buf.glyph_infos, buf.glyph_positions)
    ]


def verify_counter(tt, name):
    """The upper counter of italic a and q turns directly into the stem."""
    pen = RecordingPen()
    tt.getGlyphSet()[name].draw(pen)
    path = pen.value
    assert path[-1][0] == "closePath"
    assert path[-2][0] == path[-3][0] == "curveTo"
    start = next(args[0] for op, args in reversed(path) if op == "moveTo")
    _, incoming, crest = path[-3][1]
    outgoing, control, join = path[-2][1]
    assert incoming[1] == crest[1] == outgoing[1]
    assert incoming[0] < crest[0] < outgoing[0]
    # The final handle and the closing stem point in the same direction.
    a, b = join[0] - control[0], join[1] - control[1]
    x, y = start[0] - join[0], start[1] - join[1]
    assert a * y == b * x and a * x + b * y > 0


def verify_planck(tt, folder):
    """Check the math h, the two stroke forms and the translated italic ł tips."""
    def draw(font, glyph):
        pen = RecordingPen()
        font.getGlyphSet()[glyph].draw(pen)
        return pen.value

    italic = TTFont(folder / "Intreccio-Italic.otf")
    assert tt.getBestCmap()[0x210F] == "uni210F"
    assert draw(tt, "uni210E") == draw(italic, "h")
    for suffix in ("", ".s", ".ss"):
        base = "uni210E" + suffix
        shape_h = draw(tt, base)
        for name in ("uni210F" + suffix, "uni210F.bar" + suffix):
            symbol = draw(tt, name)
            assert tt["hmtx"][name][0] == tt["hmtx"][base][0]
            assert symbol[:13] == shape_h[:13]
            assert symbol[19:-8] == shape_h[13:-2]
            assert symbol[-2:] == shape_h[-2:]
    source = draw(italic, "lslash")
    symbol = draw(tt, "uni210F")
    for start, target in ((7, 14), (19, 26)):
        for j in range(4):
            op, points = source[start + j]
            assert symbol[target + j] == (
                op, tuple((x + 25, y + 180) for x, y in points)
            )


def verify_terminals(cmds, glyphs, style):
    """Check point angle and the two curvatures at each shared upper turn."""
    from math import atan2, degrees

    def examine(name, oblique=False):
        contour = cmds[glyphs[name][2][0][0]]
        idx = 0 if oblique else 8 if name.startswith(("C", "G", "c", "g", "u1D402", "u1D406")) else 7 if (
            style == "Bold" or name.startswith("u1D412")
        ) else 6
        prev = complex(*contour[idx - 1][1][-2:])
        tip = complex(*contour[idx][1][-2:])
        a, b = (contour[idx + j][1] for j in (1, 2))
        v = (prev - tip).conjugate() * (complex(*a[:2]) - tip)
        angle = abs(degrees(atan2(v.imag, v.real)))
        low, high = (55, 63) if oblique else (64, 74)
        assert low < angle < high, (name, angle)
        assert a[3] == a[5] == b[1] and a[2] > a[4] > b[0]
        k1 = (a[1] - a[5]) / (a[2] - a[4]) ** 2
        k2 = (b[3] - a[5]) / (b[0] - a[4]) ** 2
        assert k1 > 0 and 0.88 < k1 / k2 < 1.12, (name, k1, k2)

    if style == "Math":
        for stem in ("C", "G", "S", "u1D402", "u1D406", "u1D412", "u1D446", "u1D47A"):
            for suffix in ("", ".s", ".ss"):
                examine(stem + suffix, stem in ("u1D446", "u1D47A"))
    elif "Italic" in style:
        for name in ("S", "s.sc", "S.superior"):
            examine(name, True)
    else:
        for name in ("C", "G", "S", "c.sc", "g.sc", "s.sc", "C.sup", "G.sup", "S.superior"):
            examine(name)


def verify_vietnamese(tt, src, style, glyphs, hints):
    """Check mark geometry, composition and hint masks in each Vietnamese series."""
    cmap = tt.getBestCmap()
    font = hb.Font(hb.Face(src.read_bytes()))
    gs = tt.getGlyphSet()
    for case in ("lower", "upper", "small"):
        if style == "Math" and case == "small":
            continue
        for root in "aăâeêioôơuưy":
            letter = root.upper() if case == "upper" else root
            for mark in ("", "\u0301", "\u0300", "\u0309", "\u0303", "\u0323"):
                text = normalize("NFC", letter + mark)
                assert len(text) == 1
                name = cmap[ord(text)] + (".sc" if case == "small" else "")
                options = [(text, {})] if case != "small" else [
                    (text, {"smcp": True}), (text.upper(), {"c2sc": True})
                ]
                for sample, features in options:
                    expected = shape(font, sample, **features)
                    assert len(expected) == 1 and expected[0][0] == tt.getGlyphID(name)
                    assert expected == shape(font, normalize("NFD", sample), **features)
                if root in "âêô":
                    # An oblique tone must not pull the circumflex off the vowel.
                    pen = RecordingPen()
                    gs[name].draw(pen)
                    parts = []
                    for op, pts in pen.value:
                        if op == "moveTo":
                            parts.append([])
                        if pts:
                            parts[-1].append(pts[-1])
                    roof = parts[-1 if mark in ("", "\u0323") else -2]
                    high = max(y for x, y in roof)
                    top = [x for x, y in roof if y >= high - 2]
                    apex = (min(top) + max(top)) / 2
                    ref = cmap[ord(letter)] + (".sc" if case == "small" else "")
                    apex -= glyphs[name][2][0][1] - glyphs[ref][2][0][1]
                    if not mark:
                        roof_axis = apex
                        if letter == "Ê":
                            target = {"Regular": 317, "Italic": 462, "Bold": 342.5,
                                      "BoldItalic": 480, "Math": 319}[style]
                            assert abs(roof_axis - target) <= .5, (style, name, roof_axis)
                    assert abs(apex - roof_axis) <= .5, (style, name, apex, roof_axis)
                hint = hints[name]
                nh = len(hint["h"])
                stems = hint["h"] + hint["v"]
                for _, _, active in hint.get("masks", [(0, "hint", range(len(stems)))]):
                    for axis in (range(nh), range(nh, len(stems))):
                        pairs = sorted(stems[j] for j in axis if j in active and stems[j][1] > 0)
                        assert all(a + w <= b for (a, w), (b, _) in zip(pairs, pairs[1:])), name
                if root not in "âêôă" or mark not in ("\u0301", "\u0300", "\u0309", "\u0303"):
                    continue
                pen = RecordingPen()
                gs[name].draw(pen)
                contours = []
                for op, pts in pen.value:
                    if op == "moveTo":
                        contours.append([])
                    contours[-1].extend(pts)
                roof, tone = contours[-2:]
                def center(points):
                    xs = [x for x, y in points]
                    return (min(xs) + max(xs)) / 2
                delta = center(tone) - center(roof)
                if root == "ă" or mark == "\u0303":
                    assert abs(delta) <= 65, name
                else:
                    assert delta > 70, name
                assert max(y for x, y in tone) <= {"lower": 790, "upper": 1010, "small": 815}[case]
    if style in ("Italic", "BoldItalic"):
        targets = (("ẻ", 192), ("é", 216)) if style == "Italic" else (("ẻ", 203), ("é", 228))
        for letter, x in targets:
            assert glyphs[cmap[ord(letter)]][2][-1][1] == x


def verify_shared(tt, folder):
    """Compare full-size math letters with text contours, up to translation."""
    from string import ascii_uppercase, ascii_lowercase, digits
    from fontTools.pens.transformPen import TransformPen

    def outlines(gs, name):
        pen = RecordingPen()
        gs[name].draw(pen)
        if not pen.value:
            return []
        x, y = pen.value[0][1][0]
        pen = RecordingPen()
        gs[name].draw(TransformPen(pen, (1, 0, 0, 1, -x, -y)))
        return pen.value

    letters = ascii_uppercase + ascii_lowercase
    cmap, math = tt.getBestCmap(), tt.getGlyphSet()
    special = set("()+/<=>[\\]{|}±×÷̦̄̇̈̊̋̌‖←↑→↓−∗√⋅⟦⟧⟨⟩")
    for style, first in (("Regular", 0), ("Italic", 0x1D434),
                         ("Bold", 0x1D400), ("BoldItalic", 0x1D468)):
        text = TTFont(folder / f"Intreccio-{style}.otf")
        tc, gs = text.getBestCmap(), text.getGlyphSet()
        if first:
            pairs = [(ord(c), first+i) for i, c in enumerate(letters)]
        else:
            pairs = [(k, k) for k in tc if text.getGlyphID(tc[k]) < 909 and chr(k) not in special]
            assert len(pairs) == 574
            pairs += [(ord("K"), 0x212A), (ord("Å"), 0x212B)]
        if style == "Bold":
            pairs += [(ord(c), 0x1D7CE+i) for i, c in enumerate(digits)]
        if style == "Italic":
            pairs += [(0x131, 0x1D6A4), (0x237, 0x1D6A5)]
        for original, target in pairs:
            if target == 0x1D455:
                target = 0x210E
            assert outlines(gs, tc[original]) == outlines(math, cmap[target]), (style, target)
    for k in [*range(0x1D670, 0x1D6A4), *range(0x1D7F6, 0x1D800)]:
        assert tt["hmtx"][cmap[k]][0] == 544


def verify_indices(tt, master):
    """Check every compiled corner value and key optical-size relationships."""
    mi = tt["MATH"].table.MathGlyphInfo.MathKernInfo
    compiled = dict(zip(mi.MathKernCoverage.glyphs, mi.MathKernInfoRecords))
    source = read(master, "corners")
    assert set(compiled) == set(source)
    for n, row in compiled.items():
        for side in ("TopRight", "BottomRight", "TopLeft", "BottomLeft"):
            t = getattr(row, side + "MathKern")
            if side not in source[n]:
                assert t is None
                continue
            expected, values = source[n][side]
            assert [v.Value for v in t.CorrectionHeight] == expected
            assert [v.Value for v in t.KernValue] == values
            assert len(values) == len(expected) + 1
    # Follow the repositioned h crest in all three optical sizes.
    for suffix, x in (("", -22), (".s", -27), (".ss", -28)):
        h = source["uni210E" + suffix]
        assert h == source["uni210F" + suffix] == source["uni210F.bar" + suffix]
        assert h["TopRight"] == [[], [x]]
    assert source["uni210E"]["BottomRight"] == [[], [-3]]
    for n in ("u1D447", "u1D449", "u1D44A", "u1D453"):
        assert source[n]["BottomRight"][1][0] < -100
    for n in ("u1D43F.s", "u1D473.s"):
        assert source[n]["TopRight"][1][0] >= -20
    assert source["u1D7F0"]["BottomRight"][1][0] > 0


def verify_coverage(tt, master):
    """Check the complete math cmap, selectors, original ID order and parts."""
    cmap = tt.getBestCmap()
    assert len(cmap) == 4499
    assert cmap == {int(code, 16): name for code, name in read(master, "unicode").items()}
    assert hashlib.sha256("\n".join(tt.getGlyphOrder()[:6188]).encode()).hexdigest() == (
        "74e0ebcc5645c851c0dd43825a2412144dc2165f403bd5aa11d64e2453bdee2e"
    )
    assert all(cmap[u] == f"uni{u:04X}" for u in range(0x2660, 0x2668))
    assert all(u in cmap for u in range(0x1D790, 0x1D7CA))
    assert all(u in cmap for u in (0x221B, 0x221C, 0x23B0, 0x23B1, 0x2A0D, 0x2A1C))
    seq = next(t for t in tt["cmap"].tables if t.format == 14)
    assert seq.uvsDict == {
        int(k, 16): [(int(code, 16), glyph) for code, glyph in values]
        for k, values in read(master, "variation_sequences").items()
    }
    variants = tt["MATH"].table.MathVariants
    assert sum(len(v) for v in seq.uvsDict.values()) == 6
    for direction in ("Vert", "Horiz"):
        for row in getattr(variants, direction + "GlyphConstruction"):
            advances = [v.AdvanceMeasurement for v in row.MathGlyphVariantRecord]
            assert all(a < b for a, b in zip(advances, advances[1:]))
            if row.GlyphAssembly is None:
                continue
            parts = row.GlyphAssembly.PartRecords
            assert any(part.PartFlags & 1 for part in parts)
            for i, part in enumerate(parts):
                assert part.glyph in tt["hmtx"].metrics
                assert max(part.StartConnectorLength, part.EndConnectorLength) <= part.FullAdvance
                if i > 0 or part.PartFlags & 1:
                    assert part.StartConnectorLength >= variants.MinConnectorOverlap
                if i + 1 < len(parts) or part.PartFlags & 1:
                    assert part.EndConnectorLength >= variants.MinConnectorOverlap


def verify_contexts(tt, master, font):
    """Check the three-glyph positions and the complete sets of small digits."""
    for feature, ending in (
        ("sups", "superior"), ("sinf", "inferior"), ("dnom", "denominator")
    ):
        for flags in ({}, {"onum": True}, {"pnum": True}, {"onum": True, "pnum": True}):
            sequence = shape(font, "0123456789", **{feature: True}, **flags)
            assert len(sequence) == len(set(g[0] for g in sequence)) == 10
            assert all(tt.getGlyphName(g[0]).endswith(ending) for g in sequence)
    table = tt["GPOS"].table
    lookups = table.LookupList.Lookup
    required = read(master, "mark-kerning")
    seen = {}
    for sub in lookups[-2].SubTable:
        sub = getattr(sub, "ExtSubTable", sub)
        assert sub.Format == 1
        for first, group in zip(sub.Coverage.glyphs, sub.ChainPosRuleSet):
            for item in group.ChainPosRule:
                assert len(item.LookAhead) == 2 and item.InputGlyphCount == 1
                ref, = item.PosLookupRecord
                assert ref.SequenceIndex == 0
                targets = lookups[ref.LookupListIndex].SubTable
                for obj in targets:
                    obj = getattr(obj, "ExtSubTable", obj)
                    if first not in obj.Coverage.glyphs:
                        continue
                    slot = obj.Coverage.glyphs.index(first)
                    value = obj.Value if obj.Format == 1 else obj.Value[slot]
                    seen.setdefault(first, []).append([*item.LookAhead, value.XAdvance])
                    break
    assert seen == required
    for sample in ["m\u0302\u0301", "i\u030bL", "fa\u030c", "n\u0308", "Yc\u0306"]:
        assert shape(font, sample) == shape(font, normalize("NFC", sample))


def verify_punctuation(tt, font, style):
    """Test both apostrophes, contextual relief and canonical equivalence."""
    targets = {
        "Regular": (-72, -74, -96, -98),
        "Italic": (-99, -50, -78, -81),
        "Bold": (-48, -47, -89, -88),
        "BoldItalic": (-97, -52, -75, -80),
    }
    for pair, change in zip(("o'", "'c", "o’", "’c"), targets[style]):
        on, off = shape(font, pair), shape(font, pair, kern=False)
        assert len(on) == len(off) == 2
        assert on[0][1] - off[0][1] == change, (style, pair)
    for text in ("o'clock", "o’clock", "‘ế’", "d’Art", "“Đến rồi!”", "l’été"):
        assert shape(font, text) == shape(font, normalize("NFD", text))
    for mark in ("'", "’"):
        word = shape(font, "o" + mark + "c")
        assert word[0] == shape(font, "o" + mark)[0]
        assert word[1:] == shape(font, mark + "c")
        assert shape(font, "I" + mark)[0][1] - shape(font, "I")[0][1] > (
            shape(font, "o" + mark)[0][1] - shape(font, "o")[0][1]
        )
    for pair in ("V.", "P,", ".”", ",”", "T–", "“A"):
        assert shape(font, pair)[0][1] < shape(font, pair, kern=False)[0][1]
    context = shape(font, "A’A")
    assert context[1][1] > shape(font, "’A")[0][1]
    assert context[1][3] > 0
    if style == "Bold":
        special = shape(font, "Q'Ạ", swsh=True)
        assert special[0][0] == tt.getGlyphID("Q.swsh")
        assert special[1][1] - shape(font, "'Ạ")[0][1] == 48


def verify_spacing(tt, master):
    """Expand the last class lookup and check every optical adjustment."""
    prescribed = read(master, "spacing")
    table = tt["GPOS"].table
    last = len(table.LookupList.Lookup) - 1
    for record in table.FeatureList.FeatureRecord:
        if record.FeatureTag == "kern":
            assert record.Feature.LookupListIndex[-1] == last
    restored = {}
    for sub in table.LookupList.Lookup[last].SubTable:
        sub = getattr(sub, "ExtSubTable", sub)
        assert sub.Format == 2
        groups = {}
        for right, index in sub.ClassDef2.classDefs.items():
            groups.setdefault(index, []).append(right)
        for left in sub.Coverage.glyphs:
            assert left not in restored
            row = sub.Class1Record[sub.ClassDef1.classDefs.get(left, 0)]
            values = {}
            for index, cell in enumerate(row.Class2Record):
                value = getattr(cell.Value1, "XAdvance", 0)
                if value:
                    assert index and index in groups
                    for right in groups[index]:
                        values[right] = value
            restored[left] = values
    assert restored == {
        a: {b: v for b, v in row.items() if v}
        for a, row in prescribed.items() if any(row.values())
    }


def verify_differential(tt, source):
    """Check the differential in math fonts, including optical variants."""
    font = hb.Font(hb.Face(source.read_bytes()))
    font.scale = (1000, 1000)

    def adjustment(text, features):
        b = hb.Buffer()
        b.add_str(text)
        b.guess_segment_properties()
        b.script = "math"
        hb.shape(font, b, features)
        assert len(b.glyph_infos) == 2
        first, second = b.glyph_infos
        assert first.codepoint and second.codepoint
        p, q = b.glyph_positions
        assert q.x_advance == font.get_glyph_h_advance(second.codepoint)
        assert p.x_offset == q.x_offset == p.y_offset == q.y_offset == 0
        return p.x_advance - font.get_glyph_h_advance(first.codepoint)

    # The two edges of math italic f need different amounts of optical space.
    for features, values in [
        ({}, (-173, -231, -148, -260, -318, -308, -163, -64, -70)),
        ({"ssty": 1}, (-161, -214, -142, -226, -300, -289, -150, -58, -64)),
        ({"ssty": 2}, (-154, -200, -133, -219, -284, -273, -143, -54, -59)),
    ]:
        for text in ("𝑑𝑓", "d𝑓", "𝒅𝒇", "𝐝𝒇"):
            assert adjustment(text, features) == values[0]
        for text in ("𝑑𝑡", "𝑑𝑥", "df", "𝐝𝐟", "𝑓+", "𝑓="):
            assert adjustment(text, features) == 0
        for pairs in ("𝑏𝑓 𝑓𝑔 𝑓𝑑 𝑉𝑓 𝑓𝑓 𝑓𝑗 𝑏𝑗 𝑏𝑝 𝑏𝑔", "𝒃𝒇 𝒇𝒈 𝒇𝒅 𝑽𝒇 𝒇𝒇 𝒇𝒋 𝒃𝒋 𝒃𝒑 𝒃𝒈"):
            for text, goal in zip(pairs.split(), values):
                assert adjustment(text, features) == goal, (text, features, goal)
                assert adjustment(text, {**features, "kern": False}) == 0
    for tag, incoming, outgoing in (("ss04", -115, -120), ("ss05", -111, -116)):
        for text in ("𝒅𝒇", "𝐝𝒇", "𝒃𝒇"):
            assert adjustment(text, {tag: True}) == incoming
        assert adjustment("𝒇𝒈", {tag: True}) == outgoing
    assert adjustment("(𝒇", {}) == 0
    assert adjustment("𝑓(", {}) == -140
    assert adjustment("𝑔𝑓", {}) == -84
    assert adjustment("𝑞𝑓", {}) == -56
    for tag in ("ss04", "ss05"):
        for text, k in (("(𝒇", 78), ("[𝒇", 96), ("{𝒇", 98)):
            assert adjustment(text, {tag: True}) == k
    cmap = tt.getBestCmap()
    for pair, equivalent in (("Α𝑓", "A𝑓"), ("𝛢𝑓", "𝐴𝑓"), ("𝒇𝜜", "𝒇𝑨")):
        assert [cmap[ord(c)] for c in pair] != [cmap[ord(c)] for c in equivalent]
        assert adjustment(pair, {}) == adjustment(equivalent, {})


def verify_endings(masters, shared):
    """Check shared terminal references and the actual placement of every head."""
    from collections import Counter

    fragments = read(ROOT / "src", "Endings")
    used = Counter()
    local = {}
    for master in masters:
        filename = "contours.json" if master.name == "master" else "outlines.json"
        raw = json.loads((master / filename).read_text(encoding="utf-8"))
        used.update(t[1:] for v in raw.values() for t in v.split() if t.startswith("&"))
        local[master] = {k: shared[v[1:]] if v.startswith("@") else v for k, v in raw.items()}
    used.update(t[1:] for v in shared.values() for t in v.split() if t.startswith("&"))
    assert used.keys() == fragments.keys(), "Unreferenced or undefined ending"
    assert min(used.values()) >= 2, "Unique curves belong in the local path"

    def locations(master, glyph, key):
        hits = []
        for part, x, y in records[master][glyph][2]:
            words = local[master][part].split()
            for i, token in enumerate(words):
                if token == "&" + key:
                    hits.append((x + int(words[i + 1]), y + int(words[i + 2])))
        assert len(hits) == 1, (master.name, glyph, key)
        return hits[0]

    records = {m: read(m, "glyphs") for m in masters}
    for master in masters[:-1]:
        style = master.name
        for suffix, head, end in (("", ".ascender", ".exit"),
                                  (".sup", ".superiorHead", ".superiorExit")):
            tops = [locations(master, c + suffix, style + head)[1] for c in "lbhdk"]
            assert len(set(tops)) == 1, (style, suffix, tops)
            for letter in "aect":
                locations(master, letter + suffix, style + end)
        for letter in ("ae", "oe", "f_t", "f_f_t"):
            locations(master, letter, style + ".exit")
        if "Italic" in style:
            for letter in "ijmnpruvw":
                locations(master, letter, style + ".start")
        else:
            for letter in "ijmnpr":
                locations(master, letter, style + ".entry")
            for letter in ("u", "d", "dcroat", "uni01B0", "uogonek"):
                locations(master, letter, style + ".toe")

    math_master = masters[-1]
    for style, first in (("Regular", "a"), ("Italic", "u1D44E"),
                         ("Bold", "u1D41A"), ("BoldItalic", "u1D482")):
        def name(letter):
            if style == "Regular":
                return letter
            if style == "Italic" and letter == "h":
                return "uni210E"
            return "u%05X" % (int(first[1:], 16) + ord(letter) - ord("a"))

        sizes = [(".s", ".script"), (".ss", ".tiny")]
        if style.startswith("Bold"):
            sizes.extend([(".sb", ".sb"), (".eb", ".eb")])
        for suffix, label in sizes:
            prefix = style + label
            tops = [locations(math_master, name(c) + suffix, prefix + ".ascender")[1]
                    for c in "lbhdk"]
            assert len(set(tops)) == 1, (prefix, tops)
            for letter in "aect":
                locations(math_master, name(letter) + suffix, prefix + ".exit")


def verify_double_struck_a(tt, hints):
    """Check the weight on both sides of the bar against the corresponding V."""
    glyphs = tt.getGlyphSet()

    def contours(name):
        pen = RecordingPen()
        glyphs[name].draw(pen)
        parts = []
        for cmd, args in pen.value:
            if cmd == "moveTo":
                parts.append([])
            if cmd != "closePath":
                assert cmd in ("moveTo", "lineTo")
                parts[-1].append(args[0])
        return parts

    def left_edge(points):
        low, high = min(y for x, y in points), max(y for x, y in points)
        x0, x1 = (min(x for x, y in points if y == level) for level in (low, high))
        return lambda y: x0 + (x1 - x0) * (y - low) / (high - low)

    for suffix in ("", ".s", ".ss"):
        a, v = "u1D538" + suffix, "u1D54D" + suffix
        body, channel, counter = contours(a)
        vbody, vchannel = contours(v)
        assert list(map(len, (body, channel, counter))) == [8, 4, 4]
        # Project the edge of the white channel across the foot and bar.
        inner = left_edge(channel)
        ys = sorted(set(y for x, y in body))
        foot = sorted(x for x, y in body if y == ys[0])[-2]
        below = max(x for x, y in body if y == ys[1])
        points = [(foot, ys[0]), (below, ys[1])]
        for level in sorted(set(y for x, y in counter)):
            points.append((max(x for x, y in counter if y == level), level))
        widths = [inner(y) - x for x, y in points]
        outside, inside = left_edge(vbody), left_edge(vchannel)
        ref = sum(inside(y) - outside(y) for x, y in vchannel) / len(vchannel)
        assert max(widths) - min(widths) < 1, (a, widths)
        assert all(abs(x - ref) < 1 for x in widths), (a, widths, ref)
        assert hints[a]["h"] == hints[v]["h"]
        assert len(hints[a]["v"]) == 1


def verify_x(tt, name):
    """Inspect the compiled outline at the right leg of italic x."""
    pen = RecordingPen()
    tt.getGlyphSet()[name].draw(pen)
    path = pen.value
    assert len(path) == 27 and path[16][0] == "lineTo", name

    def vector(a, b):
        return (b[0] - a[0], b[1] - a[1])

    def cross(a, b):
        return a[0] * b[1] - a[1] * b[0]

    for i in (11, 12, 14, 15):
        assert path[i][0] == "curveTo", name
        a, b, c, d = (path[i-1][1][-1], *path[i][1])
        u, v, w = vector(a, b), vector(b, c), vector(c, d)
        sign = 1 if i < 14 else -1
        assert all(sign * t >= 0 for t in (cross(u, v), cross(u, w), cross(v, w))), name
        if i in (11, 14):
            assert w[1] == 0 and sign * w[0] > 0, name
        else:
            assert u[1] == 0 and sign * u[0] > 0, name
    diagonal = vector(d, path[16][1][0])
    assert cross(w, diagonal) == 0 and w[0] < 0 and w[1] > 0 and diagonal[1] > 0, name


def verify_math_text(tt, master, folder):
    """Validate text-alphabet coverage, imported shapes and all four ell designs."""
    from fontTools.pens.transformPen import TransformPen

    contract = read(ROOT / "src", "MathText")
    cmap = tt.getBestCmap()
    expected = {int(k, 16): v for k, v in read(master, "cmap").items()}
    assert cmap == expected
    assert all(u in cmap for u in contract["symbols"])
    assert all(u in cmap for u in contract["alpha"])
    assert len(contract["alpha"]) == 1043
    for sub in tt["cmap"].tables:
        if sub.isUnicode():
            assert sub.cmap == {u: n for u, n in cmap.items() if sub.format == 12 or u < 65535}
    assert {(s.platformID, s.platEncID) for s in tt["cmap"].tables if s.format == 12} == {(0, 4), (3, 10)}
    cls = tt["GDEF"].table.GlyphClassDef.classDefs
    alphabet = read(master, "math-bases")
    marks = read(master, "math-marks")
    from unicodedata import combining
    for n, (kind, _, _) in marks.items():
        cp = int(n[3:], 16)
        expected_kind = 4 if cp == 0x20E7 else {230: 0, 220: 1, 1: 2, 232: 3}[combining(chr(cp))]
        assert kind == expected_kind, n
    assert all(cls[k] == 1 for k in alphabet)
    assert all(cls[k] == 3 and tt["hmtx"][k][0] == 0 for k in marks)
    assert tt.getGlyphID(cmap[0x2113]) != tt.getGlyphID(cmap[0x1D4C1])
    assert tt.getGlyphID(cmap[0x2113]) != tt.getGlyphID(cmap[0x6C])

    def path(gs, name):
        p = RecordingPen()
        gs[name].draw(p)
        x, y = p.value[0][1][0]
        p = RecordingPen()
        gs[name].draw(TransformPen(p, (1, 0, 0, 1, -x, -y)))
        return p.value

    math = TTFont(folder / "IntreccioMath-Regular.otf")
    mc = math.getBestCmap()
    gs, mg = tt.getGlyphSet(), math.getGlyphSet()
    for u in contract["symbols"]:
        if u >= 0x1D400 or u == 0x2113 and master.name == "Regular":
            assert path(gs, cmap[u]) == path(mg, mc[u]), hex(u)
    for i, c in enumerate(contract["greek"]):
        start = {"Regular": 0, "Bold": 0x1D6A8, "Italic": 0x1D6E2, "BoldItalic": 0x1D71C}[master.name]
        assert path(gs, cmap[ord(c)]) == path(mg, mc[start+i if start else ord(c)]), c
    f = hb.Font(hb.Face((folder / ("Intreccio-" + master.name + ".otf")).read_bytes()))
    for u in contract["symbols"]:
        a = shape(f, chr(u))
        assert a and all(g[0] for g in a), hex(u)
    for c in "ℓℏ∂℘∇ℂℚαΩ":
        for m in "\u0302\u0307\u0323\u20d7\u0332":
            a = shape(f, c+m)
            assert len(a) == 2 and a[1][1] == 0 and a[1][3] != 0, (c,m,a)
    for text in ["ℓ.", "ℓ-", "ℓℓ", "ℓα"]:
        assert shape(f, text)[0][1] < shape(f, text, kern=False)[0][1]


def verify(style, size, folder):
    is_math = style == "Math"
    if is_math:
        master = ROOT / "src/IntreccioMath/master"
        filename = "IntreccioMath-Regular.otf"
    else:
        master = ROOT / "src/Intreccio/masters" / style
        filename = f"Intreccio-{style}.otf"
    src = folder / filename
    tt = TTFont(src, checkChecksums=2)
    for tag in tt.reader.keys():
        tt.reader[tag]
    glyphs = read(master, "glyphs")
    hints = read(master, "hints")
    paths = read(master, "contours" if is_math else "outlines")
    cmds = {k: path_commands(v) for k, v in paths.items()}
    assert len(glyphs) == size and tt.getGlyphOrder() == list(glyphs)
    names = tt["name"]
    top = tt["CFF "].cff.topDictIndex[0]
    assert names.getDebugName(1) == ("Intreccio Math" if is_math else "Intreccio")
    assert names.getDebugName(6) + ".otf" == filename
    assert names.getDebugName(5) == "Version 1.5.2"
    assert names.getDebugName(3) == f"1.5.2;INCH;{names.getDebugName(6)};20261224-152"
    assert top.version == "1.5.2" and abs(tt["head"].fontRevision - 1.502) < 0.00001
    assert names.getDebugName(0).startswith("Copyright © 2026 Quoc Ho.")
    assert top.Copyright == "Copyright (c) 2026 Quoc Ho."
    if is_math:
        for text in (names.getDebugName(0), names.getDebugName(10), top.Notice):
            assert "double-struck forms from STIX Two Math" in text
            assert "downstrokes" in text
    assert tt["OS/2"].fsType == 0, f"{filename} must use installable embedding"
    assert tt["head"].unitsPerEm == 1000
    assert is_math == ("MATH" in tt)
    assert set(paths) == {p for _, _, items in glyphs.values() for p, x, y in items}
    for key, commands in cmds.items():
        last = commands[0][1]
        for op, points in commands[1:]:
            assert points[-2:] != last, key
            if op == "C":
                assert points[:2] != last and points[2:4] != points[4:], key
                assert points[:2] != points[2:4], key
            last = points[-2:]
    for name, (width, bearing, parts) in glyphs.items():
        assert tt["hmtx"][name] == (width, bearing), name
        if parts:
            assert hints[name]["commands"] == sum(len(cmds[k]) for k, x, y in parts)
    verify_terminals(cmds, glyphs, style)
    verify_vietnamese(tt, src, style, glyphs, hints)
    if "Italic" in style:
        verify_x(tt, "x")
        for n in ("a", "q"):
            verify_counter(tt, n)
    if is_math:
        for root in ("u1D465", "u1D499"):
            for suffix in ("", ".s", ".ss"):
                verify_x(tt, root + suffix)
        for n in ("u1D44E", "u1D45E", "u1D482", "u1D492"):
            verify_counter(tt, n)
    if not is_math:
        font = hb.Font(hb.Face(src.read_bytes()))
        verify_spacing(tt, master)
        verify_punctuation(tt, font, style)
        verify_math_text(tt, master, folder)
        verify_contexts(tt, master, font)
        for sample in ("Qua", "Quốc", "Quý", "Quartet"):
            assert shape(font, sample, swsh=True)[0][0] == tt.getGlyphID("Q.swsh")
        for sample in ("Qj", "Qự", "Qy", "Qiy"):
            assert shape(font, sample, swsh=True)[0][0] == tt.getGlyphID("Q")
        # The swash changes the exit of Q, leaving its incoming kerning intact.
        for lead in "YyKkWwTtĪỲƯOÔÁQ%":
            for flags in ({}, {"smcp": True}):
                regular = shape(font, lead + "Qu", swsh=False, **flags)
                alternate = shape(font, lead + "Qu", swsh=True, **flags)
                assert alternate[1][0] == tt.getGlyphID("Q.swsh")
                if regular[0][0] == alternate[0][0]:
                    assert regular[0] == alternate[0], (style, lead, flags)
        for cp in range(0x1EA0, 0x1EFA):
            sample = "T" + chr(cp) + "c"
            a = shape(font, sample)
            assert all(row[0] for row in a)
            assert a == shape(font, normalize("NFD", sample))
        for pair in ["oß", "öß"]:
            on, off = shape(font, pair, kern=True), shape(font, pair, kern=False)
            assert len(on) == len(off) == 2
            assert on[0][1] - off[0][1] == {"Italic": -18, "BoldItalic": -17}.get(style, 0)
        # The two stem weights have independent upright and italic spacing.
        expected = -52 if "Italic" in style else -47
        for lead in "TŢŤȚ":
            for following in "wŵ":
                pair = lead + following
                on = shape(font, pair, kern=True)
                off = shape(font, pair, kern=False)
                assert len(on) == len(off) == 2 and on[0][1] - off[0][1] == expected
        # Compare the net positioning, including both class and pair lookups.
        if "Italic" in style:
            blank = 222 if style == "Italic" else 236
            for char in (" ", "\u00a0"):
                assert tt["hmtx"][tt.getBestCmap()[ord(char)]][0] == blank
            expected_o = (-43, -11, -28, -13) if style == "Italic" else (-39, -7, -24, -13)
            for pair, goal in zip(("os", "om", "to", "op"), expected_o):
                on, off = shape(font, pair), shape(font, pair, kern=False)
                assert on[0][1] - off[0][1] == goal, (style, pair)
            for sample in ("tổ", "ốp", "ôm", "ớn", "ổì", "ổĭ", "Thơ", "Thống"):
                assert shape(font, sample) == shape(font, normalize("NFD", sample))
        assert shape(font, "Th")[0][0] == tt.getGlyphID("T_h")
        # Preserve the calibrated italic o–c spacing, including horned vowels.
        if "Italic" in style:
            for first in "oòóôõöōŏőȫȭȯȱọỏốồổỗộơớờởỡợ":
                goal = (-20 if style == "Italic" else -19) if first in "ơớờởỡợ" else -14
                for second in "cçćĉċč":
                    pair = first + second
                    on = shape(font, pair, kern=True)
                    off = shape(font, pair, kern=False)
                    assert len(on) == len(off) == 2
                    assert on[0][1] - off[0][1] == goal, (style, pair)
                    assert on == shape(font, normalize("NFD", pair), kern=True)
        for seq in (
            "Th", "ff", "fi", "fl", "ffi", "ffl", "ft", "fk", "fb", "fh", "fj",
            "ffb", "ffh", "ffj", "ffk", "fft"
        ):
            assert len(shape(font, seq, liga=True)) == 1
            assert len(shape(font, seq, liga=False)) == len(seq)
        for text in (
            "groß größer bloß",
            "Thể hiện tiếng Việt, đường cong và sự tương phản.",
            "Über den Dächern",
        ):
            a = shape(font, text)
            assert all(g[0] for g in a) and a == shape(font, normalize("NFD", text))
    else:
        verify_coverage(tt, master)
        verify_spacing(tt, master)
        verify_differential(tt, src)
        verify_double_struck_a(tt, hints)
        verify_planck(tt, folder)
        verify_shared(tt, folder)
        verify_indices(tt, master)
        table = tt["MATH"].table
        aa = table.MathGlyphInfo.MathTopAccentAttachment
        offsets = {
            g: v.Value
            for g, v in zip(aa.TopAccentCoverage.glyphs, aa.TopAccentAttachment)
        }
        assert [offsets[n] for n in ["f", "u1D41F", "u1D453", "u1D487"]] == [
            298,
            300,
            519,
            530,
        ]
        for suffix in ("", ".s", ".ss"):
            assert offsets["uni210F" + suffix] == offsets["uni210E" + suffix]
            assert offsets["uni210F.bar" + suffix] == offsets["uni210E" + suffix]
        assert table.MathVariants.VertGlyphCount > 0
        assert table.MathVariants.HorizGlyphCount > 0
    print(filename, size, "glyphs", hashlib.sha256(src.read_bytes()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks")
    owners = {}
    srcdir = ROOT / "src"
    masters = [srcdir / "Intreccio/masters" / style for style in FACES if style != "Math"]
    masters.append(srcdir / "IntreccioMath/master")
    for master in masters:
        source = master / ("contours.json" if master.name == "master" else "outlines.json")
        for entry in json.loads(source.read_text(encoding="utf-8")).values():
            if entry.startswith("@"):
                owners.setdefault(entry[1:], set()).add(master)
    verify_endings(masters, read(srcdir, "Shared"))
    assert owners.keys() == read(srcdir, "Shared").keys()
    assert all(len(group) > 1 for group in owners.values())
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build/otf"
    for style, count in FACES.items():
        verify(style, count, folder)
