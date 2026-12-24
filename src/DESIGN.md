# Designing and maintaining Intreccio

**Working guide for Intreccio and Intreccio Math 1.5.2** · 24 December 2026
Copyright © 2026 Quoc Ho.

Intreccio is a humanist book face for sustained reading, especially on pages where English, Vietnamese, Greek and mathematics alternate. A reader should be able to move from a paragraph to a displayed formula and back without feeling a change of hand. The main strokes carry the line at small sizes. Variation belongs in the way strokes swell, turn and leave the paper. Preserve enough space at the joins for those movements to remain legible.

This is the durable design brief, the source map and a set of working procedures. It assumes a fresh checkout and no access to previous conversations. Paths in commands start at the directory containing `build.py` and `readme.md`. The file you are reading belongs at `src/DESIGN.md`.

## Start a session

**For Codex CLI.** Start a design change with this instruction, followed by the specific request.

> Read `src/DESIGN.md`, the relevant entries in `changelog.md` and the tests for the affected glyphs. Reproduce the issue with the local build. Identify the selected glyphs, their shared sources and the layer responsible for the problem. Make the smallest coherent change across the affected family. Compare before and after at reading size, in context and enlarged. Run the relevant checks. Report what changed, what was deliberately preserved, and what still needs human inspection.

For a standing instruction, add one line to the project’s existing `AGENTS.md` or create it locally if absent. Keep the design reasoning in this guide.

> Before making changes to Intreccio, read the opening brief and the relevant sections of `src/DESIGN.md`. Use the supplied proofs and tests, preserve unrelated work and keep review material outside release archives.

| If the task concerns | Read first | Start the proof here |
|---|---|---|
| A comparison with another typeface | [Studying a reference](#studying-a-reference) | Match the word, size and setting before drawing |
| A shared stroke, serif or kink | [Source map](#source-map) and [Drawing the family](#drawing-the-family) | Specimen 3–7 and 13 |
| A loose word, ligature or apostrophe | [Text spacing](#text-spacing) | 6–7 and 9 |
| An accent or Greek character | [Languages and marks](#languages-and-marks) | 9–12 |
| An absent symbol, alphabet or script | [Mathematics](#mathematics) | 12–18 |
| An integral, radical or delimiter | [Operators and assemblies](#operators-and-assemblies) | 19–24 |
| A defect at small sizes | [Hints and rendering](#hints-and-rendering) | 5–6 and 17–18 at their intended sizes |
| A local build, review or release | [Build and verification](#build-and-verification) | [Test guide](../tests/readme.md) and [release history](../changelog.md) |

Use the [specimen](https://github.com/quoc-ho/Intreccio/releases/latest/download/Intreccio-Specimen.pdf) to judge a design in use. Use the [glyph book](https://github.com/quoc-ho/Intreccio/releases/latest/download/Intreccio-Glyphs.pdf) to identify a glyph ID, alternate or component. Use the [interactive specimen](../samples/Intreccio.html) to isolate text features. A glyph chart cannot tell you whether a paragraph reads well. When the guide is downloaded on its own, put it back under `src/` so that these links resolve.

### What to preserve

1. **The line comes first.** A beautiful curve that produces a dark knot in a 10-point word needs another pass. In an unfamiliar formula the distinctions between letters also matter. Test `l I 1 ℓ 𝓁`, `ο o 0`, `v ν`, `φ ϕ` and `ρ ϱ` in plausible contexts. Some related forms intentionally share a drawing.
2. **A steady hand with local variation.** Keep the rhythm of the main strokes, the shape of the counters and the direction of the stress. A shoulder can lean away from the stem. A foot can be shorter where two serifs face one another. The variation should have a visible reason.
3. **Economy with breathing room.** Close gaps that split a word into pieces. Leave the throat of an arch, the mouth of a letter and the space around a mark open. One pair may need tightening while the next needs loosening.
4. **Reuse by function.** Identify the native part that performs the same job. Reuse a complete drawing if it fits. Share a shorter run when only the entry or exit agrees. Give optical sizes and structurally different letters their own solutions.
5. **Keep changes attributable.** Preserve a control build. Change one cause at a time. Keep unrelated advances, glyph IDs, character mappings, style choices and layout behavior stable. A broad change needs a correspondingly broad proof.

Three kinds of evidence recur below. **Structural requirements** such as glyph order and valid masks are enforced by the compiler or verifier. **1.4 measurements** describe the approved reference build. An intentional redesign can change them with evidence and updated tests. **Optical judgments** require looking at words and formulas. Numerical minima are useful warnings, never a substitute for that reading.

## Studying a reference

Start with a question narrow enough to answer from a specimen. “Where does the thin stroke of η begin to thicken?” is useful. “Make the Greek look like font XXX” gives no stopping point. Write down the defect in Intreccio first, including a word that shows it and a related word that already works. In general, apply what you learn from other fonts to improve the current font rather. Never simply copy the outlines of other fonts.

### Make the comparison fair

1. **Identify what you can see.** Record family, edition, weight, optical size, roman or italic, language, feature settings, source, page or URL and date. Check that the requested font actually rendered. A substituted Greek run or a synthetic italic can invalidate a comparison. Label unknowns. A public preview does not identify the underlying Bézier construction, hints or kerning values.
2. **Prepare two comparisons.** First set both faces at the same point size and line length to see their effect on the page. Then match the apparent body height to study construction. For Latin, multiply the reference size by Intreccio’s measured x-height divided by the reference x-height at the same initial size. Check capitals separately at matched cap height. For Greek compare the body of ο and nearby lowercase letters. For operators align the math axis and compare the intended styles. Keep the aspect ratio fixed.
3. **Read at three scales.** At paragraph scale, mark changes of color, rivers, conspicuous words and breaks. At word scale, follow the white shapes under arches, between letters and around dots. At enlargement, locate extrema, inflections, the onset of a flare and the angle of a cut. Return to the original size before judging the result. An enlarged low-resolution screenshot can suggest where to look but cannot prove a kink.
4. **Separate the variables.** Compare feature-on and feature-off runs in the same engine. Compare the same letters between neutral neighbors, then between difficult neighbors. When measuring slope, use two sections of a long stem above and below the shoulder zone, away from the serifs. For a diagonal, measure thickness perpendicular to the local stroke. For a bowl, follow both edges around the turn.
5. **Describe the relationship in words.** Record where a thick stroke accelerates into a thin one, which edge stays nearly straight, what controls the counter, and how the ending responds to its neighbor. Mark which parts are direct observations and which are hypotheses. With image-only evidence use relative descriptions or ratios. Do not invent font-unit precision.

**Working from a terminal.** If a web preview is available, verify the rendered font for each script, especially Greek. Use a public specimen PDF when the preview omits a language or feature. Preserve the page number and setting. A container without a browser can still compare local PDFs. If the reference is unavailable, label the proposed explanation as a hypothesis and rely on the native controls. Never report a visual comparison based on a family name alone.

With Poppler installed, this example identifies embedded fonts and renders a page of the supplied specimen at two resolutions. Use the same commands on the corresponding candidate page. Keep each round of temporary review files in the project’s Git-ignored `proof/` directory. This includes comparisons, screenshots, interactive previews and trial font packages. Reserve `dist/` for release files.

```sh
mkdir -p proof
proof=$(mktemp -d proof/integrals.XXXXXX)
specimen=dist/Intreccio-Specimen.pdf
pdffonts -f 20 -l 20 "$specimen"
for dpi in 96 384
do
  pdftoppm -f 20 -l 20 -singlefile -r "$dpi" -png "$specimen" "$proof/integrals-$dpi"
done
printf '%s\n' "$proof"
```

At 96 dpi a 10 pt em spans about 13 pixels. Check that view at one image pixel per screen pixel. Use the larger rendering to locate the cause of an awkward gap. Compare fixed line breaks for local changes and natural reflow for reading rhythm. For a spacing change, overlay the two versions aligned on the first letter, then realign each letter at its own origin to separate movement from redrawing.

### What to look for

| Question | Useful controls | What the answer changes |
|---|---|---|
| Where does the pen appear to bear down? | `o e c` beside `n h`, then `ο θ ϕ` | Compare the axes of inner and outer curves. Shift the transition if the bowl is lifeless. Avoid uniformly thickening the entire loop. |
| What makes an ending feel related? | `a e c t`, `C G S`, italic `f` beside ∫ | Compare the last few stroke widths, the cut angle, the amount of flare and the white wedge just before the cut. Reuse the cut where the approach differs. |
| What makes a join feel effortless? | `n m h`, `Th`, `η π τ` | Follow the inside and outside tangents separately. Check the depth and width of the crotch, when the stroke gains weight and whether the stems remain distinct. |
| Is the apparent tilt consistent? | `minimum rhythm`, `η ι κ λ`, italic math variables | Distinguish the long-stroke inclination from the axis of a bowl, the angle of an entry and the sweep of a tail. Correct the part that drifts. |
| Is a gap really a spacing defect? | `noon nonono`, `osso cosmos`, `o’clock L’A` | Compare the minimum gap, the area above and below it and the sequence of gaps across the word. A narrow spot can coexist with a conspicuous hole. |
| What survives reduction? | `& i j ℓ`, `ể ễ Ễ`, `𝔢 𝔭 𝔪`, `𝔸` | Watch dots, counters, channels and hairlines at several pixel origins. Decide whether the remedy belongs to the drawing, an optical cut, the hint program or positioning. |

### Translate an observation into Intreccio

Use public specimens or material available for inspection. The reference provides a design question. Draw with Intreccio’s geometry. Do not trace silhouettes, extract proprietary outlines, fit control points to an image, import another face’s metrics or ship its previews. Keep a separate record of any actual source contributions and their provenance. The [origins](../readme.md#origins-and-license) and [notices](../OFL.txt) describe the inherited material.

| Reference used during development | Question worth revisiting | Intreccio’s answer and a failure to watch for |
|---|---|---|
| Adobe Caslon, particularly the `Th` joint | Can a joined capital retain the right-hand gesture of the free T? | Keep a small rise over the joint and a curved bracket underneath. Borrow the stem and flag from this style’s T and the shoulder from its h. A full second serif makes a lump. Erasing the rise leaves a one-sided bar. |
| Bembo Book and the family’s own ET Bembo ancestry | How much movement can related heads and exits share? | Compare `l b h d k` and `a e c t`. Share the vocabulary of cuts. Vary their placement with the counter. The lower exit of a and higher opening of e are both necessary. |
| Minion and Minion 3, Greek specimens | Where does the stroke turn, swell and release across a word? | Look at groups such as `ο θ ϕ`, `η π τ` and `ζ ξ ς`. Start from the native o and the rhythm of the h shoulder. Give the Greek letters their own joins and terminals. A common slant alone leaves the line mechanical. |
| Minion 3, accented text and punctuation | How is the space inside a stack or around a high quote distributed? | Nest the tone into the available space. Center the stack on the visible body of Intreccio’s letter. Fit both sides of the apostrophe and test the three-letter context. |
| Euler, STIX Two Math and Garamond-Math | What makes a mathematical alphabet or large sign recognizable when reduced? | Keep script movement, double-struck channels and operator structure distinct. Use Intreccio’s weight hierarchy, local cut angles, axis and surrounding spaces to relate them to the text. |

**A working experiment.** Suppose the top of *h* in *Th* looks heavy. Compare the ligature to the separate letters with `liga` disabled. Mark the left flag height, the right crest, the h stem and where the inner curve leaves the crossbar. Make one trial that changes only the inner bracket and one that changes only the facing feet. Hold the advance fixed. Read *Thin, Then, Theorem, Thương* and *Thị* beside *thin, human, office* at 9, 10 and 12 pt in all four styles. Reject a formally symmetric top that makes the ligature look darker than the neighboring word. If only one hinted rendering has the dark join, inspect the masks before redrawing.

Keep a short note with the proof so that a future maintainer can repeat the comparison.

```text
Problem and smallest example
Reference, exact style, source, size, renderer and unknowns
Observed relationship and competing explanations
Intreccio control glyphs, shared parts and constraints
Trials, held-fixed quantities and actual-size proofs
Accepted change, rejected alternative and reason
Affected glyphs, tests, residual risks and next check
```

## Source map

The four [text masters](Intreccio/masters/) and the [math master](IntreccioMath/master/) are independent static CFF sources. The [compiler](compiler.py) expands the shared geometry and builds layout from project data. A text change reaches Math only through a shared reference or an explicit matching edit. Never use the generated OTF or WOFF2 as the editable master.

### Landmarks in 1.4

All faces have 1,000 units per em. The OS/2 x-height is 430 and cap height 672. These are alignment references. Curves overshoot them. Read the relevant `settings.json` for actual blue zones. A 10° right lean is recorded as `post.italicAngle = -10`. Math contains sloped alphabets even though the font-wide angle is zero.

| Face | Glyphs | Advance of o | Advance of ℓ | Space / nonbreaking space | Th advance / left bearing |
|---|---:|---:|---:|---:|---:|
| Regular | 2,135 | 538 | 419 | 253 / 268 | 1,089 / 32 |
| Italic | 2,093 | 437 | 414 | 222 / 222 | 980 / 64 |
| Bold | 2,090 | 524 | 445 | 253 / 253 | 1,105 / 21 |
| Bold Italic | 2,080 | 471 | 450 | 236 / 236 | 1,048 / 58 |
| Math, unstyled characters | 8,222 | 541 | 410 | 200 / 200 | — |

The unequal Regular spaces are present in the 1.4 metrics. The equality checked in the italic tests applies to the two italic faces. A word-space change can alter a whole book’s line breaks. Treat it as a deliberate decision.

| Source | What it controls |
|---|---|
| `glyphs.json` | Ordered map of glyph names to `[advance, leftBearing, [[part, dx, dy], …]]`. Order is glyph ID order. Preserve it, append new glyphs and avoid sorted-key rewrites. |
| `outlines.json` in text, `contours.json` in Math | One closed path per local part. Coordinates are absolute integers in the part’s frame. Commands are `M x y`, `L x y`, `C x1 y1 x2 y2 x y` and `Z`. Separate disjoint contours into distinct parts. |
| [Shared.json](Shared.json) | A local path string beginning with `@` names an entire shared contour. A shared key must have owners in more than one master. Keep identifiers stable. |
| [Endings.json](Endings.json) | Open command sequences invoked with `&name dx dy` inside a contour. The enclosing path supplies `Z`. The verifier expects at least two source references per fragment. |
| `cmap.json` in text, `unicode.json` and `variation_sequences.json` in Math | Hexadecimal Unicode keys, glyph names and standardized variation mappings. Distinguish the code point, glyph ID, glyph name, part and shared path. |
| `settings.json` and `hints.json` | Naming, metrics, CFF private parameters, blue zones and per-glyph stems, masks, flex pairs and command counts. |
| `layout.ttx`, `classes.json`, text `exceptions.json` | Script and language registration, GDEF, GSUB, GPOS, anchors and pair lookups. Class and exception keys use the lookup and subtable indices. Reordering the XML can change their meaning. |
| `spacing.json` | Additive optical pair corrections. The compiler groups identical rows and columns. Inspect the final shaped run before selecting a value. |
| Text `punctuation.json`, `mark-kerning.json`, `swash.json` | Three-glyph punctuation fits, contextual neighbor clearance and contexts selecting the short Q. |
| Text `math-bases.json`, `math-marks.json` and [MathText.json](MathText.json) | Added text mark attachments and the required repertoire. The repertoire list does not supply the outlines. |
| Math `constants.json`, `corners.json`, `italic.json`, `accents.json`, `construction.json` | Global math parameters, local index fits, italic corrections, top attachment coordinates, variants and assemblies. |

### Trace a change before drawing

Read the raw JSON to find references. `compiler.read()` already expands them for outline files. For example, Italic `o` has advance 437 and left bearing 43. Its first part starts at translation `(42, -12)`. The left bearing follows the actual Bézier minimum, which can differ from a part’s translation. Italic `ổ` uses both o parts plus its marks. In 1.4 the two parts of italic o resolve to shared contours with **32 and 38 placements** across all five masters. Even Regular contains explicitly italic mathematical characters.

Run this read-only example from the project root. Change `focus` to a master and glyph name such as `("Regular", "T_h")` or `("Math", "u1D453.s")`. Replace `uses[:4]` with `uses` for the full list. Each result gives the style, glyph, local part and its two placement coordinates. The count is per part placement containing the key. It does not count repeated occurrences of a fragment inside one part.

```sh
python - <<'PY'
import json
from collections import defaultdict
from pathlib import Path

src = Path("src")
masters = {p.name: p for p in (src / "Intreccio/masters").iterdir() if p.is_dir()}
masters["Math"] = src / "IntreccioMath/master"
def read(p, key):
    return json.loads((p / (key + ".json")).read_text(encoding="utf-8"))

shared = read(src, "Shared")
owners = defaultdict(list)
targets = set()
focus = ("Italic", "o")
for style, p in sorted(masters.items()):
    paths = read(p, "contours" if style == "Math" else "outlines")
    for glyph, (advance, lsb, parts) in read(p, "glyphs").items():
        for part, dx, dy in parts:
            ref = paths[part]
            key = ref if ref.startswith("@") else f"{style}/{part}"
            path = shared[ref[1:]] if key.startswith("@") else ref
            keys = {key} | {w for w in path.split() if w.startswith("&")}
            for k in keys:
                owners[k].append((style, glyph, part, dx, dy))
            if (style, glyph) == focus:
                targets.update(keys)
assert targets, focus
for k in sorted(targets):
    uses = owners[k]
    print(k, len(uses), "placements", sorted({s for s, *_ in uses}))
    print(uses[:4])
PY
```

**Choosing an edit.** Move the placement when only an accent sits off center. Change a local contour for all its intended local users. Change a shared path or fragment only after reviewing its other users. To isolate one glyph, create a local part and redirect just that placement. Check that the old part still has a user, the shared path still has multiple masters and any required text–math matches survive. Search for independently drawn optical variants too. The reference walk cannot find a visually related drawing with no common key.

In 1.4 the 2,149 shared paths have 9,472 master references. There are also 1,898 fragments. The fragments have 6,918 source references and 21,170 expanded placements. A single fragment edit can matter more than a long diff. For `&Regular.exit 422 59`, the fragment `L -16 16` ends at `(406, 75)` before the part translation. The previous point supplies the start. The same fragment can arrive at two different angles if those previous points differ.

## Drawing the family

### Weight and direction

Regular sets the color of the page. The stems of *n* and *m* are about 79 units, those of *h* about 80. The family gained small amounts of downstroke weight and stronger rising strokes at the arches because the joins were fragile at low resolution. Protect the white under the shoulder. If a junction vanishes at reading size, put weight where the thin stroke enters the stem. A uniform offset changes both counters and makes crossing strokes disproportionately dark.

Italic is narrower, with its own entries, feet, turns and contrast. Check the long stems against the 10° axis, then cover the stems and look at how the curves move. The slant of the bowl, speed of the shoulder and diagonal of a terminal need room to differ. In the 1.4 Th ligatures, the T and h stems measure about 10.3° and 10.0° in Italic, 10.9° and 10.0° in Bold Italic. Straightening the capital to a common number would erase some forward movement.

Bold earns its weight in the main strokes. Keep the rising leg of A lighter than the descending one and leave air in *rn, rm, ri*. Watch both arches in *minimum*. In Bold Italic check that heavier entries do not close the eye of *e* or turn a row of arches into a single dark band. As a broad check on color, the 1.4 median ratio of bold to regular ink area over 52 Latin and 48 Greek letters was 1.38 upright and 1.35 italic. Compare similar letters individually before interpreting a median.

### Families of details

| Group | Relationship to keep | Optical check |
|---|---|---|
| `l b h d k` | Use the same ascender head and crest within a style and optical size. Match the underside to the local stem. Include barred forms, superior letters and the corresponding math cuts. | Compare *blind, behold, hidden*. A head can be aligned at the top and still look too heavy at the shoulder. |
| `i j m n p r u v w` | Keep related entries and dots. Look for `.start` in italic and `.entry` in upright forms where present. Upright d and u share the lower-right `.toe` with related forms. | Read *minimum, murmur, river*. Compare dot size and separation before and after a change to the stem. |
| `a e c t æ œ ft fft` | Share the final cut. Keep a’s exit low and the mouths of e and c open. In italic a and q the upper counter turns smoothly into the closing stem. | Check *react, creature, effect, cœur*. Inspect the small white notch before the exit. |
| `C G S` | Retain the softened upper-right points, C’s open lower cut and G’s bar. The G bowl has its own width. Use `CHead`, `SHead`, `SFoot` and their small-cap counterparts where applicable. Check cedilla forms. | Compare the point and the hollow beside it. The hollow needs a horizontal tangent and a plausible change in curvature on both sides. A sharp intentional tip and a kink in the following curve are different defects. |
| `n m h` and joined f forms | Keep each arch alive through the join. Match the shoulder and right exit after translation. Check *fh, ffh, Th*, the f head, the long ſ and the italic ĳ. | Look for a dark patch at the branch or a disappearing upstroke. Keep the two spaces under m balanced. |
| `x χ λ k N` | Keep the weight continuous where a curve leaves a diagonal. In italic x inspect the lower-right turn in both weights, all three math sizes and the corresponding text forms. | Inspect the silhouette in reverse contrast. Compare the inside and outside turns separately. A smooth outline on one side can hide a pinched stroke. |
| `T h Th` | `T_h.1` joins the style’s native T stem and flag to its h shoulder. Match the crest heights at both ends of T. The right crest retains a trace of the terminal. The bracket begins horizontally and turns tangent to the h stem. Facing feet in the uprights are shorter. | Overlay T and h separately at their own origins. Check the space immediately under the crossbar and at the feet. Follow the h into the next letter. |
| `Q`, small capitals and figures | Keep the two Q forms together in the right-hand classes for incoming kerning. Their tails justify different outgoing fits. True small caps need their own stroke widths, terminal cuts and accents. Maintain the rhythm of oldstyle figures within lowercase. | Try a preceding small capital and a following descender or dotted Vietnamese capital. Check tables for equal column advances and raised digits against punctuation. |

### Repairing a curve

1. Locate the defect at reading size, then inspect the filled shape, the counter and the control polygon at high magnification. Find the corresponding point in the other weight and any smaller math drawings. Check the closing segment across `Z` as carefully as an explicit segment.
2. At a smooth join P, let A be the last control before P and B the first after it. The incoming vector `P − A` and outgoing vector `B − P` should point in the same direction. Test a small normalized cross product **and a positive dot product**. Parallel vectors pointing opposite ways indicate a reversal. Use the actual segment direction on a line. Preserve intentional corners.
3. Compare curvature immediately before and after the join. Collinear handles can still produce a flat spot followed by a bump. Move a handle along the tangent before moving the node. Look for abrupt changes in thickness measured across the stroke, little inflections and near-zero handle lengths.
4. To merge two cubics, preserve endpoints, outer tangent directions and intended extrema. Compare the curves by distance in both directions, sampling more densely near bends. Check the other edge of the stroke, bounding box, winding and hints after integer rounding. Reject the merge if it erases a purposeful turn or crosses a mask change that cannot be preserved.
5. Keep exterior contours counterclockwise and holes clockwise. Verify counter containment, self-intersections, crossings and the rounded leftmost ink coordinate. A control handle or the first on-curve point may lie outside the true extremum.

In 1.4, 689 two-cubic fits were accepted with a largest sampled deviation of 0.43 unit. A separate pass adjusted 570 handles at 530 joins. These numbers describe what worked on those outlines. A point earns its place by controlling shape or hint behavior. Never optimize a font for the number of points removed.

## Text spacing

**Diagnose the scale of the problem before editing a pair.** Read a paragraph at natural width and justified, then the target word in several surroundings. Repeat with kerning off. If most combinations on one side look wrong, inspect the sidebearing and shape on that side. If a whole word floats between neighbors, inspect the space. If the problem depends on the third character, isolate punctuation, a combining mark or a substitution. If the problem appears only at a few pixel sizes, inspect the raster first.

### The italic stems

Compare *il li ill lilies listless* and *still* in both weights. Measure each stem at the same heights. Fit a line to the midpoints of the ink between 120 and 300 units above the baseline. Extending the sample into the entry stroke of *i* or the foot of *l* biases the result. The straight parts of *i*, *l* and *u* agree within 0.03° of each other, near 10°. Their median horizontal widths are about 72 units in Italic and 106 in Bold Italic.

Look at the spaces between successive stems before changing the advance. The changes to *il* and *li* cancel in *ili*. Check the dotted, dotless and accented forms at small sizes. The CFF top ghost hint at 444 on the body of *i* keeps its alignment consistent when a dot or an accent is present. Check the last stem of *fi*, *fl*, *ffi* and *ffl* below the crossbar and inspect the joins above it at display size.

### The italic s

Compare *os us si is so su ss* in both weights. Inspect *music*, *inside* and *succession* at reading size. To compare the bowls, average the midpoint between the outermost edges on each scan line in two bands, 15–95 and 335–415 units above the baseline. Measure the lean between those two averages. This is an optical comparison with *o*. The curves of *s* and *o* lean more than the straight stems.

| Bowl angle | Italic | Bold Italic |
|---|---:|---:|
| *o* | 13.3° | 15.1° |
| *s* in 1.5 | 15.9° | 18.3° |
| *s* in 1.5.1 | 12.8° | 15.0° |
| *s* in 1.5.2 | 13.3° | 15.1° |

Split the ink halfway between the two vertical extremes of the plain *s*. Sum the ink widths in each half at one-unit intervals. The upper half has 95.8% of the ink of the lower half in Italic and 96.0% in Bold Italic. After removing the 10° stem slant, the upper spans are 97.6% and 97.7% of the lower spans. Check the [measurements](../tests/coherence.py) alongside *sos*, *isles*, *glass* and *songs* so a smooth curve also reads well between other letters.

The shared contours `p2e2698ea209696` and `pe550b325539bcf` also supply 𝑠 and 𝒔. Check the separate joined cedilla, both levels of math indices and the two alternate bold weights. Changing the turns affects the fit of accents, the comma below and neighbors on both sides.

### The italic o lesson

In an earlier pass the italic word spaces occupied too much of the line. Tightening *os* could not fix that. Once the spaces were reduced to 222 and 236 units, the pair itself still looked wider than *so*. A further ten-unit adjustment in 1.4 brought the nearest clearances to 80.5 versus 79.2 units in Italic and 76.9 versus 76.6 in Bold Italic. The closest points slide along the curves as the letters move. A ten-unit kern need not remove ten units of minimum clearance.

| 1.5.2 shaped adjustment | Italic | Bold Italic |
|---|---:|---:|
| `os` | −43 | −39 |
| `so` | −34 | −28 |
| `il` / `li` | −7 / −24 | −5 / −21 |
| `om` | −11 | −7 |
| `to` / `op` | −28 / −13 | −24 / −13 |
| `bs` / `ps` | −28 / −28 | −27 / −26 |
| `wo` / `gg` | −21 / +31 | −23 / +37 |
| `oc` / `ốc` / `oß` | −14 / −14 / −18 | −14 / −14 / −17 |
| `ơs` / `øs` / `ǿs` | −39 / −25 / −19 | −39 / −26 / −19 |

**The number in the source is only one contribution.** For Italic `spacing.json` contains −33 for `o` followed by `s`. Existing positioning contributes −10. In Bold Italic these contributions are −28 and −11. Writing −43 into the Italic source row would overtighten the pair. Use the measured difference from the current total as a trial delta. Verify the new total after rebuilding. Never apply a text kerning recipe blindly to math lookups.

The following read-only check measures the change in total advance with `kern` enabled, keeping glyph IDs fixed. To check a mark, inspect the glyph offsets too. An offset can move ink without changing the advance.

```sh
python - <<'PY'
from pathlib import Path
import uharfbuzz as hb

def shape(font, word, kern):
    b = hb.Buffer()
    b.add_str(word)
    b.guess_segment_properties()
    hb.shape(font, b, {"kern": kern})
    ids = [g.codepoint for g in b.glyph_infos]
    assert 0 not in ids
    return ids, sum(p.x_advance for p in b.glyph_positions)

for style in ("Italic", "BoldItalic"):
    path = Path("build/otf") / f"Intreccio-{style}.otf"
    f = hb.Font(hb.Face(path.read_bytes()))
    f.scale = (1000, 1000)
    for word in ("os", "so", "om", "to", "op", "gg", "ổš", "ơs", "øs", "ǿs"):
        plain, w0 = shape(f, word, False)
        ids, w1 = shape(f, word, True)
        assert ids == plain
        print(style, word, ids, w1 - w0)
PY
```

Read *osso, cosmos, post, almost, most, top, common, morning, suggest, hôm, thông*. Compare *re/ri*, *th/Th* and *We/Wê*. Read the full passage in [the italic test](../tests/italics.py). It measures 76,986 units in Italic and 83,701 in Bold Italic, down from 76,999 and 83,715 in 1.5.1. A near-constant line length can conceal substantial local improvement or a pair of opposing errors.

### Contexts and features

- Fit a representative pair, then group by **the profile facing its neighbor**. The outside right edge of *o* works for many accented forms. The horn of *ơ*, slash of *ø* and acute of *ǿ* introduce exceptions. [The optical test](../tests/optics.py) covers 28 by 6 forms in each italic. Include *ổì* and *ổĭ* before extending the same adjustment to tall following letters.
- For `o'clock`, `o’clock` and `L’A`, inspect the gap on each side of the mark, then the clearance between the outer letters. `punctuation.json` supplies `[left group, separators, right group, extra advance]`. The middle glyph receives the extra advance. Single high quotes also move horizontally by half the adjustment, rounded down. Check the straight and curved forms separately, then stops, low quotes, dashes, ellipses, guillemets, slashes and brackets.
- A three-glyph rule in `mark-kerning.json` adjusts the first glyph’s advance for a particular second and third glyph. Keep all rules for one first glyph together when splitting subtables. Compare precomposed Unicode (NFC), decomposed Unicode (NFD) and a genuinely separate mark that cannot compose. Normalization can make two spellings agree without ever exercising the attachment lookup.
- Test `liga` on and off with *Th, ff, fi, fl, ffi, ffl, ft, fk, fb, fh, fj, fft, ffk, ffb, ffh, ffj*. Check the pair on each **outside** edge after substitution. Include `swsh` on Q and the contextual fallback, `smcp` and `c2sc`, and the text alternates `ss02` for ß/ẞ and `ss09` for the question mark.
- Test all ten digits under `onum/lnum` and `pnum/tnum`, then `sups`, `sinf` and `dnom` with and without oldstyle and proportional settings. Verify the actual substituted glyph, the advance and alignment. The earlier failures of superscript 3 and inferior 1 were visible only in particular combinations.

## Languages and marks

### Vietnamese

Position an accent on the **visible support** of the base. For E, use the span from the main stem to the tip of the top arm, giving the projecting left serif less influence. Center the lower dot independently on the foot. Align the apex through *Ê Ế Ề Ể Ễ Ệ*. Repeat for A and O using those letters’ own shapes, then for lowercase, small caps and italics. A shared circumflex can need distinct placement. In italic *é ẻ ê* follow the top of the sloping bowl. The earlier e corrections of 28 and 31 units were specific to those designs.

In *ế ề ể ễ* and *ắ ằ ẳ ẵ* the last two parts are the vowel mark and the tone. Look for `viet.` parts and the `lc`, `uc` and `sc` variants. The acute, grave and hook nest to the right of a circumflex. The grave relates to the right slope. The shallower circumflex belongs under a tilde. Fit the low end of a tone into the hollow of a breve. Preserve the gap when moving a stack as a unit. Check that the dot below *ị ỵ ệ* survives and that the horn of *ơ ư* still clears the next letter. The crossbar of đ must also work beside a tall neighbor.

Check part placements for precomposed forms and anchors for combining marks. Keep base hints stable, check the lower ghost hint of the compound circumflex across tones, and inspect the hook in *ẻ* separately from the bowl. Recheck the matching upright forms in Math. Read *kể chuyện, tiếng Việt, trở về, nét vẽ, chữ viết, cửa sổ*. Stress *Tề, Vẫ, fề, ếh* and lines of *Ẳ Ễ Ở* below descenders at 10 on 14 pt. A comfortable accent stack must also fit the line above it.

### Greek

Read a Greek word between Latin words, then a Greek paragraph, then the same letters in a formula. Compare *ομοιότητα, μαθηματικά, λόγος, ρυθμός* beside *modulation, mathematics, method*. Watch the distribution of dark entries and light exits. Preserve the distinction between an isolated mathematical variant and the ordinary letter in a word.

- Start with the round group. Regular omicron takes its cue from the Latin bowl with its own fit. Italic ο relates directly to italic o. Compare θ and ϕ for counter shape and keep both openings of ϕ clear, especially in the heavier cuts.
- Follow the shoulder of η against h. Compare π with τ at the head, then ζ, ξ and final ς on entry and return. Let λ and χ turn into their diagonals smoothly. Check the upper counter of β and the joins of ω. Judge the long italic stems against 10° and the terminals against their neighbors.
- Trace `greek.` in [Shared.json](Shared.json) and `Greek.` in [Endings.json](Endings.json). Keep each serif full-size drawing consistent across the text style, its explicitly styled Unicode counterpart and Math. Fit sidebearings, top attachments and smaller math outlines separately. Corresponding shapes may have separate IDs for positioning.
- Check *ΓΑ, Υ Ύ Ϋ, ι ί ϊ ΐ, υ ύ ϋ ΰ*, both σ and ς, and *θ ϑ, φ ϕ, ε ϵ, π ϖ, ρ ϱ*. Preserve the Greek base in Ϋ and the space between the acute and the two dots. Run the [Greek checks](../tests/greek.py) for the four text styles, web versions and shared math drawings. The 1.4 repertoire covers monotonic Modern Greek. Full polytonic support remains outside that repertoire.

## Mathematics

**Reproduce the exact input.** Keep the document class, math style, chosen ranges, explicit spaces, macros, font paths and setup file in the first reproduction. Reduce it one variable at a time. Record the character, selected font file, glyph ID, optical size and position. Compare the same expression in direct Unicode, as a command and inside the user’s macro. A redefinition of `\mathsf` that uses `\text` will select a text family. Use `\symsfup{l}` to exercise a mathematical sans-serif l specifically.

### The lesson of ℓ

A warning naming `Intreccio-Regular.otf` identifies the face asked to draw ℓ. It does not by itself identify the macro that selected it. Plain `$\ell$` can use Math while an operator or a text-backed alphabet asks a text face for U+2113. Compare these with [the amsart test](../tests/math-operators.tex) and check the log with `\tracinglostchars=3`.

```tex
% Preamble, after amsmath and unicode-math
\DeclareMathOperator{\len}{\ell}
% Document
$\ell \quad \mathrm{\ell} \quad \len(w) \quad \overline{\mathbb Q}_{\ell}$
$\hat{\ell}_i^2 \quad A_{B_{\ell}}$ and text ℓ
```

Regular `uni2113` shares the two math contours, fitted at 419 units in text and 410 in Math. Check the top anchor over the loop and the bottom anchor under the descending stroke. The other text styles have their own fits. Distinguish script ell U+2113 from mathematical script small l U+1D4C1. Substituting one code point for the other loses meaning.

**When adding coverage**, inspect [MathText.json](MathText.json) and the actual installed `unicode-math-table.tex`. In table 0.8r, Math covers 2,437 distinct code points. All four text faces cover the 1,043 mathematical alphabet targets within the project’s 1,257-character text list. If the table changes, review the new character classes and where they are typeset. Add intentional mappings, append IDs, draw or reuse appropriate forms, fit them, hint them and verify desktop and web. A nonzero glyph ID alone does not prove the intended character appeared.

For the added text bases, `math-bases.json` stores three anchor pairs for above, below and overlay. In `math-marks.json`, `[class, x, y]` uses those anchors for classes 0–2. Classes 3 and 4 use the right ink edge for upper-right marks and the annuity sign. Preserve zero mark advances. Check actual mark attachment with a noncomposing sequence. Test ordinary, roman, italic, bold, bold italic and operator contexts with two nested index levels in [the alphabet test](../tests/math-alphabets.tex).

### Maintaining the alphabets

- **Serif alphabets.** Reuse the corresponding full-size text contours. Keep independent IDs where lookup by code point matters. Thirteen Greek capitals per serif style share Latin contours and hints while retaining Greek identities for spacing. Compare styled Unicode directly with the result of `\symup`, `\symit`, `\symbfup` and `\symbfit`. The optional setup routes `\mathbf` to math symbols.
- **Script and double-struck.** Keep the motion and open turns of the Euler-derived script distinct from the text italic. In 𝔸 the heavier inner right stroke must continue above and below the crossbar. Compare 𝕍, 𝕄 and ℝ. Preserve the light channel through each join at small sizes. Recheck the counters when increasing the dark stroke.
- **Fraktur.** Preserve the crowns of 𝔦 and 𝔧, white bands in ℑ and 𝔍 and fine returns in 𝔐, 𝔊 and 𝔭. Include the older Unicode positions ℭ ℌ ℑ ℜ ℨ. The 52 regular Fraktur letters have separate `.s` and `.ss` forms, wider by 22 and 42 units respectively before scaling. Strengthen a fine return locally. Uniform expansion can close the eye of 𝔢.
- **Sans, monospaced and dotless.** Test upright sans I, i and l with a follower. Keep the stems of reduced italic dotless i and j identical to their dotted partners. Check `dtls` under accents and `ssty` at both script levels. Preserve the 544-unit monospaced cell. Glyph book pages 234–236 pair the 114 added optical forms with their full-size models.

Inspect [math layout](IntreccioMath/master/layout.ttx) for feature coverage. Stylistic set numbers have different meanings in text. In Math, compare `ss01` double-struck alternates, `ss02` partials, `ss03` script capitals, `ss04` and `ss05` heavier forms, `ss06` barred ℏ, `ss07` round-ended integrals, `ss08` alternate script, `ss09` tilde forms, `ss10` h and ℏ variants and `ss11` larger signs. Check what actually substitutes in the chosen style. The `.altwt` opening delimiters for the heavier forms have distinct IDs for spacing while keeping the original outlines, widths and extensible parts.

### Which adjustment owns the gap?

| Symptom | Inspect first | Control to preserve |
|---|---|---|
| The d is too far from f in `df_x` | [Math pair spacing](IntreccioMath/master/spacing.json), final GPOS and the selected d and f | Keep the x fixed relative to f. |
| The x sits too far under f | `corners.json`, base `BottomRight` and index `TopLeft`, actual height and scale | Keep `df` unchanged. For an upper index inspect `TopRight`, `BottomLeft` and italic correction. |
| A hat misses the head of f | `accents.json`, base origin and the accent’s own attachment | Compare upright, italic, bold and bold italic. Check the unaccented base with scripts. |
| An isolated index fits but the next letter hits | Script advance, left corner, script origin, following glyph and `SpaceAfterScript` | Include the following letter in every proof. Avoid changing global space for one narrow glyph. |
| Both indices together are cramped | Superscript and subscript shifts, minimum gap, depth, actual box extents | Compare each alone and the same pair on unrelated bases before changing a constant. |
| A wide accent or limit hits only in a complex box | Inspect the final LuaLaTeX boxes and compare with the optional setup enabled | Preserve ordinary combinations, explicit glue and the behavior of the OTF alone. |

**Adjacent letters.** For a HarfBuzz probe set the buffer script to `"math"` after guessing properties and choose `ssty` values 1 and 2 for the reduced designs. See `verify_differential` in [the verifier](verify.py). In 1.4 the italic mathematical pair 𝑑𝑓 takes −173 units, then −161 and −154 in the two reduced designs. Literal upright `df` and 𝑑𝑡 both take zero. Plain `df` in TeX math can select 𝑑𝑓 before shaping. The head and tail of f meet different parts of g, hence 𝑓𝑔 takes −231 and 𝑔𝑓 takes −84. Store the full adjustment for a math pair in one effective lookup. Overlapping lookups can add in HarfBuzz while LuaLaTeX uses just the first. Keep the capital classes working for `VA`.

For `u1D451.s` retain both `u1D453.s` and `u1D453` as right-hand entries with the same value. One engine can see the substituted right glyph while another looks up the original character. Repeat for `.ss`. Only one entry should apply per pair. Check `df_x`, `a_{df}` and `a_{b_{df}}` in actual math.

**Attachments.** A corner is `[heights, values]` with one more value than heights. Empty heights give one constant correction. Check ink at the height where the index approaches, especially near a long tail. Full-size italic f has advance 622, top attachment 519 and lower-right correction −155. Its top attachment differs from upright f at 298, bold f at 300 and bold italic f at 530. Fit the hat to the head. For ℏ use the italic h structure and a bar related to italic ł. Keep the corresponding corners and accent positions aligned across the h family.

**A follower changes the answer.** Compare `V_{\symsfup{l}}` with `V_{\symsfup{l}}\Gamma`, then nest both. The sans l advances are 204, 256 and 270. At 70% scale the added 52 units buy 36.4 units in the parent. Moving the index origin by 12 more gives the following Γ 48.4 extra units in that setting. Inspect the distance from V to Γ as well as V to l. At larger point sizes LuaLaTeX can use a full-size drawing in the index. Adjusting only `.s` can leave the defect there.

**Global references.** In 1.4 the axis is 250, script scales are 70% and 50%, subscript shift 250, superscript shifts 430 and 300 cramped, minimum gap 250 and space after a script 50. These constants interact with the boxes and style. Measure the result in the engine. Try 10, 14.4 and 17.28 pt first. Extend to smaller settings and 20.74 pt when selection changes. Include `\hbar_i^2`, `f_{i_j}^{T^2}`, `\hat{f}_i`, `\widehat{f}_k^W`, `\symbf{A}^{j}_{i}` and `\sum_{r=0}^{n}a_r`. Look for a detached index as well as a collision.

## Operators and assemblies

### Keep the same hand at a larger scale

Set each sign in a formula, then beside its text relatives. Compare the dark strokes across the axis, the bracket under the serif, the counter and the approach to a terminal. Enlarge a display sign selectively so it carries a taller line without turning into a blot.

| Group | What to keep in the proof |
|---|---|
| ∏ ∐ beside H Π | The product’s uprights measure 92 across the axis with 30-unit serifs inline, 108 and 36 in display. Rotate the product through half a turn for the coproduct. Inspect the two joins and the gap between facing feet. |
| ∑ beside Σ Z | Give the lower arm more weight, check both right terminals and follow the change in thickness along the diagonal. Keep the inline combined sum and integral below the 1,300-unit display threshold. Confirm selection of both sizes. |
| ∫ ∬ ∭ ⨌ beside italic f | Relate the upper turn to f. The middle stroke is about 71 across inline and 95 in display. Reuse a single integral contour within each design. The repeated steps are 324 and 428, or 340 and 408 with `ss07`. Adjust translations, advance and hints together. Fit rings over the entire group. |
| ∩ ∪ ⋂ ⋃ ∧ ∨ ⋀ ⋁ | Compare paired heights, cuts, junction weight and optical centering. Check the smaller relatives on the axis and the large forms beside their limits. |
| + − ± ⊖ ⊝ ⊠ ≝ ≞ | Keep the intended connections and separations. Inspect tiny white cuts and the tilde gap in stacked relations. Match the small letters above equality to `d.ss e.ss f.ss m.ss`. |

### Integral spacing has three separate causes

1. **Sign and limits.** In `glyphs.json` check the ink bounds and advance. In `italic.json` check the correction. The ordinary inline values are 626 and 242, display 898 and 432. The alternate display contour integral has correction 392. A larger correction can move a lower limit under a ring or arrow. Inspect both edges of that limit and the following delimiter. Compare `\oint_i\{x\}` and `\varointclockwise_i(x)`, wide and narrow lower limits, upper limits alone, both, `\limits` and `\nolimits`.
2. **Operator to integrand.** Inspect the completed box and TeX’s automatic thin space. A lone lower limit can set the box width. The optional [LuaLaTeX package](../samples/intreccio.sty) considers the fixed automatic 3 mu glue in the outer list. It compares opposing ink in horizontal strips after limits are set. It can tighten a loose gap or open a crowded one. Keep the numerator, rule and denominator in the test. A short lower limit can hide a dangerous upper hook. Test `\int_{\prime}\frac1x` at 14.4 pt and `\int_{\prime}\frac{\mathbf{T}}x` at 20.74 pt with `ss07`. Compare roots and parenthesized terms before generalizing a fix to every box.
3. **Integrand to differential.** In `\int_a^b f(t)\,dt` the author supplied `\,`. The more closely spaced example on page 20 uses `\mkern1.5mu` here. Neither the letter pair 𝑑𝑓 nor the integral’s bearing owns this gap. Preserve explicit positive and negative spacing. Test an unrelated operator as a control.

Compare the stock OTF with the version using the setup. From `samples/`, the following lines go after loading `unicode-math`. Remove the `RawFeature` option for the ordinary design. Keep the font and helper from the same build. The helper assumes Intreccio Math is family 0.

```tex
\usepackage[manual]{intreccio}
\setmathfont[Path=../build/otf/,RawFeature={+ss07}]{IntreccioMath-Regular.otf}
```

To isolate a behavior, define the relevant switch **before** loading the package. `\def\IntreccioSkipIntegralSpacing{}` suppresses the integrand adjustment alone. `\def\IntreccioSkipAccentSpacing{}` disables the entire clearance callback, including the integral adjustment. Compare a wide accent with an upper script and a contour integral with a lower limit. The base letter’s corners cannot describe every accent above it.

### Delimiters, radicals and long bars

In [construction.json](IntreccioMath/master/construction.json) keep variant advances increasing, layouts reachable and connector lengths sufficient for the 26-unit minimum overlap. Test just below and above each transition, then with several extenders. Inspect seams, the weight of the rule, the axis and symmetry in paired delimiters. Compare a fraction, matrix, cases and tall nested radicals. Keep the 50-unit fraction and radical rules visually related.

For `\sqrt[3]{x}` and `\sqrt[n+1]{\frac{a}{b}}`, inspect the degree against the rising stroke independently of the top bar. The 1.4 kerns before and after the degree are 142 and −220, with a 59% bottom raise. If only very tall signs clip, compare PDF viewers and the actual box. At six em or more the setup can emit radicals and bars as vector paths with the original measurements. Use `\def\IntreccioSkipTallSigns{}` to compare ordinary font output. A viewer defect should not drive a change to normal-size radical proportions.

## Hints and rendering

**Start from the failed pixel size.** Save the renderer, font file, pixels per em, horizontal and vertical origin and mode. Compare native CFF hints with unhinted, light and automatic modes. Repeat at neighboring sizes and shifted origins. A thin join that disappears in every mode deserves an outline check. A stem jumping only under native hinting suggests a zone, stem or mask problem. A defect confined to an index may be in the selected optical drawing.

### Editing a hint record

1. Expand all parts and fragments in drawing order. Count every `M`, `L` and `C`, excluding `Z`. Store this count in `commands`. Review every glyph that owns the changed path. Moving an edge can invalidate a stem even if the count is unchanged.
2. Check `h` and `v` stem pairs against the positioned outline in glyph coordinates. Preserve intended ghost hints and the face’s own alignment zones and standard widths. The geometry pass expects 1–96 stems on an inked glyph. Empty arrays while drawing are temporary. Blank glyphs need no ink hints.
3. A mask is `[command position, kind, active stem indices]`. Count from zero, horizontal stems first, then vertical. Distinguish `hint` from `counter`. A changing hint program needs an initial mask at position zero. After inserting a stem, remap the indices. After merging segments, remap command positions and verify every `flex` still starts on the intended pair of cubics. Check for simultaneously active conflicting stems.
4. Rebuild and inspect the rendered word. Compare plain and accented forms with the mark hidden in a separate proof. The body should lock to the same rows. Keep the fork of y aligned while the descender follows its shape. On Regular small-cap G a single upper horizontal stem aligns point and shoulder. Check its accented variants separately.

### Reading the raster tests

The full geometry pass covers 8, 10, 12, 14, 16, 18, 24, 36 and 48 pixels per em. [The additional raster test](../tests/island.py) varies the size in quarter-pixel steps and shifts the origin. Inspect *i j & Th y m ẻ ễ ℓ 𝔢*, the index alphabet, figures and representative signs. Check dots, the connection of the arch, counters and the continuity of light strokes. Use actual pixels for the decision and a nearest-neighbor enlargement for diagnosis.

The 48/255 threshold in the raster checks makes a useful distinction between lost ink, a disconnected stroke and a filled counter. A small ℓ loop can fill at an unlucky alignment even when the stroke remains intact. Read the grayscale sample alongside the counts. Check what an attempted repair costs at other alignments and larger sizes. Never infer universal screen quality from a pass on one FreeType build.

## Build and verification

### Establish a trustworthy baseline

Work in a clean copy or separate worktree. Preserve local work and an untouched control. Check which files are already modified. Compare using explicit file paths so an installed font with the same family name cannot mask the change. For a first run on a source checkout, use a fresh output directory outside the package.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python build.py --web
python build.py --web --out ../baseline --jobs 2
python src/verify.py ../baseline/otf
diff -qr build/otf ../baseline/otf
diff -qr build/web ../baseline/web
```

Compare the five OTFs and four WOFF2s against the corresponding release ZIP or the checksum manifest from an approved [test run](../tests/readme.md#local-results). A second build of the same sources checks reproducibility. Investigate unexpected differences before relying on the comparison.

### Iterate on the actual candidate

From the project root, build the working copy in the standard location. Most tests and the sample documents read `build/` even if a previous compile used `--out`. Keep Python assertions enabled. The basic checks below use the pinned dependencies. The coverage check also needs the TeX table, discoverable with `kpsewhich` or supplied as a path argument.

```sh
python build.py --web
python src/verify.py
python tests/optics.py .
python tests/italics.py .
python tests/greek.py .
python tests/coverage.py
```

Use the [test guide](../tests/readme.md) for the additional dependencies, scope and full commands. For LuaLaTeX, check that `kpsewhich lualatex.fmt`, `kpsewhich fontspec.sty` and `kpsewhich unicode-math-table.tex` locate the installation. A TeX binary alone is insufficient.

| Change | Add these checks |
|---|---|
| Outlines, spacing, anchors, hints or shared parts | `bash tests/run.sh` runs the geometry, coherence, fragment, attachment, raster and text pair checks in a new measurements directory. Inspect its logs and the flagged shapes. |
| Italics, language support or text features | `python tests/italics.py . --tex` compares LuaLaTeX Node and HarfBuzz. Test actual words in the browser with the matching WOFF2s. Inspect composed and decomposed accents and both edges of substituted ligatures. |
| Math alphabets, indices or accents | `python tests/math_test.py . --suite quick --jobs 1 --points 14.4` and repeat at 10 and 17.28. Use `--suite ell` for ℓ. The longer `--suite all` includes the other suites and omits `quick`. |
| Operators or helper | `python tests/operators.py .` and `python tests/operators.py . --points 8 --all-indices`. Run `python tests/integrands.py .` at default and `--points 14.4`, then `--points 20.74 --quick`. Compare both integral designs with and without the setup. |
| A finished candidate | Run the [sample build sequence](../readme.md#tall-signs-and-sample-documents) from the package root. Check logs, actual embedded fonts and the resulting pages. Run the specimen and glyph index twice. Recheck the user’s original document or minimal reproduction. |

**Read the tests critically.** The pair scan isolates eligible post-substitution glyphs in a Latin run with a Vietnamese language tag. It screens gaps below 20 units for pairs in the original ranges and 25 where a later glyph participates. These are safety thresholds. A pair that clears them can look too loose or too tight. The scan does not exercise every contextual substitution. The curve scan records joins turning 4° to under 34° with handles longer than nine units. Classify each suspect as a purposeful branch, an intentional corner or a defect by inspecting the drawing.

**Accept a change only with evidence.** Keep the original example, a successful neighbor and a difficult counterexample together. Switch the order of the before and after proofs, cover their labels and reread them at the intended size. Document which variant reads better and why. If a change helps only the enlarged view, loses a counter at small sizes or displaces a previously good neighbor, revise it or keep the existing design. Add the smallest useful regression case. Some 1.4 tests encode exact counts, glyph IDs, metrics and widths. Update an expectation only after inspecting the intended difference. Retain controls for everything meant to stay fixed.

### Hand off a change or cut a release

- For a working change, report the affected source keys and owners, measured before and after values, proof words or formulas, tests run, limitations and the next useful visual check. Keep the design reason here when it will affect later decisions. Put the dated change in [changelog.md](../changelog.md). Reserve the readme for installation and use.
- For a release, reconcile `settings.json`, version checks, OpenType name IDs 3 and 5, CFF version and `head.fontRevision` across all nine files. Version 1.5.2 uses CFF 1.5.2 and revision 1.502. Preserve the family and style names, installable embedding setting `fsType=0`, Quoc Ho’s copyright and all upstream notices. Check that every copy of `OFL.txt` in the font ZIP starts with `Intreccio and Intreccio Math 1.5.2` for this release. Update the project heading for each new release and preserve the SIL OFL 1.1 license text.
- Retain the documented ETbb, ET Bembo, XETBook, ETBook, Cardo, Garamond-Math, Euler and STIX Two provenance. Distinguish incorporated material from visual studies. Avoid reintroducing retired family names into distribution files.
- Rebuild from clean sources. Verify the packaged fonts against the checksums from the reviewed build. Test the examples from a fresh extraction. Include `intreccio.sty` beside the OTFs and the compiled guide at `doc/intreccio.pdf`.
- Run `python tests/check_release.py dist/Intreccio-Fonts.zip`. Keep reports, comparison proofs, caches and TeX intermediates out of the ZIP. Publish the specimen and glyph sheet separately. A documentation-only edit should leave all nine font files byte-identical.

The last proof is an ordinary page. Read a few lines without looking for the edited letter. Let the eye pass through prose, accents, italic passages, small indices and a displayed formula. If a detail repeatedly draws attention away from the argument, return to that line and identify which relationship has changed.
