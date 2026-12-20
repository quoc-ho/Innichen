# Repeating the 1.3.1 checks

The [two-page audit](../Intreccio-Audit.pdf) describes the release. The [result tables](results/) include per-face counts, the script ell samples, font hashes, HarfBuzz attachment totals and the LuaLaTeX spacing test. The packaged checks use only the new release. Existing glyph IDs end at 908, 837, 834 and 831 in Regular, Italic, Bold and Bold Italic respectively.

## Prerequisites

The build and basic verifier use the dependencies in the main requirements file. For the additional checks use a POSIX shell, Python 3.12, a C++17 compiler, pkg-config, the FreeType development package and a LuaLaTeX installation. The release tests used NumPy 2.3.5, Shapely 2.2.0, freetype-py 2.5.1, uharfbuzz 0.57.0, fontTools 4.61.1 and LuaHBTeX 1.18.0. FreeType versions and hinting settings can change bitmap measurements. The release was also tested with OpenType Sanitizer 8.2.1.

Run from the top of the unpacked full release with the build environment active.

~~~sh
python -m pip install numpy shapely freetype-py
python tests/coverage.py
bash tests/run.sh
python tests/math_test.py . --suite ell --jobs 2
cd samples
lualatex -halt-on-error Intreccio-Operators.tex
lualatex -halt-on-error Intreccio-Alphabets.tex
~~~

The shell script creates a separate working directory for each run. It writes raw data and intermediate files there. The standard build never invokes the additional tests. The math spacing test uses the supplied optional setup. The operator and alphabet tests omit it.

## What the tests cover

- **Character coverage.** The coverage script reads the installed Unicode math table. You may pass a path as its first argument. The 0.8r table has 2,448 rows representing 2,437 code points. The four text styles each provide all 1,043 distinct mathematical letters. The versioned list of 1,257 text symbols also covers the class-7 targets found in that table, letterlike symbols, mathematical digits, accents and common signs. The text fonts are intended for text and text-backed math alphabets. Unrelated scripts and arbitrary characters outside the symbol table are outside the scope of this check.
- **TeX.** The alphabet test places the 1,043 characters in ordinary math, roman, italic, bold, bold italic and operator names, each with two nested index levels. Missing characters raise errors. The ell suite uses the positions in LuaLaTeX boxes to measure distances between scaled contours, including accented and nested cases. It tests 10-point formulas with the supplied setup. Its script contains larger optional suites for future development.
- **Spacing.** An in-memory character map lets HarfBuzz select every eligible text glyph, including ligatures and alternates, without running GSUB again. Each pair is isolated with a space and positioned in a left-to-right Latin run with the Vietnamese language tag. The scan excludes glyph zero, blank glyphs, zero advances, the two fraction slashes and four intentional tie accents. Bounding boxes reject distant pairs. Cubics are flattened to a 0.05-unit tolerance for edge distance tests. These checks do not model every possible context, script or feature combination.
- **Positioning.** The mark test compares each encoded base and mark applicable to the two new GPOS subtables with the placement returned by HarfBuzz. A sequence that changes glyphs through normalization or substitution is counted separately. The verifier also checks existing punctuation, mark and math spacing rules, indices, shared drawings, style mappings, Vietnamese accents and selected letterforms.
- **Outlines.** The geometry pass checks bounds, bearings, cubic speed, zero handles and reversals. It samples 96 intervals per cubic for contour crossing, winding and counter tests. Joins with handle lengths above nine units and direction changes from 4 to under 34 degrees are recorded for inspection. They include intentional corners and branch points. This screen cannot determine aesthetic quality by itself.
- **Hints and rendering.** The geometry test checks CFF stems, masks and active hint overlap. It renders every inked glyph at 8, 10, 12, 14, 16, 18, 24, 36 and 48 pixels per em using native, light, unhinted and automatic modes. The extra raster pass covers 35 selected glyphs in each font, 64 quarter-pixel sizes, four horizontal and two vertical positions, and the same four modes. The ell results group samples by the integer part of the requested size. A filled loop means that thresholding at 48 out of 255 lost the enclosed white region. It does not imply a missing glyph.
