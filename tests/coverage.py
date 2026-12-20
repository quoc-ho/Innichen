"""Check the local unicode-math table against the four text fonts and Math."""
import re
import subprocess
import sys
from pathlib import Path
from fontTools.ttLib import TTFont

root = Path(__file__).resolve().parents[1]
table = Path(sys.argv[1] if len(sys.argv) > 1 else subprocess.check_output(
    ["kpsewhich", "unicode-math-table.tex"], text=True).strip())
rows = re.findall(r'\\UnicodeMathSymbol\{"([a-fA-F0-9]+)\}\{\\([^}]+)\}\{\\([^}]+)\}',
                  table.read_text(encoding="utf-8"))
all_codes = {int(hexcode, 16) for hexcode, _, _ in rows}
letters = {int(hexcode, 16) for hexcode, _, kind in rows if kind == "mathalpha"}
assert rows and letters
print(len(rows), "rows,", len(all_codes), "code points,", len(letters), "math alphabet entries")
failed = False
for path in sorted((root / "build").glob("*/*")):
    if path.suffix not in (".otf", ".woff2"):
        continue
    required = all_codes if path.name.startswith("IntreccioMath-") else letters
    with TTFont(path) as tt:
        cmap = tt.getBestCmap()
        missing = sorted(n for n in required if n not in cmap or not tt.getGlyphID(cmap[n]))
    print(path.name, len(required) - len(missing), "/", len(required), "covered")
    if missing:
        failed = True
        print("Missing", " ".join(f"U+{n:04X}" for n in missing))
sys.exit(int(failed))
