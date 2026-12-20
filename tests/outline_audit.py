"""Evaluate the area, bounds, contour orientation and speed of compiled curves."""
import sys,math,csv,string,json
from pathlib import Path
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.misc.roundTools import otRound
import numpy as np
from shapely import Polygon
from concurrent.futures import ProcessPoolExecutor
def curves(g):
 p=RecordingPen();g.draw(p);return p.value
def area(g):
 p=AreaPen(None);g.draw(p);return p.value
def bound(g):
 p=BoundsPen(None);g.draw(p);return p.bounds
T=np.linspace(0,1,97)[1:,None]
def contour(pts):
 rows=[]
 for op,k in pts:
  if op=='moveTo':rows=[k[0]]
  elif op=='lineTo':rows.append(k[0])
  elif op=='curveTo':
   a=np.array([rows[-1],*k],dtype=float);u=1-T
   rows.extend(u**3*a[0]+3*u*u*T*a[1]+3*u*T*T*a[2]+T**3*a[3])
  elif op=='closePath':yield Polygon(rows)
  else:raise ValueError(op)
def minimum_speed(xy):
 a,b,c=np.diff(np.array(xy,float),axis=0)
 v=a;w=2*(b-a);z=a-2*b+c
 # Find all interior stationary values of |B'(t)| squared.
 roots=np.roots([2*z@z,3*w@z,w@w+2*v@z,v@w])
 ts=[0.,1.]+[t.real for t in roots if abs(t.imag)<1e-8 and 0<t.real<1]
 return 3*min(np.linalg.norm(v+w*t+z*t*t) for t in ts)
