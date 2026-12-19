# Editing Innichen and Innichen Math 1.1.1

Copyright © 2026 Quoc Ho.

All five faces use 1,000 units per em. The italic text faces have a 10° inclination. The full-size Latin and Greek alphabets share drawings across text and mathematics. Their bearings and accent positions can differ.

## Files and coordinates

The four independent text masters are in [Innichen/masters](Innichen/masters/). The math master is in [InnichenMath/master](InnichenMath/master/). The compiler builds OpenType CFF fonts directly from these sources.

| File | Editing convention |
|---|---|
| `glyphs.json` | Order is glyph ID order. Each record holds advance, left bearing and a list of `[part, dx, dy]` placements. |
| `outlines.json` or `contours.json` | Each part is a closed path in local absolute coordinates. Use `M x y`, `L x y`, `C x1 y1 x2 y2 x y` and `Z`. The second filename belongs to Math. |
| [Shared.json](Shared.json) | An entry beginning with `@` in a master refers to a path here. Each key is a stable identifier. |
| `cmap.json` or `unicode.json` | Hexadecimal Unicode value to glyph name. Math also has `variation_sequences.json`. |
| `settings.json` | Naming, metrics, CFF private values, vertical alignment zones and embedding permissions. |
| `hints.json` | Horizontal and vertical CFF stems, optional masks and a command count. Mask indexes refer to the horizontal stems first. |
| `layout.ttx` | Script, language, feature, lookup and mark attachment structure. |
| `classes.json`, `exceptions.json` | Class and individual positioning data for the lookups in the layout file. |
| `spacing.json` | Final text pair adjustments in design units. The compiler groups identical rows and columns into kerning classes. |
| `mark-kerning.json` | Each starting glyph maps to rows of `[second, third, extra advance]`. These rules keep a separately attached mark clear of the neighboring letter. |
| `swash.json` | Following glyphs that select the short form of Q when the optional swash would interfere. |

When editing the text spacing, check the words *minimum*, *morning*, *honneur*, *những*, *hôm* and *thường*. Check the two arches of *m* at small sizes. Test both the bare *h* and the exits of *Th*, *fh* and *ffh*. Compare precomposed and decomposed accents with common ligatures enabled.

The short and long versions of *Q* share the same incoming kerning. Keep both glyphs in the same right-hand classes when editing the pair tables. Their tails have different reach, so their outgoing kerning can differ. Test a preceding small capital with both the swash and small capitals enabled.

The 672 shared paths cover 1,345 master references. A path may also serve many glyphs within a face. Before changing it, check every placement. For a local variant, replace the reference with a private path string or point just that glyph at a new part. After any edit, check the left bearing and the positions of accents, ligatures and small capitals.

Exterior contours run counterclockwise and counters run clockwise. Check joins at large size, then reduce the sample. A tangent aligned on the drawing board can still give a dark spot at 12 pixels. Check the derivative direction and the neighboring stroke widths before adding a new point.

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

When changing script spacing, set the upper and lower indices alone, together and again in a nested index. Include `\hbar_i^2`, `f_{i_j}^{T^2}`, `\hat{f}_i`, `\symbf{A}^{j}_{i}` and `\sum_{r=0}^{n}a_r`. Check the next full-size letter as well. Both forms of the reduced Planck constant share their base stroke and corner settings with italic *h*.

In LuaLaTeX a wide accent on a single letter can share a box with that letter’s scripts. The MATH corner values describe the letter, so they cannot by themselves account for the accent above it. The optional [LuaLaTeX setup](../samples/InnichenMath-Setup.tex) compares the opposing contour edges in five-unit strips when boxes come close. It adds horizontal clearance to a crowded upper index or to a lower limit beside the loop of a contour integral. Check the examples on page 27. The adjustments are local to LuaLaTeX documents that load this file.

## Building the fonts

Follow the [build instructions](../readme.md#build-from-source) from the package root. The [sample sources](../samples/) use the desktop fonts in `build/otf`.
