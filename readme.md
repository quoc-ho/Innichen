# Intreccio & Intreccio Math 1.3.1

Copyright © 2026 Quoc Ho.

Intreccio is a serif family based on ETbb and ET Bembo. It includes four text styles and a companion OpenType math font.

[Release audit](Intreccio-Audit.pdf) · [Read the specimen](Intreccio-Specimen.pdf) · [Browse every glyph](Intreccio-Glyphs.pdf) · [Open the fonts](build/otf/) · [Edit the masters](src/DESIGN.md) · [Changelog](changelog.md)

Open the [interactive specimen](samples/Intreccio.html) in a browser after unpacking the full package. Edit the text, change its size and switch OpenType features on and off using the bundled web fonts.

## Script ell in version 1.3.1

All four styles now include ℓ (U+2113). With the new OTFs in place, keep `\DeclareMathOperator{\len}{\ell}` and use `$\len(w)$` as usual. Plain `$\ell$` uses Intreccio Math by default. An operator or `\mathrm` can ask the text face for the same character. If you load local files through `Path=`, replace the copies in that directory. Installing the family elsewhere leaves those copies unchanged.

[Page 36 of the specimen](Intreccio-Specimen.pdf#page=36) shows the four cuts. All four cover the 1,043 mathematical letters in the `unicode-math` 0.8r symbol table. Greek letters follow the selected weight and slant. Explicitly styled Unicode letters retain their specified design. For fully typeset equations use Intreccio Math, which includes the OpenType MATH table.

## Installation

Replace earlier copies of Intreccio before installing these files. Restart applications that cached a previous copy. For a website, update the font URLs or refresh the web cache.

Install the five OTF files in [build/otf](build/otf/). Select **Intreccio** for text and **Intreccio Math** for equations. All five files allow installable embedding (`fsType = 0`).

| Face | File | Glyphs |
|---|---|---:|
| Regular | [Intreccio-Regular.otf](build/otf/Intreccio-Regular.otf) | 2,113 |
| Italic | [Intreccio-Italic.otf](build/otf/Intreccio-Italic.otf) | 2,071 |
| Bold | [Intreccio-Bold.otf](build/otf/Intreccio-Bold.otf) | 2,068 |
| Bold Italic | [Intreccio-BoldItalic.otf](build/otf/Intreccio-BoldItalic.otf) | 2,058 |
| Math | [IntreccioMath-Regular.otf](build/otf/IntreccioMath-Regular.otf) | 8,107 |

For a website, keep [Intreccio.css](build/web/Intreccio.css) beside the four text WOFF2 files. Load the stylesheet and set `font-family: Intreccio, serif`. Use the supplied 400 and 700 weights with normal or italic style.

## Setting text

Start with kerning and common ligatures enabled. For Vietnamese paragraphs with stacked accents, try a line height of 1.4 em (10-point type on 14-point lines). Give particular attention to uppercase lines with **Ẳ**, **Ễ** and **Ở** under descenders. Pages 3–12 of the specimen show the four faces at reading sizes, Latin accents, Vietnamese and Greek mathematical letters.

| Feature | Use |
|---|---|
| `liga` | Includes *Th*, *ff*, *fi*, *fl*, *ffi*, *ffl* and the *ft*, *fk*, *fb*, *fh* and *fj* families. |
| `smcp`, `c2sc` | Select small capitals from lowercase or uppercase. |
| `onum`, `lnum` | Select old-style or lining figures. |
| `pnum`, `tnum` | Select proportional or tabular spacing. |
| `sups`, `sinf`, `dnom` | Select superior, scientific inferior or denominator forms. All three features cover the ten digits. |
| `swsh` | Select a long-tailed Q. In shaping engines that process contextual substitutions, a shorter Q appears where a descender or low accent needs the space. |

## LuaLaTeX

For a quick test without installing the fonts, open [the Hecke algebra example](samples/Intreccio-Hecke.tex). The following preamble works from the `samples` directory.

```tex
\documentclass[11pt]{article}
\usepackage{amsmath,unicode-math}
\setmainfont{Intreccio}[
  Path=../build/otf/, Extension=.otf, UprightFont=*-Regular,
  ItalicFont=*-Italic, BoldFont=*-Bold, BoldItalicFont=*-BoldItalic,
  Renderer=HarfBuzz]
\input{IntreccioMath-Setup.tex}
\setmathfont[Path=../build/otf/]{IntreccioMath-Regular.otf}
\begin{document}
\textit{Quốc ngữ} \quad $\hbar_i^2,\; \hat f,\; H^{p,q}(X,\mathcal F)$
\end{document}
```

The optional [setup file](samples/IntreccioMath-Setup.tex) selects mathematical bold for `\mathbf`, preserves the requested bold sans Greek symbols and provides an annuity mark. It also checks horizontal clearance beside accents and contour integrals in LuaLaTeX. Use it for expressions such as $\widehat{f}_k^W$ and $\oint\nolimits_{V}^{i_j}$. It assumes Intreccio Math is family 0. To disable the extra clearance checks, put `\def\IntreccioSkipAccentSpacing{}` before the input line. The font itself contains the script sizes, corner kerns, accent coordinates, variants and assemblies.

Some PDF viewers clip individual glyphs many times taller than the em. The setup file draws radicals and bars at least six em tall as vector paths from the same font when writing a PDF. TeX keeps the original measurements and places the index as usual. To keep those signs as font glyphs instead, put `\def\IntreccioSkipTallSigns{}` before the input line.

Use a LuaLaTeX installation with `fontspec`, `unicode-math`, `amsmath`, `luacode`, `geometry`, `xcolor`, `graphicx`, `hyperref` and `bookmark`. Run these commands from the root of the unzipped package. A second pass refreshes the PDF destinations after changes.

```sh
cd samples
lualatex -halt-on-error Intreccio-Hecke.tex
lualatex -halt-on-error Intreccio-Operators.tex
lualatex -halt-on-error Intreccio-Alphabets.tex
lualatex -halt-on-error Intreccio-Specimen.tex
lualatex -halt-on-error Intreccio-Specimen.tex
lualatex -halt-on-error Intreccio-Glyphs.tex
lualatex -halt-on-error Intreccio-Glyphs.tex
```

The [glyph sheet source](samples/Intreccio-Glyphs.tex) uses all 16,417 glyph IDs, including alternates and unencoded mathematical parts. The other [samples](samples/) cover text, mathematical alphabets, symbols, scripts, indexed radicals and large delimiters.

The [operator example](samples/Intreccio-Operators.tex) uses `amsart` and `math-style=TeX` without the optional setup. The [alphabet test](samples/Intreccio-Alphabets.tex) checks every mathematical letter in six contexts with missing characters treated as errors. Additional [release checks](tests/readme.md) cover mark attachment, outlines, spacing and hinting.

## Build from source

The package contains every outline, hint record, metric and layout table needed to build the fonts offline once the Python dependencies are installed. The build works with an empty `build/` directory. No installed typefaces or font editor are required.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python build.py --web
python src/verify.py
```

Use `python build.py` for the desktop fonts alone. To write both formats to a different directory, run `python build.py --web --out dist --jobs 4`. This compiles the four text faces in parallel. See the [editing guide](src/DESIGN.md) for the master formats.

## Origins and license

Intreccio and Intreccio Math trace their text designs to Michael Sharpe’s ETbb and to ET Bembo, designed by Dmitry Krasny for Edward Tufte. The family also draws on Daniel Benjamin Miller’s XETBook and on ETBook by Dmitry Krasny, Bonnie Scranton and Edward Tufte. The italics incorporate forms from David J. Perry’s Cardo.

EB Garamond Math inspired many mathematical forms. The [Garamond-Math project](https://ctan.org/pkg/garamond-math) by Yuansheng Zhao and Xiangdong Zeng supplied drawings and layout data for Intreccio Math. The script alphabet draws on Euler. STIX Two Math contributed symbols, variants and the double-struck forms.

The families are distributed under the SIL Open Font License 1.1. Retain the [license, copyright notices and ETbb permission notice](OFL.txt) with redistributed copies.
