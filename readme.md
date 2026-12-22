# Intreccio & Intreccio Math 1.4

[Read the specimen](https://github.com/quoc-ho/Intreccio/releases/latest/download/Intreccio-Specimen.pdf) · [Browse every glyph](https://github.com/quoc-ho/Intreccio/releases/latest/download/Intreccio-Glyphs.pdf) · [Download the fonts](https://github.com/quoc-ho/Intreccio/releases/latest/download/Intreccio-Fonts.zip) · [Edit the masters](src/DESIGN.md) · [Changelog](changelog.md)

Intreccio is a serif typeface for books and scholarly papers. Intreccio Math is its companion OpenType font for equations.

## Features

- Regular, italic, bold and bold italic in OTF and WOFF2
- Latin, Vietnamese and Modern Greek, with small caps and ligatures
- Mathematical alphabets, scalable delimiters and large operators
- [LuaLaTeX setup](samples/IntreccioMath-Setup.tex) and [example paper](samples/Intreccio-Paper.tex) included in the font ZIP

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

## Credits

Quoc Ho based Intreccio on Michael Sharpe’s ETbb and Dmitry Krasny’s ET Bembo for Edward Tufte. The text faces also draw on ETBook, XETBook and Cardo.

Intreccio Math draws on EB Garamond Math, [Garamond-Math](https://ctan.org/pkg/garamond-math) by Yuansheng Zhao and Xiangdong Zeng, Euler and STIX Two Math.

© 2026 Quoc Ho · [SIL Open Font License 1.1 and full credits](OFL.txt)
