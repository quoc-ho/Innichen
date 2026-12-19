# Innichen and Innichen Math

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
- Kept shared outlines consistent between the text and math fonts. Across all five faces, the drawing and accent adjustments affect 396 glyphs, including 162 in Innichen Math.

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
