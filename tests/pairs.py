"""Measure post-substitution pair clearance in the four text faces."""
import json,sys,subprocess,collections,math,os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from io import BytesIO
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools.pens.recordingPen import RecordingPen
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from itertools import product


def mapped(t):
    del t["GSUB"]
    sub=CmapSubtable.newSubtable(4)
    sub.platformID,sub.platEncID,sub.language=3,1,0
    sub.cmap={0xe000+i:name for i,name in enumerate(t.getGlyphOrder())}
    t["cmap"].tables=[sub]
    data=BytesIO()
    t.save(data)
    return hb.Font(hb.Face(data.getvalue()))

def paths(font, filename):
    gs = font.getGlyphSet()
    with filename.open("w") as out:
        for i, name in enumerate(font.getGlyphOrder()):
            pen = RecordingPen()
            gs[name].draw(pen)
            row = [str(i)]
            for op, pts in pen.value:
                row.append(
                    {
                        "moveTo": "M",
                        "lineTo": "L",
                        "curveTo": "C",
                        "closePath": "Z",
                        "endPath": "Z",
                    }[op]
                )
                row.extend(str(x) for pt in pts for x in pt)
            print(" ".join(row), file=out)

def positioned(font, text, features):
    b=hb.Buffer()
    b.add_str(text)
    b.direction='ltr'
    b.script='Latn'
    b.language='vi'
    hb.shape(font,b,features)
    return tuple((i.codepoint,p.x_advance,p.y_advance,p.x_offset,p.y_offset)
                 for i,p in zip(b.glyph_infos,b.glyph_positions))

def check(st):
 p=Path('Intreccio/build/otf/Intreccio-'+st+'.otf')
 t=TTFont(p);m=Path('Intreccio/src/Intreccio/masters')/st
 names=t.getGlyphOrder(); cm=t.getBestCmap();rev={v:chr(k)for k,v in cm.items()}
 root=Path('logs')/(sys.argv[1]+st)
 paths(t,root.with_suffix('.draw'))
 gs=t.getGlyphSet()
 box={};width={};use=[];orig=dict(Regular=909,Italic=838,Bold=835,BoldItalic=832)[st]
 special={'fraction','fraction.alt','tieaccentlowercase','tieaccentcapital','newtieaccentlowercase','newtieaccentcapital'}
 # Full glyph ID space after substitutions, including raised letters and ligatures.
 for i,n in enumerate(names):
  w=t['hmtx'][n][0]
  if i==0 or not w or n in special:continue
  b=BoundsPen(None);gs[n].draw(b)
  if b.bounds:use.append(i);box[i]=b.bounds;width[i]=w
 alpha=set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,:;?!-–—'’‘“”‚„«»‹›/()[]{}\\•…&¡¿ℓℏ∂℘∇ℂℍℕℙℚℝℤαβγδεζηθικλμνξοπρςστυφχψωΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ")
 inalpha={cm[ord(c)]for c in alpha if ord(c)in cm}
 ell=names.index(cm[0x2113]);key=set(i for i in use if names[i] in inalpha)
 # Include all nonzero pair adjustments even when the default boxes do not approach.
 font=mapped(t)
 count=candidates=0
 # Shape thousands of independent pairs in batches, separated by a space gid.
 def batch(q,out):
  nonlocal count,candidates
  if not q:return
  r=positioned(font,''.join(chr(i+0xe000)+chr(j+0xe000)+'\ue001' for i,j in q),{})
  assert len(r)==3*len(q)
  for k,(i,j) in enumerate(q):
   a,b=r[3*k:3*k+2];assert a[0]==i and b[0]==j
   x=a[1]+b[3]-a[3]
   near=26
   if (i==ell and j in key) or (i in key and j==ell):near=500
   elif i in key and j in key and max(i,j)>=orig:near=190
   count+=1
   if x+box[j][0]-box[i][2]<=near+.1:
    print(i,j,x,near,file=out);candidates+=1
 with root.with_suffix('.in').open('w')as out:
  q=[]
  for i in use:
   for j in use:
    q.append((i,j))
    if len(q)==2048:batch(q,out);q=[]
  batch(q,out)
 with root.with_suffix('.in').open()as inp,root.with_suffix('.dat').open('w')as out:
  subprocess.run(['tools/distance',root.with_suffix('.draw')],stdin=inp,stdout=out,check=True)
 dat=[];keys=[];specials=[]
 for line in root.with_suffix('.dat').read_text().splitlines():
  i,j,x,g,d=line.split();i=int(i);j=int(j);x=int(x);g=float(g);d=int(d)
  a=names[i];b=names[j];record=[a,b,rev.get(a,a),rev.get(b,b),x-width[i],g,d]
  if max(i,j)>=orig:
   if g<25:dat.append(record)
   if i in key and j in key:keys.append(record)
  elif g<20:specials.append(record)
 obj={'total':count,'old':sum(1 for i in use if i<orig)**2,'box':candidates,'narrow':dat,'keys':keys,'prior':specials}
 root.with_suffix('.json').write_text(json.dumps(obj,ensure_ascii=False))
 assert not dat and not specials, (st,dat[:2],specials[:2])
 print(st,count,candidates,'tight',len(dat),'touches',sum(r[-2]==0 for r in dat),'old tight',len(specials),'old touches',sum(r[-2]==0 for r in specials),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(4)as p:list(p.map(check,['Regular','Italic','Bold','BoldItalic']))
