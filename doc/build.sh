#!/bin/sh
# Run after python build.py. Keep comparison PDFs and TeX logs out of the ZIP.
set -eu
cd "$(dirname "$0")/.."
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cp build/otf/*.otf build/otf/intreccio.sty doc/intreccio.tex "$work/"
(
    cd "$work"
    for mode in plain nofit nosub default; do
        lualatex -interaction=nonstopmode -halt-on-error -file-line-error \
            -jobname="$mode" "\\def\\panels{}\\def\\mode$mode{}\\input{intreccio.tex}"
    done
    lualatex -interaction=nonstopmode -halt-on-error -file-line-error intreccio.tex
)
mkdir -p build/doc
cp "$work/intreccio.pdf" build/doc/
