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
FACES = {"Regular": 909, "Italic": 838, "Bold": 835, "BoldItalic": 832, "Math": 8052}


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

    italic = TTFont(folder / "Innichen-Italic.otf")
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
        text = TTFont(folder / f"Innichen-{style}.otf")
        tc, gs = text.getBestCmap(), text.getGlyphSet()
        if first:
            pairs = [(ord(c), first+i) for i, c in enumerate(letters)]
        else:
            pairs = [(k, k) for k in tc if chr(k) not in special]
            assert len(pairs) == 572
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
    for suffix, x in (("", -20), (".s", -24), (".ss", -24)):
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


def verify(style, size, folder):
    is_math = style == "Math"
    if is_math:
        master = ROOT / "src/InnichenMath/master"
        filename = "InnichenMath-Regular.otf"
    else:
        master = ROOT / "src/Innichen/masters" / style
        filename = f"Innichen-{style}.otf"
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
    assert names.getDebugName(1) == ("Innichen Math" if is_math else "Innichen")
    assert names.getDebugName(6) + ".otf" == filename
    assert names.getDebugName(5) == "Version 1.1.1"
    assert names.getDebugName(3).startswith("1.1.1;INCH;" + names.getDebugName(6) + ";")
    assert top.version == "1.1.1" and abs(tt["head"].fontRevision - 1.101) < 0.00001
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
    if "Italic" in style:
        for n in ("a", "q"):
            verify_counter(tt, n)
    if is_math:
        for n in ("u1D44E", "u1D45E", "u1D482", "u1D492"):
            verify_counter(tt, n)
    if not is_math:
        font = hb.Font(hb.Face(src.read_bytes()))
        verify_spacing(tt, master)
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
            assert on[0][1] - off[0][1] == (-12 if "Italic" in style else 0)
        # The two stem weights have independent upright and italic spacing.
        expected = -29 if "Italic" in style else -47
        for lead in "TŢŤȚ":
            for following in "wŵ":
                pair = lead + following
                on = shape(font, pair, kern=True)
                off = shape(font, pair, kern=False)
                assert len(on) == len(off) == 2 and on[0][1] - off[0][1] == expected
        # Preserve the calibrated italic o–c spacing, including horned vowels.
        if "Italic" in style:
            for first in "oòóôõöōŏőȫȭȯȱọỏốồổỗộơớờởỡợ":
                goal = -14 if first in "ơớờởỡợ" else (-8 if style == "Italic" else -9)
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
    masters = [srcdir / "Innichen/masters" / style for style in FACES if style != "Math"]
    masters.append(srcdir / "InnichenMath/master")
    for master in masters:
        source = master / ("contours.json" if master.name == "master" else "outlines.json")
        for entry in json.loads(source.read_text(encoding="utf-8")).values():
            if entry.startswith("@"):
                owners.setdefault(entry[1:], set()).add(master)
    assert owners.keys() == read(srcdir, "Shared").keys()
    assert all(len(group) > 1 for group in owners.values())
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build/otf"
    for style, count in FACES.items():
        verify(style, count, folder)
