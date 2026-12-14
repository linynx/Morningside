"""Drape exterior walking routes and place street furniture from OSM.
Copyright OpenStreetMap contributors, distributed under ODbL 1.0.
"""
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
from math import atan2,sin,cos,hypot
import numpy as np
from PIL import Image,ImageDraw
from shapely.geometry import LineString,Point,box
from shapely.strtree import STRtree
from gis import project
CACHE=Path('output/relief')

def outline(cover,holes):
    ways={};markers={}
    for file in ('riverside','morningside'):
        root=ET.parse(CACHE/(file+'.osm'))
        pts={}
        def tags(n):return {e.get('k'):e.get('v') for e in n.findall('tag')}
        for n in root.iter('node'):
            x,y=pts[n.get('id')]=project(float(n.get('lon')),float(n.get('lat')))
            if not (-937<x<949 and -910<y<965):continue
            if any(a<x<c and b<y<d for a,b,c,d,h in holes):continue
            t=tags(n)
            obj=t.get("highway") or t.get('amenity')
            if obj in {'bench','street_lamp','waste_basket','bus_stop','traffic_signals','post_box','bicycle_parking'}:
                markers[n.get('id')]=(obj,x,y)
        for w in root.iter('way'):
            t=tags(w)
            if t.get('indoor')=='yes' or 'level' in t or 'tunnel' in t:continue
            if t.get('highway') not in ['footway','path','steps','pedestrian','cycleway']:continue
            line=[pts[n.get('ref')] for n in w.findall('nd') if n.get('ref') in pts]
            if len(line)>1:ways[w.get('id')]=(line,t)
    g=Image.new('L',(4096,4096))
    draw=ImageDraw.Draw(g)
    def pixels(v):return list(map(tuple,np.rint(np.array(v)*2+2048).astype(int)))
    lines=[]
    for line,t in ways.values():
        kind=t.get('highway')
        try:w=float(t.get('width',0))
        except ValueError:w=0
        if w<=0:w={'path':1.66,'footway':2.28,'pedestrian':4.,'steps':2.,'cycleway':2.47}[kind]
        draw.line(pixels(line),fill=255,width=round(min(6.,max(1.,w))*2),joint='curve')
        lines.append(LineString(line))
    paved=(np.array(g)>0)&(cover==2)
    cover[paved]=0
    print(len(lines),'OSM walk segments, park path coverage',np.sum(paved)*.25)
    ix=STRtree(lines)
    objects=[];signals=[]
    for ident,(tag,x,y) in markers.items():
        kind=cover[round(y*2+2048),round(x*2+2048)]
        if tag=='traffic_signals':
            if kind==1:signals.append((x,y))
            continue
        if kind in (1,3):continue
        pt=Point(x,y)
        line=lines[ix.nearest(pt)]
        t=line.project(pt)
        p=line.interpolate(max(0,t-.32));q=line.interpolate(t+.32)
        angle=atan2(q.y-p.y,q.x-p.x)
        k=line.interpolate(t)
        if cos(angle)*(k.y-y)-sin(angle)*(k.x-x)<0:angle+=np.pi
        objects.append([tag,x,y,round(angle,3)])
    # Signals in OSM are usually intersection nodes. Choose a nearby curb,
    # keeping support poles and benches off the car surface. Orientation and
    # height are approximated. These do not represent observed signal timing.
    for x,y in signals:
        if y<-330 or y>466 or min(abs(x+141),abs(x-133))>18:continue
        side=-1 if x<0 else 1
        a=(-157 if x<-141 else -125) if x<0 else (123.6 if x<133 else 142.6)
        d=-1 if a in (-157,123.6) else 1
        for v in [y+7*d,y+8*d,y+10*d,y-9*d]:
            if cover[round(v*2+2048),round(a*2+2048)] or any(hypot(a-r[1],v-r[2])<5 for r in objects):continue
            objects.append(['signal',a,round(v,2),d]);break
    print(Counter(r[0] for r in objects))
    return objects
