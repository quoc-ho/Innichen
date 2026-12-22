#!/usr/bin/env bash
# Run in a fresh directory so repeated measurements never overwrite a release.
set -euo pipefail
tests=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d "$PWD/intreccio-measurements.XXXXXXXX")
echo "Results in $work/logs"
cd "$work"
mkdir logs tools
ln -s "$(dirname "$tests")" Intreccio
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python3 Intreccio/src/verify.py >logs/verify
python3 "$tests/greek.py" Intreccio | tee logs/greek
python3 "$tests/optics.py" Intreccio | tee logs/optics
python3 "$tests/coherence.py" | tee logs/coherence
python3 "$tests/fragment_test.py" Intreccio logs/components
python3 "$tests/attach.py" Intreccio | tee logs/attachment
c++ -std=c++17 -O3 -DINTRECCIO_EM_SP=1000 "$tests/clearance.cpp" -o tools/distance
c++ -std=c++17 -O3 $(pkg-config --cflags freetype2) "$tests/islands.cpp" $(pkg-config --libs freetype2) -o tools/islands
python3 "$tests/geometry.py" | tee logs/geometry
python3 "$tests/island.py" | tee logs/raster
python3 "$tests/pairs.py" final | tee logs/pairs
python3 - <<'PY'
import json
from pathlib import Path
for style in ['Regular','Italic','Bold','BoldItalic','Math']:
    data = json.loads(Path('logs',style+'.json').read_text())
    assert not any(data[k] for k in ('issues','bearings','hintoverlap','raster')), style
    assert not any(k[0] == 'uni2113' for k in data['kinks']), style
    sample = json.loads(Path('logs/islandstats.json').read_text())[style]
    assert not sample['blank'] and not sample['ell']['split48'] and not sample['ell']['lost48'], style
print('Verification complete.')
PY
