# Editing Intreccio and Intreccio Math 1.4

Copyright © 2026 Quoc Ho.

All five faces use 1,000 units per em. The italic text faces have a 10° inclination. The full-size Latin and Greek alphabets share drawings across text and mathematics. Their bearings and accent positions can differ.

## Files and coordinates

The four independent text masters are in [Intreccio/masters](Intreccio/masters/). The math master is in [IntreccioMath/master](IntreccioMath/master/). The compiler builds OpenType CFF fonts directly from these sources.

| File | Editing convention |
|---|---|
| `glyphs.json` | Order is glyph ID order. Each record holds advance, left bearing and a list of `[part, dx, dy]` placements. |
| `outlines.json` or `contours.json` | Each part is a closed path in local absolute coordinates. Use `M x y`, `L x y`, `C x1 y1 x2 y2 x y` and `Z`. The second filename belongs to Math. |
| [Endings.json](Endings.json) | Reusable sequences of open path commands. Insert `&name dx dy` in a contour to translate the named drawing. |
| [Shared.json](Shared.json) | An entry beginning with `@` in a master refers to a path here. Each key is a stable identifier. |
| `cmap.json` or `unicode.json` | Hexadecimal Unicode value to glyph name. Math also has `variation_sequences.json`. |
| `settings.json` | Naming, metrics, CFF private values, vertical alignment zones and embedding permissions. |
| `hints.json` | Horizontal and vertical CFF stems, optional masks and a command count. Mask indexes refer to the horizontal stems first. |
| `layout.ttx` | Script, language, feature, lookup and mark attachment structure. |
| `classes.json`, `exceptions.json` | Class and individual positioning data for the lookups in the layout file. |
| `spacing.json` | Final text and math pair adjustments in design units. The compiler groups identical rows and columns into kerning classes. |
| `punctuation.json` | Each row gives left glyphs, punctuation, right glyphs and extra advance. The correction belongs to the middle glyph. Single high quotes move by half of that amount to share the added space. |
| `mark-kerning.json` | Each starting glyph maps to rows of `[second, third, extra advance]`. These rules keep a separately attached mark clear of the neighboring letter. |
| `swash.json` | Following glyphs that select the short form of Q when the optional swash would interfere. |

### Mathematical letters in text

[MathText.json](MathText.json) lists the 1,257 code points required in every text face, the subset of 1,043 `mathalpha` entries, and the ordered Greek alphabet used for checks. It describes coverage. The editable drawings remain in the five masters. The release keeps all previous IDs and appends additions to each text master.

For `uni2113`, Regular uses the Intreccio Math paths and a 419-unit advance. The math advance is 410. Edit the italic and bold variants in their own masters. Retain the two contours and check the inner loop at small sizes. The letter has an independent top anchor and a bottom anchor under the descending stroke. Keep it distinct from Latin l and U+1D4C1.

Each text master's `math-bases.json` contains three (x, y) pairs per added base for marks above, marks below and overlays. The `math-marks.json` entries are [class, x, y]. Classes 0, 1 and 2 use those pairs. Classes 3 and 4 use the right ink edge for upper-right marks and the annuity sign. The compiler derives these positions from the Bézier bounds, then registers both existing and new mark coverage in GPOS. Each mark has zero advance.

Use [the operator test](../samples/Intreccio-Operators.tex) for `\len`, `\mathrm`, nested indices and text accents. Run [the release checks](../tests/readme.md) after editing the contour, anchor or spacing data.

### Fitting the Th ligature

The local part `T_h.1` joins the leading flag and stem of the style’s T to the arch of its h. Check the crest at the left and right ends against T. The inside curve starts horizontally and ends tangent to the h stem. The left and right flags should rise to the same height. Compare the two facing serifs in the uprights at text sizes. Their inward reach is deliberately shorter than on the separate letters.

For italic o, edit the additive pair values in `spacing.json`. Check the result after all kerning lookups, including the class values. Compare *os*, *om*, *top*, *most*, *common*, *hôm* and *thông* in both weights. Watch the accents before extending a correction to all members of a class.

The total adjustment for *os* is −39 in Italic and −38 in Bold Italic. Compare the facing curves with *so*. The horn of *ơ* reduces the available space, as does the slash of *ø*. Use the separate settings for those forms even when adding a mark. After changing any of these values, run [the optical size and spacing test](../tests/optics.py).

In Italic and Bold Italic, keep the ordinary space and the nonbreaking space equal within each face. Check word breaks in a justified paragraph as well as the natural width in a single line. With kerning enabled, compare *re* with *ri*, *th* with *Th* and *We* with *Wê*. The two weights have different clearances. The italic letter widths stay fixed when the kerning feature is disabled.

If a separately attached accent projects into a neighboring letter, adjust that context in `mark-kerning.json`. A rule acts on a sequence of three glyphs. When dividing the coverage into subtables, keep all rules for a given first glyph together so that the contextual lookup still reaches every matching sequence. Recheck the desktop and web fonts with the italic test.

### Reusing endings

The compiler expands `&name dx dy` before placing the complete contour. The translation is relative to the local contour origin. For example, `&Regular.exit 422 59` expands to a line ending at (406, 75) because the fragment contains `L -16 16`. The point immediately before this command determines the start of the cut. Use distinct translations for each terminal height. Place a shared head at its crest and keep the underside tangent to its stem.

Fragments contain absolute `M`, `L` and `C` coordinates in their own local frame. Only the enclosing path supplies `Z`. A fragment may serve shared paths and face-specific paths. The hint masks and command counts refer to the expanded drawing. Run `python3 src/verify.py` after building to check the placement of the common heads and the use of the terminal cuts.

The upper returns of upright *C* and *S* use the style’s `CHead` and `SHead` fragments. The corresponding `smallCHead` and `smallSHead` fragments serve the small capitals. The same cut continues into forms with a joined cedilla. Use `SFoot` and `smallSFoot` for the lower turns. The bowl of *G* has its own curvature. Keep its angle close to that of *C* in the same style without forcing the two bowls to the same width.

Check the point where the nearly vertical cut meets the short rising curve. At the neighboring hollow, the two curves must share a horizontal tangent. Compare their curvatures on either side of that tangent. The verifier checks the main forms and the two script sizes separately. On Regular small-cap *G*, a single upper horizontal stem aligns the tip and shoulder in the rasterizer. Retain the separate accent hints when editing this area.

When editing the text spacing, check the words *minimum*, *morning*, *honneur*, *những*, *hôm* and *thường*. Check the two arches of *m* at small sizes. Test both the bare *h* and the exits of *Th*, *fh* and *ffh*. Compare precomposed and decomposed accents with common ligatures enabled.

The short and long versions of *Q* share the same incoming kerning. Keep both glyphs in the same right-hand classes when editing the pair tables. Their tails have different reach, so their outgoing kerning can differ. Test a preceding small capital with both the swash and small capitals enabled.

The 1,898 fragments in `Endings.json` have 6,918 references across the sources. Expansion gives 21,170 placements across the five desktop fonts. Check the endpoints as well as the explicit commands. Two copies of the same open curve can have different tangents if they start at different points. When simplifying two cubics, check the maximum deviation, the tangent at each outer end and the counter on the other side of the stroke. Recalculate hint mask positions if the number of commands changes.

The 2,149 shared paths cover 9,472 master references. A path may also serve many glyphs within a face. Before changing it, check every placement. For a local variant, replace the reference with a private path string or point just that glyph at a new part. After any edit, check the left bearing and the positions of accents, ligatures and small capitals.

Exterior contours run counterclockwise and counters run clockwise. Check joins at large size, then reduce the sample. A tangent aligned on the drawing board can still give a dark spot at 12 pixels. Check the derivative direction and the neighboring stroke widths before adding a new point.

## Serif Greek

Look for the paths beginning with `greek.` in [Shared.json](Shared.json) and the runs beginning with `Greek.` in [Endings.json](Endings.json). Compare π with τ and ζ with ξ and final ς before changing the entry or the descending return. The regular omicron follows the Latin bowl with a width adjustment. The italic omicron and the shoulder of eta use the italic text forms as their models. Keep the body slope at 10° and judge the turns separately from the long strokes.

Use the same full-size drawing in text, the explicitly styled Unicode alphabets and the corresponding math glyph. Adjust bearings and accent attachment positions independently. The two smaller math sizes have their own contours. Test both openings of ϕ and the upper counter of β in all weights. For a change to Υ, check Ύ and Ϋ as well as the unaccented letter.

Monotonic vowels reuse their base and carry positioned mark paths. Keep the two dots of ΐ and ΰ clear of the acute. Check Greek vowels in canonical composed and decomposed forms with `python tests/greek.py .` from the project root.

## Vietnamese vowels

The last two parts in *ế ề ể ễ* and *ắ ằ ẳ ẵ* are the vowel mark and its tone. The shared parts with names beginning with `viet.` use `lc` for lowercase, `uc` for capitals and `sc` for small capitals. The grave belongs on the right slope of the circumflex. Use the shallower circumflex only under a tilde. Center the lower end of a tone over the inside of the breve. The dot below has an independent position.

For capital E and the small capital, find the center between the left edge of the stem and the end of the top arm. Allow a little for the serif extending to the left. Check the dot below against the foot independently. Keep the apex on the same axis through *Ê Ế Ề Ể Ễ Ệ*. Apply the same test to *Â* and *Ô* in every case, comparing each family with its own base.

Judge the slant against the top of the bowl in *é ẻ ê*, then compare *kể chuyện*, *tiếng Việt*, *trở về* and *nét vẽ* at reading sizes. Preserve the hint masks of the base glyph. A bottom ghost hint aligns the lower edge of each compound circumflex. Share that alignment across the four tones. Check the vertical stem of the hook in *ẻ* separately from the sides of the bowl. Recheck pair spacing on both sides whenever a mark changes its reach.

## Hints and alignment

The text faces use individual CFF alignment zones, stem widths and masks. The fork of *y* carries the horizontal alignment, allowing the descender to retain its outline at small sizes. For plain and accented letters, check the body of the letter independently of the tone mark.

A hint record counts every move, line and cubic command, excluding the final close. Moving an edge may require a new stem even if that count stays fixed. After changing topology, regenerate the corresponding masks and command count. While drawing, an unhinted record uses empty `h` and `v` arrays and the new `commands` count. Restore the finished hints before distribution.

## Mathematical setting

The full-size text and math alphabets share contours. Optical variants such as `.s` and `.ss` carry additional weight and space. The `ssty` feature selects the smaller designs.

| File | Purpose |
|---|---|
| `constants.json` | Math axis, rule thicknesses, index shifts, style scaling and spacing. |
| `corners.json` | Per-glyph lists of correction heights and kern values at each corner. With no heights, a single value applies at every height. |
| `italic.json` | Italic corrections, including corrections for integral signs. |
| `accents.json` | Top attachment points measured from the glyph origin. Check the head of italic *f* and the hat together. |
| `construction.json` | Horizontal and vertical variants and extensible assemblies. Keep variant advances increasing and preserve connector overlap. |

### Fraktur and narrow indices

Each of the 52 regular Fraktur letters has a separate script and scriptscript drawing. The advances grow by 22 and 42 units relative to the full-size letter. Compare the fine returns of 𝔐, 𝔊 and 𝔭 at actual index size, with particular attention to the white bands in ℑ and 𝔍. Keep the crowns of 𝔦 and 𝔧 alike. The capital letters ℭ, ℌ, ℑ, ℜ and ℨ have Unicode mappings in the Letterlike Symbols block.

Upright sans-serif I, i and l need enough advance at small sizes for the next full-size letter to clear the base. Compare $V_l$ by itself and in $V_l\Gamma$, using a sans-serif lower index in both. Repeat inside a subscript. At larger text sizes LuaLaTeX can select the full-size drawing for a subscript. Its upper-left corner value needs to leave enough room for the following letter. Compare 10, 14.4 and 17.28 points. When editing the smaller italic i and j, keep the stems of their dotless variants identical at the same size.

### Spaces beside letters and scripts

For adjacent letters such as $df_x$, edit the math master’s [spacing.json](IntreccioMath/master/spacing.json). It feeds the GPOS `kern` feature. The `BottomRight` corner of *f* controls the placement of the subscript *x*. Keep that setting independent of the gap between *d* and *f*.

For a script glyph such as `u1D451.s`, keep both `u1D453.s` and `u1D453` in its row. HarfBuzz uses the substituted right glyph in a shaped run. LuaLaTeX can look up the right character by its original code after selecting a script glyph. The two entries cover those paths and only one applies to a given pair. Check $df_x$, $a_{df}$ and $a_{b_{df}}$.

When changing script spacing, set the upper and lower indices alone, together and again in a nested index. Include `\hbar_i^2`, `f_{i_j}^{T^2}`, `\hat{f}_i`, `\symbf{A}^{j}_{i}` and `\sum_{r=0}^{n}a_r`. Check the next full-size letter as well. Both forms of the reduced Planck constant share their base stroke and corner settings with italic *h*.

For italic *f*, measure the head and tail separately. For example, *fg* can close much farther than *gf*. Store the full adjustment in one lookup. Overlapping class and optical adjustments can add in HarfBuzz while LuaLaTeX uses the first value. The original capital classes still handle pairs such as *VA*.

Thirteen Greek capitals in each of the four Latin-derived math alphabets have independent glyph IDs. They reuse the corresponding Latin contours and hint programs. This lets LuaLaTeX find pairs by the Greek character. The opening delimiters use the same principle for the optional `ss04` and `ss05` weights. Their `.altwt` forms share the original outlines, widths and extensible parts. Keeping these three left glyphs separate makes room for the low terminals of the heavier alternates without widening the default setting.

In LuaLaTeX a wide accent on a single letter can share a box with that letter’s scripts. The MATH corner values describe the letter, so they cannot by themselves account for the accent above it. The optional [LuaLaTeX setup](../samples/IntreccioMath-Setup.tex) compares the opposing contour edges in five-unit strips when boxes come close. It adds horizontal clearance to a crowded upper index or to a lower limit beside the loop of a contour integral. Check the examples on page 27. The adjustments are local to LuaLaTeX documents that load this file.

### Operators beside letters

Compare ∏ with H and Π. In text style the uprights of ∏ measure 92 units across the axis. The serifs are 30 units thick. In display style these measurements increase to 108 and 36. The coproduct rotates the product through half a turn. Check the joins below the crossbar and the spaces between the two feet. Compare the upper and lower arms of ∑ with Σ and Z. The lower arm carries more weight than the upper one.

For the ordinary integral, compare the turn at the head with the italic *f*. The middle stroke measures about 71 units horizontally in the smaller size and 95 in the larger. The round-ended second design is selected by `ss07`. Preserve its silhouette when refitting the multiple signs. Keep each copy of the same design on a common contour. Adjust offsets, advances and hints together. The ring over a multi-contour integral has its own proportions.

Measure both the left and right edges of lower indices on decorated integrals. LuaLaTeX takes the italic correction into account for a lower side limit and for stacked limits. A large correction can pull the lower limit under a ring or arrow. A script level can use different optical glyphs at different surrounding text sizes. Check 8, 10, 14 and 18 points. Compare the ordinary single integral, a contour integral, and each circular arrow with both narrow and wide indices. Run `python tests/operators.py .` from the release root.

The ordinary display integral has an advance of 898 and an italic correction of 432. Its drawing moved 40 units to the left, with 44 units removed from the right. The inline values are 626 and 242. For the alternate display contour integral the italic correction is 392. Check `\oint_i\{x\}` and `\varointclockwise_i(x)` before moving these indices farther left. When a lower index stands alone it can also determine where the next symbol begins.

The optional setup fits the outer math list after TeX has positioned the limits. It only considers an automatic 3 mu space of fixed width. It recognizes a centered integral either directly inside the operator box or in a nested horizontal box. It compares opposing contour strips for simple shapes and limits tightening beside complex boxes. Run `python tests/integrands.py .` with both fonts and the setup from the same build. Each test runs the ordinary and alternate forms in turn.

Keep the inline height of the combined sum and integral below the 1,300-unit display threshold. Both vertical variants must be reachable. Test the small lettering of ≝ and ≞ next to `d.ss`, `e.ss`, `f.ss` and `m.ss`. When editing a plus or a minus inside a ring, decide which strokes must join and which require visible white space. In particular, ⊖ and ⊝ have different internal cuts.

## Building the fonts

Follow the [build instructions](../readme.md#build-from-source) from the package root. The [sample sources](../samples/) use the desktop fonts in `build/otf`.
