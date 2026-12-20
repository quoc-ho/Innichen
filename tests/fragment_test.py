"""Compare every expanded master command with its actual OTF or WOFF2 charstring."""
import sys, csv, json
from collections import Counter,defaultdict
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen

root=Path(sys.argv[1])
out=Path(sys.argv[2])
out.mkdir(exist_ok=True,parents=True)
def load(file):
    return json.loads(file.read_text(encoding='utf-8'))
source=root/'src'
shared=load(source/'Shared.json')
pieces=load(source/'Endings.json')
masters=Counter()
uses=Counter()
names=defaultdict(set)
transitions=defaultdict(set)
def scan(paths):
    masters.update(t[1:] for path in paths.values() for t in path.split() if t.startswith('&'))
scan(shared)
def commands(path,dx,dy):
    it=iter(path.split())
    for op in it:
        if op[0]=='&':
            k=op[1:]
            x=dx+int(next(it));y=dy+int(next(it))
            yield 'use',(k,x,y)
            yield from commands(pieces[k],x,y)
        else:
            n={'M':1,'L':1,'C':3,'Z':0}[op]
            yield {'M':'moveTo','L':'lineTo','C':'curveTo','Z':'closePath'}[op],tuple(
                (dx+int(next(it)),dy+int(next(it))) for _ in range(n))
records=[]
for face in ['Regular','Italic','Bold','BoldItalic','Math']:
    ismath=face=='Math'
    folder=source/'IntreccioMath'/'master' if ismath else source/'Intreccio'/'masters'/face
    local=load(folder/('contours.json' if ismath else 'outlines.json'))
    scan(local)
    glyphs=load(folder/'glyphs.json')
    file='IntreccioMath-Regular' if ismath else 'Intreccio-'+face
    for fmt,ext in [('otf','otf')] if ismath else [('otf','otf'),('web','woff2')]:
        font=TTFont(root/'build'/fmt/(file+'.'+ext))
        gs=font.getGlyphSet()
        assert set(gs.keys())==set(glyphs)
        total=count=with_fragments=0
        for name,(width,lsb,parts) in glyphs.items():
            expected=[]
            has=False
            for key,x,y in parts:
                path=local[key]
                if path.startswith('@'):
                    path=shared[path[1:]]
                prev=None
                for op,params in commands(path,x,y):
                    if op=='use':
                        k,u,v=params
                        has=True
                        count+=1
                        if fmt=='otf':
                            uses[k]+=1
                            names[k].add((face,name))
                            if prev:
                                transitions[k].add((prev[0]-u,prev[1]-v))
                        continue
                    expected.append((op,params))
                    if params:
                        prev=params[-1]
            pen=RecordingPen()
            gs[name].draw(pen)
            assert pen.value==expected,(face,name,pen.value[:2],expected[:2])
            assert gs[name].width==width
            total+=len(expected)
            with_fragments+=int(has)
        records.append([file+'.'+ext,len(glyphs),with_fragments,total,count,0])
assert set(uses)==set(masters)==set(pieces)
assert min(masters.values())>=2
with (out/'commands.csv').open('w',newline='')as h:
    w=csv.writer(h)
    w.writerow('file glyphs with_fragments outline_commands fragment_instances differences'.split())
    w.writerows(records)
with (out/'endings.csv').open('w',newline='')as h:
    w=csv.writer(h)
    w.writerow('fragment source_references glyphs instances incoming_points path'.split())
    for k in sorted(uses):
        w.writerow([k,masters[k],len(names[k]),uses[k],len(transitions[k]),pieces[k]])
print(len(masters),'shared parts,',sum(masters.values()),'source references,',sum(uses.values()),'desktop placements')
