from outline_checks import *
from collections import Counter
import os
from functools import lru_cache
import freetype
from concurrent.futures import ProcessPoolExecutor
from shapely import Polygon
@lru_cache(None)
def speed(v):return minimum_speed([(0,0),*v])
def check(f):
 tt=TTFont(f);s=f.stem.split('-')[-1]if 'Math'not in f.stem else 'Math'
 gs=tt.getGlyphSet();root=Path('Intreccio/src');p=root/'IntreccioMath/master'if s=='Math'else root/'Intreccio/masters'/s
 hints=json.loads((p/'hints.json').read_text())
 alln=tt.getGlyphOrder()
 stat=Counter();issues=[];kinks=[];corrections=[];empty=[];rt=[];hintsbad=[]
 hist=[];orient={}
 for i,n in enumerate(alln):
  g=gs[n];bounds=bound(g)
  if bounds is None:empty.append(i);continue
  xmin,ymin,xmax,ymax=bounds
  stat['ink']+=1
  b=tt['hmtx'][n][1]
  if b!=otRound(xmin):corrections.append((n,b,otRound(xmin)))
  h=hints[n];stems=h['h']+h['v']
  if not stems or len(stems)>96:issues.append((n,'stems'))
  def audit(mask):
   for k in ['h','v']:
    a=[(x+(w if w==-21 else 0),x+(w if w>0 or w==-21 else 0)) for j,(x,w) in enumerate(h[k]) if (j+(len(h['h']) if k=='v'else 0)) in mask]
    for (x,y),(u,v) in zip(a,a[1:]):
     if u<y:hintsbad.append((n,k,x,y,u,v))
  if 'masks' in h:
   for ix,kind,mask in h['masks']:
    assert ix<=h['commands'] and all(0<=j<len(stems)for j in mask)
    if kind=='hint':audit(mask)
    stat['masks']+=1
  else:audit(range(len(stems)))
  pen=curves(g);rings=list(contour(pen))
  stat['contours']+=len(rings);stat['stems']+=len(stems)
  pos=[r.exterior.is_ccw for r in rings]
  orient[i]=[sum(pos),len(pos)-sum(pos)]
  if not any(pos):issues.append((n,'winding'))
  for j,r in enumerate(rings):
   if not r.is_valid or r.area<0.1:issues.append((n,'self',j))
   if r.is_valid and not pos[j] and not any(pos[k] and cr.is_valid and cr.contains(r) for k,cr in enumerate(rings)): issues.append((n,'open counter',j))
  for j,r in enumerate(rings):
   for k in range(j):
    if r.is_valid and rings[k].is_valid and r.exterior.intersects(rings[k].exterior):issues.append((n,'crossings',k,j))
  for j,(op,args) in enumerate(pen):
   if op=='moveTo':start=last=complex(*args[0]);segs=[];continue
   if op=='closePath':
    if last!=start:segs.append([last,start])
    for l,seg in enumerate(segs):
     pre=segs[l-1];a=pre[-1]-pre[-2];b=seg[1]-seg[0]
     if not a or not b:issues.append((n,'zero handle'));continue
     if len(seg)==2 and len(pre)==2:continue
     ang=abs(math.degrees(math.atan2((a.conjugate()*b).imag,(a.conjugate()*b).real)))
     stat['joins']+=1
     if ang>179.9:issues.append((n,'reversal'))
     if 4<=ang<34 and min(abs(a),abs(b))>9:
      kinks.append((n,j,l,round(ang,2),int(seg[0].real),int(seg[0].imag),str(len(pre))+str(len(seg)),round(abs(a)),round(abs(b))))
    continue
   if op=='curveTo':
    stat['cubics']+=1
    v=speed(tuple((x-last.real,y-last.imag)for x,y in args))
    if v<1e-5:issues.append((n,'stationary',j))
    hist.append(v)
   segs.append([last]+[complex(*a) for a in args]);last=segs[-1][-1]
  if area(g)<=0:issues.append((n,'area'))
 # Render every inked glyph in native/light/unhinted/auto modes. Large math assemblies use FreeType directly.
 ft=freetype.Face(str(f));bad=[]
 for pp in (8,10,12,14,16,18,24,36,48):
  ft.set_pixel_sizes(0,pp)
  for load in (freetype.FT_LOAD_DEFAULT,freetype.FT_LOAD_TARGET_LIGHT,freetype.FT_LOAD_NO_HINTING,freetype.FT_LOAD_FORCE_AUTOHINT):
   for i in orient:
    ft.load_glyph(i,load|freetype.FT_LOAD_NO_BITMAP|freetype.FT_LOAD_RENDER)
    bm=ft.glyph.bitmap
    if bm.rows*bm.width==0 or not any(bm.buffer):bad.append((alln[i],pp,load))
    stat['rasters']+=1
 base=Path('logs')/s
 with base.with_suffix('.map').open('w')as out:
  for i,(a,b) in orient.items():print(i,a,b,file=out)
 results=dict(stats=stat,issues=issues,bearings=corrections,empty=empty,minspeed=min(hist),kinks=kinks,hintoverlap=hintsbad,raster=bad)
 base.with_suffix('.json').write_text(json.dumps(results))
 print(s,stat,'issues',len(issues),issues[:12],'bearings',len(corrections),corrections[:4],'tangents',len(kinks),'hint collisions',len(hintsbad),hintsbad[:2],'raster errors',len(bad),bad[:2],flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(5)as proc:list(proc.map(check,sorted(Path('Intreccio/build/otf').glob('*.otf'))))
