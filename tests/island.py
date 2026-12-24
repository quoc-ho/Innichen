from pathlib import Path
import json,sys,csv,subprocess,io
from fontTools.ttLib import TTFont
from concurrent.futures import ThreadPoolExecutor
def work(f):
 s=f.stem.split('-')[-1]if 'Math'not in f.stem else 'Math'
 tt=TTFont(f);cm=tt.getBestCmap()
 selected={tt.getGlyphID(cm[ord(c)])for c in 'ℓ℘ℏ∂∇𝓁𝚖𝚊εφθξομγΓΔΩℂℕℤAOCGSglfaoếễỹợ' if ord(c) in cm}
 math_italics = ('u1D456', 'u1D459', 'u1D460', 'u1D48A', 'u1D48D', 'u1D494')
 selected.update(tt.getGlyphID(n) for n in math_italics)
 if s == 'Math':
  selected.update(tt.getGlyphID(n+suffix) for n in math_italics for suffix in ('.s', '.ss'))
 elif 'Italic' in s:
  selected.update(tt.getGlyphID(cm[ord(c)]) for c in 'sśŝşšșuiıíìîïĩīĭįlĺļľł')
  selected.update(tt.getGlyphID(n) for n in ('fi', 'fl', 'ffi', 'ffl'))
 if s != 'Math':selected.add(tt.getGlyphID("T_h"))
 lines=Path('logs/'+s+'.map').read_text().splitlines()
 p=Path('logs/'+s+'.ref');p.write_text('\n'.join(l for l in lines if int(l.split()[0]) in selected)+'\n')
 data=subprocess.check_output(['tools/islands',f,p,'4','2','16','512','1535','0123'],text=True,stderr=subprocess.DEVNULL)
 Path('logs/'+s+'-raster.csv').write_text(data)
 rows=list(csv.DictReader(io.StringIO(data)))
 stats={}
 for name in ['n','blank','lost48','lost80']:stats[name]=sum(int(r[name])for r in rows)
 ell=[r for r in rows if int(r['gid'])==tt.getGlyphID('uni2113')]
 stats['ell']={k:sum(int(r[k])for r in ell)for k in ['n','blank','lost48','lost80','split48','fill48','fill80']}
 stats['ell']['fill48_min12']=sum(int(r['fill48'])for r in ell if int(r['band'])>=12)
 if s != 'Math':
  th=[r for r in rows if int(r['gid'])==tt.getGlyphID('T_h')]
  stats['Th']={k:sum(int(r[k])for r in th)for k in ['n','blank','lost48','split48','seal112']}
  stats['Th']['split48_min10']=sum(int(r['split48'])for r in th if int(r['band'])>=10)
 print(s,len(selected),stats,flush=True)
 return (s,stats)
with ThreadPoolExecutor(5)as e:Path('logs/islandstats.json').write_text(json.dumps(dict(e.map(work,Path('Intreccio/build/otf').glob('*.otf')))))
