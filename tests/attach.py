"""Shape the encoded mark/base matrix. Compare actual attachment with GPOS data."""
import json, collections,sys,io
from pathlib import Path
from fontTools.ttLib import TTFont
import uharfbuzz as hb
root=Path(sys.argv[1] if len(sys.argv)>1 else 'Intreccio')
for f in sorted((root/'build/otf').glob('Intreccio-*.otf')):
    style=f.stem.split('-')[1]
    t=TTFont(f)
    order=t.getGlyphOrder()
    names={n:chr(k) for k,n in t.getBestCmap().items()}
    data=t['GPOS'].table.LookupList.Lookup
    lookups=[getattr(s,'ExtSubTable',s) for lookup in data for s in lookup.SubTable]
    textmarks=[s for s in lookups if type(s).__name__=='MarkBasePos'][-2:]
    for p in (f,root/'build/web'/(f.stem+'.woff2')):
        v=TTFont(p)
        v.flavor=None
        b=io.BytesIO()
        v.save(b)
        font=hb.Font(hb.Face(b.getvalue()))
        count=collections.Counter()
        bad=[]
        for sub in textmarks:
            for base,rec in zip(sub.BaseCoverage.glyphs,sub.BaseArray.BaseRecord):
                if base not in names:continue
                for n,m in zip(sub.MarkCoverage.glyphs,sub.MarkArray.MarkRecord):
                    if n not in names:continue
                    anchor=rec.BaseAnchor[m.Class]
                    if anchor is None:continue
                    buf=hb.Buffer()
                    buf.add_str(names[base]+names[n]);buf.guess_segment_properties()
                    hb.shape(font,buf,{'mark':True})
                    if [order[x.codepoint] for x in buf.glyph_infos]!=[base,n]:
                        count['substituted']+=1
                        continue
                    a,z=buf.glyph_positions
                    expected=(anchor.XCoordinate-m.MarkAnchor.XCoordinate,anchor.YCoordinate-m.MarkAnchor.YCoordinate,0)
                    actual=(a.x_advance+z.x_offset-a.x_offset,z.y_offset-a.y_offset,z.x_advance)
                    if actual!=expected:bad.append([base,n,actual,expected])
                    else:count['exact']+=1
                    if base=='uni2113':count['ell']+=1
        print(p.name,dict(count),'mismatches',len(bad),bad[:3],flush=True)
        assert not bad
