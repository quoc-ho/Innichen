# Intreccio and Intreccio Math

## 1.5.2 · 24 December 2026

- Matched the straight stems of italic *i*, *l* and *u* at 10° in both weights. Smoothed the turns into the ascenders and the join at the top of *ffl*. Adjusted hinting for dotted and accented forms.
- Made the top of italic *s* slightly narrower and lighter. The upper half now carries about 4% less ink than the lower half. Its lean follows *o* in each weight. Updated *ś ŝ ş š ș*, their mark positions and spacing on both sides of *s*.
- Balanced *il* and *li* in words such as *lilies*. Kept all glyph advances and word spaces unchanged.
- Carried these adjustments into the mathematical italic alphabets and their smaller sizes. Updated accent positions and corner kerning, including the related forms of ℎ and ℏ.
- Added checks for italic stem angles, curve joins and spacing around accented forms of *s*. The test runner now saves measurements and font checksums under `tests/results/`. Git ignores this directory along with `build/` and `proof/`.
- Fixed the README links in the font ZIP to the bundled LuaLaTeX package, example paper and web sample.

## 1.5.1 · 24 December 2026

- Reduced the lean of lowercase *s* in Italic and Bold Italic, including *ś ŝ ş š ș*. The new curves follow the slope of *o* more closely in words such as *music*, *inside* and *almost*.
- Retuned spacing around *s*, including *us*, *si*, *is*, *su*, *ss* and bold italic *os* and *so*. Letter advances and word spaces are unchanged. Updated CFF hints and combining-mark anchors to follow the new contours.
- Matched the mathematical italic and bold italic *s* in text, scripts and nested scripts, including the semibold and extra-bold alternatives. Adjusted mathematical accents and corner kerning.
- Reorganized the specimen into 24 pages with side-by-side comparisons of the family’s distinctive forms.

## 1.5 · 22 December 2026

### LuaLaTeX and mathematical spacing

- Added the `intreccio` package. Use `\usepackage{intreccio}` to load the text and math fonts together, or `\usepackage[manual]{intreccio}` to select the fonts yourself.
- Refined subscript spacing for sloping letters, including `\mathbf{y}_j`, `\mathbb{y}_j` and `v_j`. The package measures the outlines after LuaTeX places the scripts. It uses 70% of the available inward movement, leaving a little more room around the dot of *j*. Already close pairs such as `\mathbf{x}_i` keep their original spacing.
- Checked nested indices, paired scripts and following letters. Added regression tests for 96 placements across six text sizes. To keep the font’s original subscript spacing, define `\def\IntreccioSkipSubscriptSpacing{}` before loading the package.
- The spacing adjustment runs in LuaLaTeX. The font outlines, glyph repertoire, metrics and OpenType layout tables are unchanged from 1.4.

### Documentation and downloads

- Added an eight-page illustrated guide at `doc/intreccio.pdf` in the font ZIP. It covers installation, all eleven math stylistic sets and the package’s spacing adjustments, with side-by-side examples.
- Included the README, `otf/intreccio.sty`, a short mathematics paper in `samples/tex/` and an interactive specimen in `samples/web/`. Both examples use the bundled fonts without installation.

## 1.4 · 21 December 2026

### Text and shared drawings

- Tightened *os* by 10 units per 1,000 in both italics. With kerning enabled, the pair now takes −39 in Italic and −38 in Bold Italic. The adjustment extends to 168 combinations in each weight, with separate values for the horn and slash of *ơ*, *ø* and *ǿ*.
- Adjusted the spacing of related pairs including *bs*, *ps*, *vo* and *wo*. Gave crowded pairs such as *gg* more air. Refined contextual spacing for combining marks. Letter advances and word spaces in the text faces stay the same.
- Smoothed joins, simplified short runs of curves and shared more of the repeated turns, cuts and serifs across the family. Revised CFF hints for selected letters, figures and symbols, including the italic ampersand.

### Mathematics

- Strengthened the finest strokes of regular Fraktur in all five fonts. Added two optical sizes for its 52 letters in Math, with more weight and side space for indices.
- Added smaller designs for upright sans-serif I, i and l and dotless italic i and j. The latter use the strokes of their dotted counterparts. All 114 smaller forms follow the existing glyphs in the math font.
- Adjusted corner kerns for upper and lower indices and pair spacing between alphabets. Narrow subscripts now leave room for a following capital in combinations such as $V_{\mathsf{l}}\Gamma$.
- The optional LuaLaTeX setup now measures the numerator, fraction bar and denominator against an integral and its limits. It can open a tight gap beside the alternate upper hook, even with a wide capital above the bar.
- Added pages 40 and 41 to the specimen, a desktop and web test for italic spacing and optical alternates, and regression examples for indices followed by another letter.

## 1.3.6 · 21 December 2026

### Greek in text and mathematics

- Redrew the serif Greek lowercase, variant letters and distinctive capitals in Regular, Italic, Bold and Bold Italic. The italic follows the 10° slope of the text face. The four styles share their full-size contours with Intreccio Math.
- Retuned the stroke contrast, counters and terminals at both smaller mathematical sizes. Adjusted pair spacing, accent positions, italic corrections and corner kerns. Widened the openings in ϕ, including the heavier alternates.
- Added the twenty precomposed monotonic Greek vowels with tonos or dialytika, two spacing marks and two punctuation mappings to every text style. Gave Ϋ its own Greek base in Math. Existing glyph IDs are preserved.
- Added a Modern Greek specimen on page 39 and a test for text and web shaping, accented vowels and shared math outlines.

## 1.3.5 · 21 December 2026

### Italic text spacing

- Reduced ordinary and nonbreaking spaces from 262 to 222 units in Italic and from 276 to 236 in Bold Italic. The em has 1,000 units.
- Tightened letter pairs according to the space between their outlines. The changes are larger in *re*, *th* and *We* and smaller in *os* and *om*. Extended the adjustments to accented letters, small capitals and ligature boundaries.
- Added contextual kerning for separately attached accents near neighboring letters. All letter advances, outlines and hints are unchanged. Regular, Bold and Intreccio Math retain their previous spacing.
- Updated the desktop and web fonts and added a regression test for italic text in both LuaLaTeX renderers.

## 1.3.4 · 21 December 2026

### Integrals and mathematical spacing

- Rebalanced the sidebearings of 76 integral and sum-integral forms. The ordinary display integral now advances 898 units, down from 982. The inline integral advances 626 units, down from 690. Adjusted 74 italic corrections to place limits and keep narrow indices clear of the following delimiter.
- Added an optional LuaLaTeX adjustment for the space before an integrand. It takes account of the limits and the following term. Explicit spacing remains under the author's control.
- Set the differentials on page 38 and in related examples with `\mkern1.5mu`. The ordinary `\,` still has its usual width.
- Opened close pairs of mathematical letters and digits, including Greek capitals, bold italics and mixed alphabets. Included alternate lookup keys for LuaLaTeX at script sizes. Preserved the drawings, character repertoire and glyph order of all five fonts and the spacing of the four text faces.
- Added `tests/integrands.py` for integral spacing and manual overrides. The fonts-only package includes the optional setup beside the OTFs.

## 1.3.3 · 21 December 2026

### Mathematical operators

- Redrew the stems, bracketed serifs and joins of ∏ and ∐ in two sizes. Revised the diagonal contrast and the two right terminals of ∑. Matched the heights and end cuts of the large set and logical operators in each pair.
- Gave ∫ and its derivatives a firmer stroke through the middle and a rounder return inspired by the italic f. Kept the alternate round terminals available through `ss07`. Rebuilt the combined sum and integral so LuaLaTeX selects its larger drawing in display style.
- Increased the distance between successive signs in ∬, ∭ and ⨌. In the standard design the step changes from 300 to 324 units inline and from 400 to 428 in display. The corresponding alternate steps are 340 and 408 units. The em has 1,000 units.
- Adjusted the OpenType MATH italic corrections of 28 decorated integrals, including alternates. These corrections keep wide lower indices clear of rings, arrows and bars across a range of text and script sizes. The ordinary single integral retains its previous advance and italic correction.
- Adjusted the weight and alignment of arithmetic signs and dots. Closed accidental gaps in circled and boxed crosses, distinguished a detached dash from a joined minus, and opened the space above the tilde in paired relations. Adapted the small mathematical letters from this family for the labels in ≝ and ≞.

### Text, sources and samples

- Updated the shared symbols in the text faces and adjusted 94 text kerning pairs around them. All four text faces retain their previous letterforms and advance widths.
- Kept the glyph order, character coverage and all 8,107 glyph IDs of Intreccio Math. The 12 changes to math advances belong to the two designs and two sizes of double, triple and quadruple integrals.
- Updated the hints, added operator examples on pages 37 and 38 of the specimen and added a LuaLaTeX operator test. The measurement script now rounds fractional glue positions to the nearest scaled point.

## 1.3.2 · 21 December 2026

### The Th ligature

- Redrew the join in all four text styles. The right end of the crossbar rises to the height of the left terminal. A curved bracket underneath carries the stroke into the h.
- Matched the T stem and leading terminal to the standalone capital and reused the native h shoulder and exit in each style. Shortened the facing serifs in Regular and Bold to keep the gap open at text sizes. Revised the CFF hints and masks.
- Kept the advance of Th in all four styles. The left bearing of Italic Th moves from 66 to 64 units to match the standalone T.

### Italic spacing

- Tightened os, om, on, to, op and related pairs around lowercase o in Italic and Bold Italic. In a 1,000-unit em, the new os, om, to and op values are respectively −23, −5, −16 and −5 for Italic and −23, −2, −13 and −6 for Bold Italic.
- Extended the fitting to accented forms and ligatures. Limited the adjustment for ổì and ổĭ to three units and retained the previous oc, ốc, oß and apostrophe settings.
- Kept the upright kerning, all advances, glyph order and character coverage. Intreccio Math retains its drawings, metrics, hints and layout. Updated the version in all nine fonts and refreshed the specimen and glyph index.

## 1.3.1 · 20 December 2026

### Mathematical letters in text

- Added ℓ (U+2113) to Regular, Italic, Bold and Bold Italic. Regular shares the mathematical outline and has nine extra units of advance. The other three cuts adapt its loop, return stroke and spacing to their style.
- Added 4,896 text glyphs across the four styles, including ℓ. Each style covers all 1,043 `\mathalpha` entries in `unicode-math` 0.8r. The additions include Greek alphabet variants, ℏ, ℘, ℵ, ∂, ∇, the Letterlike Symbols block, mathematical alphanumerics, primes and combining signs.
- Preserved the existing text outlines, glyph IDs and advance widths. Added Unicode maps for supplementary characters and updated the web fonts.

### Spacing, curves and hinting

- Fitted ℓ to nearby letters, digits, dashes and punctuation. Opened tight pairs beside overhangs, raised letters and the tail of Q. Expanded the contexts that select short Q with swashes enabled.
- Added 25 combining signs per style with zero advance and mark attachment, including dedicated positions for upper-right accents and the annuity mark. Added CFF hints for the new drawings.
- Shortened the feet of mathematical monospace m while retaining the 544-unit advance. Cleaned up two reversals in the black rook. Corrected one-unit left bearing discrepancies on the left angle bracket and mathematical bold script s. The MATH, GDEF, GSUB and GPOS tables of Intreccio Math are unchanged.
- Added an operator example, a mathematical alphabet test, a new specimen page, a complete glyph index and repeatable release checks. At very small screen sizes the loop of ℓ can close at some pixel alignments.

## 1.3 · 20 December 2026

### Family name

- Renamed the text family to Intreccio and its mathematical companion to Intreccio Math. Updated the desktop and web font names, build sources, examples and specimens.
- Preserved the outlines, hints, metrics, kerning, mark positioning and mathematical layout of version 1.2.

## 1.2 · 20 December 2026

### Terminals and curves

- Softened the upper right points of upright *C* and *G*. Lowered the tips by four and seven units in Regular and by nine units in Bold. Kept the open lower cut of *C* and the bar of *G*.
- Eased the turn into the upper point of *S* in all four styles and refined the lower returns in upright forms. Shared the revised cuts with the corresponding accented letters, small capitals, raised letters and mathematical alphabets.
- Smoothed short reversals in the italic right brace and several bold italic cuts, including the raised opening parenthesis, the horn of *Ư*, and the ends of diagonal strokes. Refined the tips of both forms of Greek zeta and cleaned up joins in six enlarged relation signs.

### Spacing and hinting

- Adjusted 367 text pairs involving raised letters, signs, alternates and other close combinations. Preserved advance widths, mark anchors, vertical metrics and the math layout tables.
- Updated the affected CFF hints and masks. Aligned the tip and shoulder of Regular small-cap *G* together.
- Added checks for terminal angles, tangents and curvature to the source verifier. Removed version numbers from filenames throughout the package.

## 1.1.9 · 19 December 2026

### Vietnamese diacritics

- Shifted the accents of capital and small-cap E toward the center of the upper arm, giving the projecting left serif less weight. Centered the dot below separately against the foot in *Ẹ* and *Ệ*.
- Kept the circumflex on one axis through *Ê Ế Ề Ể Ễ Ệ* and the corresponding A and O families, including lowercase, italics and small capitals. Moved each tone with its circumflex to retain the gap between them.
- Aligned the shared Vietnamese letters in Intreccio Math with Regular. Updated text mark anchors and CFF hint masks for the moved accents. Retuned spacing beside tall letters, punctuation and raised signs.
- Added checks for the apex of each circumflex relative to its base letter. Preserved the component drawings, advance widths, vertical metrics and mathematical layout.

## 1.1.8 · 19 December 2026

### Punctuation spacing

- Tightened both sides of the apostrophe in *o'clock* and *o’clock* across all four text faces. Set separate fits for straight and curved marks, with more room beside ascenders, accents and the overhang of *f*.
- Refined opening and closing quotes, low quotes, guillemets, stops, colons, semicolons and ellipses. Rebalanced dashes, hyphens, slashes and brackets against the shapes of their neighbors.
- Added contextual kerning when two letters reach across punctuation, as in italic *L’A*. Protected the tail of the bold swash *Q* before a straight apostrophe and a dotted Vietnamese capital.
- Smoothed a notch at the upper tip of the bold italic opening parenthesis and aligned its horizontal hint with the closing parenthesis. Preserved all other glyph drawings and hint programs, advance widths, mark anchors and mathematical positioning.

## 1.1.7 · 19 December 2026

### Vietnamese diacritics

- Moved the accents on italic *e* 28 units to the right and those on bold italic *e* 31 units to the right. Adjusted related vowels and the dot below *ỵ* to suit each drawing.
- Fitted the acute, grave and hook to the right of the circumflex in *â*, *ê* and *ô*. Used a shallower circumflex under the tilde and nested the tones over *ă*. Shared the revised shapes across lowercase letters, capitals and small capitals in each size and weight, and synchronized the upright forms in Intreccio Math.
- Rebalanced kerning around the revised marks, including *Tề*, *Vẫ*, *fề* and *ếh*. Added clearance next to symbols, raised figures and fraction forms. Refitted the CFF hints and added checks for Vietnamese composition, mark placement and active hint masks.
- Kept all advance widths, base letter drawings and mathematical layout data unchanged.

## 1.1.6 · 19 December 2026

### Double-struck capital A

- Redrew the inner stroke of the right leg of 𝔸 so it carries the heavier weight from the foot to the apex. Matched the diagonal of double-struck V at text, script and scriptscript sizes.
- Aligned the CFF hints with those of double-struck V. The crossbar now follows the diagonal when the glyph is fitted to the pixel grid. Kept the white channel, advance widths and math positioning unchanged.

## 1.1.5 · 19 December 2026

### Math kerning

- Tightened both sides of italic and bold italic *f* in runs such as *bfghkxyz*. Fitted the head and tail separately in *ff*, *fj*, *gf*, *qf* and before opening delimiters. Kept the established *df* spacing.
- Adjusted the space before italic *j*, *g*, *p* and *J*. Checked neighboring Latin and Greek letters, digits, punctuation, script sizes and alternate weights. Added clearance where returning strokes could touch.
- Gave thirteen Greek capitals in each of four alphabets separate glyph IDs so their kerning works in LuaLaTeX. Three opening delimiters also have alternate IDs for the semibold and extra-bold settings. All 55 reuse existing drawings, widths and hints.
- Kept the text faces, existing glyph advances, math accent positions and script corner values unchanged. Added regression checks for the leading and trailing pairs on specimen page 35.

## 1.1.4 · 19 December 2026

### Curves and stroke weight

- Redrew the lower-right turn of italic *x* in both weights. The diagonal and curve now meet on the same tangent. Balanced the weight through the turn and smoothed the upper stroke. Updated the shared text and math drawings and the four smaller math forms.
- Smoothed the transitions into the diagonals of Greek lambda and chi. Removed small reversals in the branches of bold *k*, the joins of bold *N*, the waist of the italic oldstyle three and related forms.
- Rounded the return of the Regular *f* and long *ſ*. Refined short curves in small capitals, figures and symbols, and eased the tips of the twenty larger pairs of math parentheses into their arcs.

### Spacing and verification

- Adjusted Regular kerning after *f* and long *ſ*, including clearance before standalone accents. Preserved glyph advances, math spacing and script positions.
- Added a build check for the lower turn of italic *x* in both text weights and all six math forms. Rechecked hinting at small sizes and retained the existing CFF hints.

## 1.1.3 · 19 December 2026

### Letterforms

- Gave *l b h d k* the same ascender head within each style and optical size. Matched the head of *b* to the weight of its stem and strengthened the Regular stem to 79 units. Applied the same cuts to related accented and barred letters.
- Redrew the right terminals of *a e c t* with a shared cut. The exit from *a* stays low, while *e* and *c* turn higher to leave the apertures open. Extended the treatment to *æ*, *œ* and the corresponding ligatures.
- Matched the entry strokes and feet of related lowercase letters, the lower-right turns of upright *d* and *u*, the dots of *i* and *j*, and the heads of joined *f* forms. Rebuilt italic *ĳ* from the letters it joins.
- Aligned related serifs in capitals, small capitals, superior letters and the math alphabets. Reused translated pieces from `src/Endings.json` and removed redundant outline points.

### Spacing, hinting and mathematics

- Rebalanced the spacing of adjacent stems and diagonal letters. Revised pairs involving accents, punctuation, figures, raised letters and small capitals. Added contextual spacing for combining marks next to accented letters.
- Updated CFF stem positions, masks and alignment zones. Retained the existing advances, character coverage and glyph order.
- Adjusted selected math corners for superscripts and subscripts, including nested indices on italic *Z*. Kept the differential spacing introduced in 1.1.2.
- Added build checks for shared endings and regenerated the desktop fonts, web fonts, specimen and glyph sheet.

## 1.1.2 · 19 December 2026

- Tightened *d* before mathematical italic *f* in expressions such as $df_x$. The pair follows the spacing of $dt$, with separate values for scripts, nested scripts and alternate weights. The correction applies to italic and upright *d* of the same weight as *f*. It leaves the position of the subscript relative to *f* unchanged.
- Updated both occurrences on page 14 of the specimen and added tests for the differential. The original 1.1.2 download carried the 1.1.1 label.

## 1.1.1 · 19 December 2026

### Letterforms and hinting

- Added a little weight to downstrokes across the four text styles. In Regular, the main stems of *n* and *m* increase from 77 to 79 units on a 1,000-unit em. The stems of *h* increase from 78 to 80.
- Carried the adjustment through related curves, figures, small capitals, accented letters and ligatures. Kept the existing control-point count, curve tangents and vertical coordinates.
- Realigned the vertical CFF hints and stem widths. The horizontal hints and alignment zones are unchanged.

### Spacing and mathematics

- Opened selected pairs by one or two units, including *gg*, *oo* and several combinations beginning with *r*. Individual advance widths are unchanged. A line close to its measure can wrap differently.
- Kept shared text and math drawings in sync and adjusted the corresponding script and nested script forms. The OpenType MATH table is unchanged.

### Release files

- Set all five OTFs and four WOFF2s to version 1.1.1. Updated the masters, build checks, examples, specimen and glyph sheet.

## 1.1 · 19 December 2026

The changes below are relative to the original 1.0 release. If you already use the refined 1.0 build, only the version metadata has changed in the fonts.

### Letterforms and hinting

- Strengthened the rising strokes of *n*, *m* and *h* in all four text styles. Both arches of *m* now carry a more even weight, and the main stems retain their widths.
- Refined thin joins and curves in related letters, accented forms, ligatures such as *Th*, *fh* and *ffh*, and selected figures. Updated CFF hints for the revised shapes at small sizes.
- Kept shared outlines consistent between the text and math fonts. Across all five faces, the drawing and accent adjustments affect 396 glyphs, including 162 in Intreccio Math.

### Kerning and accents

- Rebalanced spacing around lowercase shoulders, capitals, small capitals, ligatures and punctuation. In Bold, *rn*, *rm* and *ri* have more room so their stems remain distinct.
- Added contextual spacing for combining marks near adjacent letters. Refined accent placement on raised letters and spacing around superior and inferior figures, denominators and currency signs.
- Restored the superscript *3* in Italic and the scientific inferior *1* in Italic, Bold and Bold Italic when selected through the OpenType features.

### Mathematics

- Carried the revised letterforms into the full-size, script and nested script designs.
- Adjusted 51 corner kerns across 37 glyphs to improve subscript and superscript placement. The italic *h* and both forms of the reduced Planck constant retain matching corrections.

### Release files

- Set the embedded version to 1.1 in all five OTFs and four WOFF2s. Updated the source masters, build checks, specimens and examples to match.
- Preserved the glyph order, Unicode mappings and individual advance widths. Kerning changes since the original 1.0 release can affect line breaks.
