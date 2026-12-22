# Intreccio & Intreccio Math 1.4

[Read the specimen](https://github.com/quoc-ho/Intreccio/releases/latest/download/Intreccio-Specimen.pdf) · [Browse every glyph](https://github.com/quoc-ho/Intreccio/releases/latest/download/Intreccio-Glyphs.pdf) · [Download the fonts](https://github.com/quoc-ho/Intreccio/releases/latest/download/Intreccio-Fonts.zip) · [Edit the masters](src/DESIGN.md) · [Changelog](changelog.md)

Intreccio is a serif typeface for books and scholarly papers. Intreccio Math is its companion OpenType font for equations.

## Features

- Regular, italic, bold and bold italic in OTF and WOFF2
- Latin, Vietnamese and Modern Greek, with small caps and ligatures
- Mathematical alphabets, scalable delimiters and large operators
- [LuaLaTeX package](samples/intreccio.sty), [example paper](samples/Intreccio-Paper.tex) and [web sample](samples/Intreccio.html) included in the font ZIP

## OpenType features

| Text feature | Effect |
|---|---|
| `liga` | Standard ligatures, including *Th*, *fi*, *ffi* and *ffl* |
| `smcp`, `c2sc` | Small caps from lowercase or uppercase letters |
| `onum`, `lnum` | Old-style or lining figures |
| `pnum`, `tnum` | Proportional or tabular figures |
| `sups`, `sinf`, `dnom` | Superscript, scientific subscript or denominator digits |
| `swsh` | Long-tailed *Q* with a shorter variant for tight spacing |

## Glyph counts

| Face | File | Glyphs |
|---|---|---:|
| Regular | `Intreccio-Regular.otf` | 2,135 |
| Italic | `Intreccio-Italic.otf` | 2,093 |
| Bold | `Intreccio-Bold.otf` | 2,090 |
| Bold Italic | `Intreccio-BoldItalic.otf` | 2,080 |
| Math | `IntreccioMath-Regular.otf` | 8,222 |
| **Total** | | **16,620** |

## LuaLaTeX with TeX Live

After extracting the font ZIP, run `lualatex Intreccio-Paper.tex` in `samples/tex/` or open `samples/web/Intreccio.html` in a browser. Neither example requires installation.

To use Intreccio in any document, install the package and fonts in your personal TeX tree. Run these commands from the extracted `otf/` folder.

```sh
tree="$(kpsewhich -var-value=TEXMFHOME)"
mkdir -p "$tree/tex/latex/intreccio" "$tree/fonts/opentype/intreccio"
cp intreccio.sty "$tree/tex/latex/intreccio/"
cp Intreccio*.otf "$tree/fonts/opentype/intreccio/"
luaotfload-tool --update
```

Add this line to your preamble and compile with LuaLaTeX.

```tex
\usepackage{intreccio}
```

### Package options

By default, `intreccio` selects both text and math fonts. Use `\usepackage[manual]{intreccio}` to select them yourself with `\setmainfont` and `\setmathfont` while keeping the math adjustments.

For finer control, place any of these definitions **before** `\usepackage{intreccio}`.

| Definition | Effect |
|---|---|
| `\def\IntreccioFontPath{./fonts/}` | Load the OTF files from this folder in automatic mode. Keep the trailing slash. |
| `\def\IntreccioSkipIntegralSpacing{}` | Keep TeX’s default spacing between integrals and integrands. |
| `\def\IntreccioSkipAccentSpacing{}` | Disable the extra clearance checks for accents and scripts, including the integral spacing adjustment. |
| `\def\IntreccioSkipTallSigns{}` | Keep very tall radicals and bars as font glyphs instead of drawing them as PDF paths. |

## Credits

Quoc Ho based Intreccio on Michael Sharpe’s ETbb and Dmitry Krasny’s ET Bembo for Edward Tufte. The text faces also draw on ETBook, XETBook and Cardo.

Intreccio Math draws on EB Garamond Math, [Garamond-Math](https://ctan.org/pkg/garamond-math) by Yuansheng Zhao and Xiangdong Zeng, Euler and STIX Two Math.

© 2026 Quoc Ho · [SIL Open Font License 1.1 and full credits](OFL.txt)
