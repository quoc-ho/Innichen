# Repeating the 1.5.1 checks

The checks use only the current files. For the spacing tests, the original glyph ranges end at 908, 837, 834 and 831 in Regular, Italic, Bold and Bold Italic respectively.

## Prerequisites

The build and basic verifier use the dependencies in the main requirements file. For the additional checks use a POSIX shell, Python 3.12 or later, a C++17 compiler, pkg-config, the FreeType development package and a LuaLaTeX installation. The release tests used Python 3.14, NumPy 2.5.5, Shapely 2.2.0, freetype-py 2.5.1, uharfbuzz 0.57.0, fontTools 4.61.1 and LuaHBTeX 1.24.0. FreeType versions and hinting settings can change bitmap measurements. The release was also tested with OpenType Sanitizer.

Run from the top of the unpacked full release with the build environment active.

~~~sh
python -m pip install numpy shapely freetype-py
python tests/coverage.py
python tests/greek.py .
python tests/optics.py .
python tests/subscripts.py .
python tests/math_test.py . --suite quick --jobs 1
python tests/math_test.py . --suite quick --jobs 1 --points 14.4
python tests/math_test.py . --suite quick --jobs 1 --points 17.28
python tests/italics.py . --tex
bash tests/run.sh
python tests/math_test.py . --suite terminals --jobs 2
python tests/math_test.py . --suite ell --jobs 2
python tests/integrands.py .
python tests/integrands.py . --points 14.4
python tests/integrands.py . --points 20.74 --quick
python tests/operators.py .
python tests/operators.py . --points 8 --all-indices
cd tests
lualatex -halt-on-error math-operators.tex
lualatex -halt-on-error math-alphabets.tex
~~~

The shell script creates a separate working directory for each run. It writes raw data and intermediate files there. The standard build never invokes the additional tests. The math spacing test uses the supplied optional setup. The operator and alphabet tests omit it.

## What the tests cover

- **Italic pairs and optical sizes.** Test 168 forms of *os* and the pairs *us si is so su ss* in each italic weight. Compare NFC and NFD, desktop and web positioning, and the difference between kerning on and off. Shape the 52 regular Fraktur letters, three narrow sans-serif letters and two dotless italic letters in math script at all three sizes. Check that the reduced dotless forms reuse the stems of i and j. The quick LuaLaTeX test also measures narrow subscripts with a full-size letter immediately following. Use the larger point sizes above to exercise full-size glyphs when the math engine selects them for indices.
- **Greek.** Compare desktop and web advances, offsets and glyph IDs in the Greek script. Check the twenty monotonic vowels in NFC and NFD, the Greek upsilon in Ϋ, the ΓΑ adjustment, all four serif alphabets against their math outlines and the presence of smaller math forms. Compare the slope of long stem edges in eleven representative Greek letters at all three math sizes.
- **Character coverage.** The coverage script reads the installed Unicode math table. You may pass a path as its first argument. The 0.8r table has 2,448 rows representing 2,437 code points. The four text styles each provide all 1,043 distinct mathematical letters. The versioned list of 1,257 text symbols also covers the class-7 targets found in that table, letterlike symbols, mathematical digits, accents and common signs. The text fonts are intended for text and text-backed math alphabets. Unrelated scripts and arbitrary characters outside the symbol table are outside the scope of this check.
- **TeX.** The alphabet test places the 1,043 characters in ordinary math, roman, italic, bold, bold italic and operator names, each with two nested index levels. Missing characters raise errors. The ell suite uses the positions in LuaLaTeX boxes to measure distances between scaled contours, including accented and nested cases. It tests 10-point formulas with the supplied setup. Its script contains larger optional suites for future development.
- **Integrands.** The integral test disables the independent subscript fitter so the product control retains the same index placement. It compares default and alternate shapes with and without the setup. It checks the positions of side and stacked limits, the integrand, explicit positive and negative spaces, the differential and two unrelated operators. The alternate setup also checks 48 fractions with wide numerators. Use `--quick` to run the controls and those fractions. The full run includes 15 index settings, 18 terms and four styles. The 14.4-point run also exercises the alternate display integral with a prime below it followed by a fraction.
- **Large operators.** The operator script reads the installed Unicode math table, checks the actual glyph IDs returned by LuaLaTeX and measures outline clearances in four math styles. It exercises side limits, stacked limits, ordinary use and following terms. It repeats the default and alternate sets with and without the optional setup. Use `--points` to change the surrounding text size. The longer `--all-indices` run replaces the ordinary suite with 1,103 explicit letters and digits used as lower integral indices, alone and with nested superscripts, without the setup. A contact, a missing operator or the wrong display selection for the combined sum and integral fails the check.
- **Italic text.** The italic test compares desktop and web glyph IDs, advances and offsets, canonical Unicode spellings, ordinary and nonbreaking spaces, and the unbroken width of the italic paragraph on specimen page 6. The optional `--tex` switch checks 30 words and phrases in two weights with LuaLaTeX’s Node and HarfBuzz renderers. At 10 points the allowed difference from HarfBuzz is a quarter of one design unit per sample.
- **Spacing.** An in-memory character map lets HarfBuzz select every eligible text glyph, including ligatures and alternates, without running GSUB again. Each pair is isolated with a space and positioned in a left-to-right Latin run with the Vietnamese language tag. The scan excludes glyph zero, blank glyphs, zero advances, the two fraction slashes and four intentional tie accents. Bounding boxes reject distant pairs. Cubics are flattened to a 0.05-unit tolerance for edge distance tests. These checks do not model every possible context, script or feature combination.
- **Positioning.** The mark test compares each encoded base and mark applicable to the two additional GPOS subtables with the placement returned by HarfBuzz. A sequence that changes glyphs through normalization or substitution is counted separately. The verifier also checks existing punctuation, mark and math spacing rules, indices, shared drawings, style mappings, Vietnamese accents and selected letterforms.
- **Proportions.** The coherence check compares the [bowl angles](../src/DESIGN.md#the-italic-s) of *s* and its accented forms with *o* in both italics. It measures stem widths and angles on horizontal sections above the h shoulder. It compares the terminal heights with T and matches the arch against h after translation. It also measures the filled area of 52 Latin and 48 Greek letters in each cut.
- **Outlines.** The geometry pass checks bounds, bearings, cubic speed, zero handles and reversals. It samples 96 intervals per cubic for contour crossing, winding and counter tests. Joins with handle lengths above nine units and direction changes from 4 to under 34 degrees are recorded for inspection. They include intentional corners and branch points. This screen cannot determine aesthetic quality by itself.
- **Hints and rendering.** The geometry test checks CFF stems, masks and active hint overlap. It renders every inked glyph at 8, 10, 12, 14, 16, 18, 24, 36 and 48 pixels per em using native, light, unhinted and automatic modes. The extra raster pass covers the original 35 glyphs plus 𝑠 and 𝒔 in every font, both script levels in Math, Th in the four text faces and *sśŝşšșui* in the italics, 64 quarter-pixel sizes, four horizontal and two vertical positions, and the same four modes. The ell results group samples by the integer part of the requested size. A filled loop means that thresholding at 48 out of 255 lost the enclosed white region. It does not imply a missing glyph.

## Release packaging

Check the release ZIP from the repository root. The guide belongs at `doc/intreccio.pdf` inside the ZIP. Publish the specimen and glyph sheet separately. Keep test results and temporary files outside the ZIP.

~~~sh
python tests/check_release.py dist/Intreccio-Fonts.zip
~~~

The [font checksums](SHA256SUMS.txt) use paths relative to the package root.
