"""Compile one static Intreccio master using only its editable sources."""

from pathlib import Path
import json

from fontTools.cffLib.specializer import specializeProgram
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.psCharStrings import T2CharString
from fontTools.otlLib.builder import buildCoverage, buildMathTable, buildValue
from fontTools.ttLib import newTable
from fontTools.ttLib.tables import otTables as ot
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools.ttLib.tables.O_S_2f_2 import Panose


def read(master, stem):
    data = json.loads((master / (stem + ".json")).read_text(encoding="utf-8"))
    if stem in {"outlines", "contours"}:
        source = Path(__file__).resolve().parent
        shared = read(source, "Shared")
        endings = read(source, "Endings")
        return {
            k: expand_path(shared[v[1:]] if v.startswith("@") else v, endings)
            for k, v in data.items()
        }
    return data


def expand_path(path, endings):
    """Expand each &name x y as a translation of an open sequence of commands."""
    if "&" not in path:
        return path
    words = iter(path.split())
    result = []
    for token in words:
        if not token.startswith("&"):
            result.append(token)
            continue
        x = int(next(words))
        y = int(next(words))
        fragment = iter(endings[token[1:]].split())
        for op in fragment:
            result.append(op)
            for _ in range({"M": 1, "L": 1, "C": 3}[op]):
                result.extend((str(int(next(fragment)) + x), str(int(next(fragment)) + y)))
    return " ".join(result)


def path_commands(path):
    """Expand one closed cubic path. Coordinates are absolute within the part."""
    tokens = path.split()
    if tokens[0] != "M" or tokens[-1] != "Z":
        raise ValueError("A contour must start with M and end with Z")
    commands = []
    i = 0
    while i < len(tokens) - 1:
        op = tokens[i]
        n = {"M": 2, "L": 2, "C": 6}[op]
        if i and op == "M":
            raise ValueError("Split disjoint contours into separate parts")
        coords = tuple(map(int, tokens[i + 1 : i + 1 + n]))
        if len(coords) != n:
            raise ValueError("Incomplete path command")
        commands.append((op, coords))
        i += 1 + n
    return commands


def place(paths, pieces):
    """Convert translated components to deltas without rounding any points."""
    x = y = 0
    for part, dx, dy in pieces:
        for op, coords in paths[part]:
            deltas = []
            for i in range(0, len(coords), 2):
                u, v = coords[i] + dx, coords[i + 1] + dy
                deltas.extend([u - x, v - y])
                x, y = u, v
            yield op, deltas


def stem_deltas(stems):
    last = 0
    for start, width in stems:
        yield start - last
        yield width
        last = start + width


def charstring(name, width, commands, hints, private):
    """Preserve explicit CFF stem choices, masks and flex pairs in the master."""
    # The masters make every advance explicit, including the default.
    out = [width - private["nominalWidthX"]]
    masks = {}
    flex = {}
    if hints:
        if len(commands) != hints["commands"]:
            raise ValueError(
                f"{name}: topology changed. Update or remove its hints record."
            )
        h, v = hints["h"], hints["v"]
        count = len(h) + len(v)
        for pos, kind, active in hints.get("masks", []):
            bits = bytearray((count + 7) // 8)
            for i in active:
                if not 0 <= i < count:
                    raise ValueError(f"{name}: invalid stem index {i}")
                bits[i // 8] |= 128 >> (i % 8)
            op = {"hint": "hintmask", "counter": "cntrmask"}[kind]
            masks.setdefault(pos, []).extend([op, bytes(bits)])
        changing = any(row[1] == "hint" for row in hints.get("masks", []))
        if changing and 0 not in masks:
            raise ValueError(f"{name}: a masked glyph needs an initial mask")
        # Some diagonal symbols use vertical stems only. Omit an empty
        # stem operator, leaving the advance on the operand stack.
        if h:
            out.extend(stem_deltas(h))
            out.append("hstemhm" if changing else "hstem")
        if v:
            out.extend(stem_deltas(v))
            if not changing:
                out.append("vstem")
        flex = {int(k): v for k, v in hints.get("flex", {}).items()}
    i = 0
    while i < len(commands):
        out.extend(masks.pop(i, []))
        op, coords = commands[i]
        out.extend(coords)
        if i in flex:
            if op != "C" or i + 1 >= len(commands) or commands[i + 1][0] != "C":
                raise ValueError(f"{name}: flex requires two consecutive cubics")
            out.extend(commands[i + 1][1])
            out.extend((flex.pop(i), "flex"))
            i += 2
        else:
            out.append({"M": "rmoveto", "L": "rlineto", "C": "rrcurveto"}[op])
            i += 1
    out.extend(masks.pop(i, []))
    if masks or flex:
        raise ValueError(f"{name}: unused mask or flex entry")
    out.append("endchar")
    return T2CharString(
        program=specializeProgram(out, maxstack=48, preserveTopology=True)
    )


def character_maps(font, encodings, unicode_map):
    cmap = font["cmap"] = newTable("cmap")
    cmap.tableVersion = 0
    cmap.tables = []
    for row in encodings:
        st = CmapSubtable.newSubtable(row["format"])
        st.platformID = row["platform"]
        st.platEncID = row["encoding"]
        st.language = row["language"]
        mapping = row.get("map", unicode_map)
        st.cmap = {
            int(cp, 16): n
            for cp, n in mapping.items()
            if st.format != 4 or int(cp, 16) < 0xFFFF
        }
        cmap.tables.append(st)


def class_pairs(sub, source):
    """Class zero includes unlisted glyphs. Coverage limits the left side."""
    sub.Coverage.glyphs = source["coverage"]
    for attr, key in (("ClassDef1", "left"), ("ClassDef2", "right")):
        classes = {}
        for idx, members in enumerate(source[key]):
            for name in members:
                if name in classes:
                    raise ValueError(f"{name}: duplicate {key} kerning class")
                classes[name] = idx
        setattr(sub, attr, ot.ClassDef())
        getattr(sub, attr).classDefs = classes
    sub.Class1Count = len(source["left"])
    sub.Class2Count = len(source["right"])
    if len(source["values"]) != sub.Class1Count:
        raise ValueError("Horizontal kerning matrix has the wrong number of rows")
    sub.Class1Record = []
    for row in source["values"]:
        if len(row) != sub.Class2Count:
            raise ValueError(
                "Horizontal kerning matrix has the wrong number of columns"
            )
        first = ot.Class1Record()
        first.Class2Record = []
        for advance in row:
            second = ot.Class2Record()
            second.Value1 = buildValue({"XAdvance": advance})
            second.Value2 = None
            first.Class2Record.append(second)
        sub.Class1Record.append(first)


def individual_pairs(sub, pairs, glyph_ids):
    sub.Coverage = buildCoverage(pairs, glyph_ids)
    sub.PairSet = []
    for name in sub.Coverage.glyphs:
        group = ot.PairSet()
        group.PairValueRecord = []
        for other in sorted(pairs[name], key=glyph_ids.__getitem__):
            value = ot.PairValueRecord()
            value.SecondGlyph = other
            value.Value1 = buildValue({"XAdvance": pairs[name][other]})
            value.Value2 = None
            group.PairValueRecord.append(value)
        group.PairValueCount = len(group.PairValueRecord)
        sub.PairSet.append(group)
    sub.PairSetCount = len(sub.PairSet)


def punctuation_kerning(font, master):
    """Keep overhanging letters clear across a narrow punctuation mark.

    Each row lists the preceding glyphs, separators, following glyphs and
    the extra advance of the separator. Leave the outer pair fits intact.
    """
    from fontTools.otlLib.builder import buildLookup, buildSinglePos

    data = read(master, "punctuation")
    ids = font.getReverseGlyphMap()
    lookups = font["GPOS"].table.LookupList.Lookup
    positions = {}
    for _, marks, _, advance in data:
        for mark in marks:
            value = {"XAdvance": advance}
            if mark in {"quotesingle", "quoteleft", "quoteright"}:
                value["XPlacement"] = advance // 2
            positions.setdefault(advance, {})[mark] = buildValue(value)
    references = {}
    for advance, changes in sorted(positions.items()):
        references[advance] = len(lookups)
        lookups.append(buildLookup(buildSinglePos(changes, ids)))

    subtables = []
    for left, marks, right, advance in data:
        rule = ot.ChainContextPos()
        rule.Format = 3
        rule.BacktrackCoverage = [buildCoverage(left, ids)]
        rule.InputCoverage = [buildCoverage(marks, ids)]
        rule.LookAheadCoverage = [buildCoverage(right, ids)]
        rule.BacktrackGlyphCount = rule.InputGlyphCount = rule.LookAheadGlyphCount = 1
        ref = ot.PosLookupRecord()
        ref.SequenceIndex, ref.LookupListIndex = 0, references[advance]
        rule.PosLookupRecord, rule.PosCount = [ref], 1
        subtables.append(rule)
    add_lookup(font, "GPOS", "kern", buildLookup(subtables, flags=8))


def mark_kerning(font, master):
    """Make room for a combining accent that reaches into a neighboring letter.

    Only the advance of the first glyph changes. Match both lookahead glyphs,
    including marks. The mark remains attached to its own base.
    """
    from fontTools.otlLib.builder import buildLookup, buildSinglePos

    rules = read(master, "mark-kerning")
    glyph_ids = font.getReverseGlyphMap()
    by_advance = {}
    for first, items in rules.items():
        for second, third, distance in items:
            by_advance.setdefault(distance, {})[first] = buildValue(
                {"XAdvance": distance}
            )

    # Context-only adjustments stay out of the feature's top-level lookup list.
    references = {}
    lookups = font["GPOS"].table.LookupList.Lookup
    for distance, records in sorted(by_advance.items()):
        references[distance] = len(lookups)
        lookups.append(buildLookup(buildSinglePos(records, glyph_ids)))

    # Keep the offsets inside each format 1 subtable within 16 bits.
    # A first glyph belongs to just one block, so a triple can match only once.
    groups, names, count = [], [], 0
    for first, items in rules.items():
        if names and count + len(items) > 2800:
            groups.append(names)
            names, count = [], 0
        names.append(first)
        count += len(items)
    if names:
        groups.append(names)
    subtables = []
    for group_names in groups:
        table = ot.ChainContextPos()
        table.Format = 1
        table.Coverage = buildCoverage(group_names, glyph_ids)
        table.ChainPosRuleSet = []
        for first in table.Coverage.glyphs:
            group = ot.ChainPosRuleSet()
            group.ChainPosRule = []
            seen = set()
            for second, third, distance in rules[first]:
                if (second, third) in seen:
                    raise ValueError("Repeated combining mark context")
                seen.add((second, third))
                rule = ot.ChainPosRule()
                rule.Backtrack, rule.BacktrackGlyphCount = [], 0
                rule.Input, rule.InputGlyphCount = [], 1
                rule.LookAhead, rule.LookAheadGlyphCount = [second, third], 2
                link = ot.PosLookupRecord()
                link.SequenceIndex = 0
                link.LookupListIndex = references[distance]
                rule.PosLookupRecord, rule.PosCount = [link], 1
                group.ChainPosRule.append(rule)
            group.ChainPosRuleCount = len(group.ChainPosRule)
            table.ChainPosRuleSet.append(group)
        table.ChainPosRuleSetCount = len(table.ChainPosRuleSet)
        subtables.append(table)
    lookup = buildLookup(subtables, table="GPOS", extension=len(subtables) > 1)
    add_lookup(font, "GPOS", "kern", lookup)


def text_symbols(font, master):
    """Fit mathematical letters to the existing mark system and vice versa."""
    from fontTools.otlLib.builder import buildAnchor, buildLookup, buildMarkBasePosSubtable

    ids = font.getReverseGlyphMap()
    extra_bases = read(master, "math-bases")
    extra_marks = read(master, "math-marks")
    classes = font["GDEF"].table.GlyphClassDef.classDefs
    classes.update(dict.fromkeys(extra_bases, 1))
    classes.update(dict.fromkeys(extra_marks, 3))
    gpos = font["GPOS"].table
    default = next(r.Script.DefaultLangSys for r in gpos.ScriptList.ScriptRecord
                   if r.ScriptTag == "DFLT")
    for r in gpos.ScriptList.ScriptRecord:
        if r.ScriptTag in ("grek", "math"):
            lang = r.Script.DefaultLangSys
            lang.FeatureIndex = list(default.FeatureIndex)
            lang.FeatureCount = len(lang.FeatureIndex)
    original = next(s for lookup in gpos.LookupList.Lookup
                    for wrapper in lookup.SubTable
                    for s in [getattr(wrapper, "ExtSubTable", wrapper)]
                    if isinstance(s, ot.MarkBasePos))
    # Classes 0 and 1 align above and below. Class 2 here centers an overlay.
    marks = {n: (c, buildAnchor(x, y)) for n, (c, x, y) in extra_marks.items()}
    # Above-right accents and the right leg of the annuity mark depend
    # on the visible edge of the base, including italic overhangs.
    from fontTools.pens.boundsPen import BoundsPen
    from math import ceil

    glyphs = font.getGlyphSet()

    def right_anchors(records):
        for name, anchors in records.items():
            pen = BoundsPen(None)
            glyphs[name].draw(pen)
            if pen.bounds is None:
                continue
            x0, _, x1, y1 = pen.bounds
            y = ceil(y1) + 53
            anchors[3] = buildAnchor(ceil(x1) - min(42, round((x1 - x0) / 5)), y)
            anchors[4] = buildAnchor(ceil(x1) + 50, y)
        return records

    old_bases = {}
    for name, row in zip(original.BaseCoverage.glyphs, original.BaseArray.BaseRecord):
        top, bottom = row.BaseAnchor[:2]
        old_bases[name] = {i: a for i, a in enumerate((top, bottom)) if a is not None}
        if top and bottom:
            old_bases[name][2] = buildAnchor(
                (top.XCoordinate + bottom.XCoordinate) // 2,
                (top.YCoordinate + bottom.YCoordinate) // 2,
            )
    subtables = [buildMarkBasePosSubtable(marks, right_anchors(old_bases), ids)]
    for name, rec in zip(original.MarkCoverage.glyphs, original.MarkArray.MarkRecord):
        if rec.Class in (0, 1):
            marks[name] = (rec.Class, rec.MarkAnchor)
    new = {n: {i: buildAnchor(row[2*i], row[2*i+1]) for i in range(3)}
           for n, row in extra_bases.items()}
    subtables.append(buildMarkBasePosSubtable(marks, right_anchors(new), ids))
    add_lookup(font, "GPOS", "mark", buildLookup(subtables))
    # All base attachments precede mark-to-mark positioning. Otherwise the
    # second base lookup overwrites a stacked acute in Greek iota or upsilon.
    lookups = gpos.LookupList.Lookup
    last = len(lookups) - 1
    stacking = {idx for rec in gpos.FeatureList.FeatureRecord
                if rec.FeatureTag == "mkmk" for idx in rec.Feature.LookupListIndex}
    if stacking:
        start = min(stacking)
        order = list(range(last))
        order.insert(start, last)
        remap = {index: pos for pos, index in enumerate(order)}
        gpos.LookupList.Lookup = [lookups[index] for index in order]
        for feature in gpos.FeatureList.FeatureRecord:
            indices = feature.Feature.LookupListIndex
            feature.Feature.LookupListIndex = [remap[i] for i in indices]



def layout(font, master):
    """Populate the pair lookups declared in the layout source."""
    font.importXML(master / "layout.ttx")
    classes = read(master, "classes")
    pairs = read(master, "exceptions") if (master / "exceptions.json").exists() else {}
    for i, lookup in enumerate(font["GPOS"].table.LookupList.Lookup):
        for j, wrapper in enumerate(lookup.SubTable):
            sub = getattr(wrapper, "ExtSubTable", wrapper)
            if not isinstance(sub, ot.PairPos):
                continue
            key = f"{i}.{j}"
            if sub.Format == 2:
                class_pairs(sub, classes.pop(key))
            else:
                individual_pairs(sub, pairs.pop(key), font.getReverseGlyphMap())
    if classes or pairs:
        raise ValueError("Unreferenced kerning subtable")

    if (master / "math-bases.json").is_file():
        text_symbols(font, master)

    if (master / "punctuation.json").is_file():
        punctuation_kerning(font, master)

    if (master / "mark-kerning.json").is_file():
        mark_kerning(font, master)

    # The optical corrections are additive. Group identical rows and columns
    # so accented letters share a single value in the compiled font.
    if (master / "spacing.json").is_file():
        from fontTools.otlLib.builder import buildPairPosClassesSubtable, buildLookup

        glyph_ids = font.getReverseGlyphMap()
        adjustments = read(master, "spacing")
        grouped = {}
        for left, values in adjustments.items():
            row = tuple(sorted((n, x) for n, x in values.items() if x))
            if row:
                grouped.setdefault(row, []).append(left)
        # Keep the broad right-hand coverage of math f out of sparse matrices.
        # Left-side coverage is disjoint, so exactly one subtable can match.
        math_master = (master / "corners.json").is_file()
        blocks = list(grouped.items())
        dense = [b for b in blocks if math_master and len(b[0]) > 80]
        sparse = [b for b in blocks if not math_master or len(b[0]) <= 80]
        batches = [dense[i:i + 8] for i in range(0, len(dense), 8)]
        batches += [sparse[i:i + 56] for i in range(0, len(sparse), 56)]
        if not math_master:
            # Bound the class matrix size of each subtable. Group rows of
            # similar density to avoid large, almost empty right-hand classes.
            blocks.sort(key=lambda row: -len(row[0]))
            batches, group, columns = [], [], set()
            for row in blocks:
                rhs = {name for name, value in row[0]}
                if group and (len(group) >= 56 or
                              (len(group) + 1) * len(columns | rhs) > 17300):
                    batches.append(group)
                    group, columns = [], set()
                group.append(row)
                columns.update(rhs)
            if group:
                batches.append(group)
        subtables = []
        for block in batches:
            rows = [(dict(row), tuple(names)) for row, names in block]
            cols = {}
            for name in sorted({k for row, _ in rows for k in row}):
                key = tuple(row.get(name, 0) for row, _ in rows)
                cols.setdefault(key, []).append(name)
            pairs = {}
            for column, letters in cols.items():
                for (_, left), value in zip(rows, column):
                    if value:
                        pairs[left, tuple(letters)] = (
                            buildValue({"XAdvance": value}), None
                        )
            subtables.append(buildPairPosClassesSubtable(pairs, glyph_ids))
        if subtables:
            add_lookup(font, "GPOS", "kern", buildLookup(subtables, flags=8))

    # Use the short Q ahead of a descender. Apply this only within swsh.
    if (master / "swash.json").is_file():
        from fontTools.otlLib.builder import buildLookup

        glyph_ids = font.getReverseGlyphMap()
        rule = read(master, "swash")
        substitutions = []
        for sequence in (("next",), ("narrow", "third")):
            chain = ot.ReverseChainSingleSubst()
            chain.Format = 1
            chain.Coverage = buildCoverage(["Q.swsh"], glyph_ids)
            chain.BacktrackCoverage = []
            chain.BacktrackGlyphCount = 0
            chain.LookAheadCoverage = [
                buildCoverage(rule[key], glyph_ids) for key in sequence
            ]
            chain.LookAheadGlyphCount = len(sequence)
            chain.GlyphCount = 1
            chain.Substitute = ["Q"]
            substitutions.append(chain)
        add_lookup(font, "GSUB", "swsh", buildLookup(substitutions, flags=8))


def add_lookup(font, name, feature, lookup):
    layout = font[name].table
    idx = len(layout.LookupList.Lookup)
    layout.LookupList.Lookup.append(lookup)
    layout.LookupList.LookupCount = idx + 1
    for rec in layout.FeatureList.FeatureRecord:
        if rec.FeatureTag == feature:
            rec.Feature.LookupListIndex.append(idx)
            rec.Feature.LookupCount = len(rec.Feature.LookupListIndex)


def compile_face(master: Path, target: Path, *, math=False):
    cfg = read(master, "settings")
    glyphs = read(master, "glyphs")
    paths = {
        k: path_commands(v)
        for k, v in read(master, "contours" if math else "outlines").items()
    }
    hints = read(master, "hints")
    fb = FontBuilder(cfg["head"]["unitsPerEm"], isTTF=False)
    font = fb.font
    font.recalcTimestamp = False
    fb.setupHead(**cfg["head"])
    fb.setupGlyphOrder(list(glyphs))
    character_maps(font, cfg["encodings"], read(master, "unicode" if math else "cmap"))
    if math and (master / "variation_sequences.json").is_file():
        # Standardized variation sequences of the newly supported symbols.
        st = CmapSubtable.newSubtable(14)
        st.platformID, st.platEncID, st.language, st.cmap = 0, 5, 0xFF, {}
        st.uvsDict = {
            int(selector, 16): [(int(cp, 16), name) for cp, name in rows]
            for selector, rows in read(master, "variation_sequences").items()
        }
        font["cmap"].tables.append(st)
    fb.setupHorizontalMetrics({k: (v[0], v[1]) for k, v in glyphs.items()})
    fb.setupHorizontalHeader(**cfg["hhea"])
    names = {int(k): v for k, v in cfg["names"].items()}
    fb.setupNameTable(names, mac=False)
    os2 = cfg["os2"]
    os2["panose"] = Panose(**os2["panose"])
    fb.setupOS2(**os2)
    if not math:
        font["OS/2"].recalcUnicodeRanges(font)
    fb.setupPost(**cfg["post"])
    chars = {}
    for name, (width, _, pieces) in glyphs.items():
        drawing = list(place(paths, pieces))
        if not drawing and name in hints:
            raise ValueError(f"{name} has hints but no contours")
        if drawing and name not in hints:
            raise ValueError(f"{name} has outlines but no hint record")
        chars[name] = charstring(name, width, drawing, hints.get(name), cfg["private"])
    fb.setupCFF(names[6], cfg["cff"], chars, cfg["private"])
    fb.setupMaxp()
    layout(font, master)
    if math:
        buildMathTable(
            font,
            constants=read(master, "constants"),
            italicsCorrections=read(master, "italic"),
            topAccentAttachments=read(master, "accents"),
            mathKerns=read(master, "corners"),
            **read(master, "construction"),
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    font.save(target)
    print(f"{target.name}: {len(glyphs)} glyphs")
