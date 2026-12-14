from pathlib import Path
from gis import project
import xml.etree.ElementTree as ET
from survey_city import features
import shapely as shp
from shapely.geometry import LineString,Point,Polygon
from collections import Counter
import numpy as np
from PIL import Image,ImageDraw
park=max((p for k,p in features("parks") if k.get("parknum")=="M056"),key=lambda p:p.area)
shp.prepare(park)
def items():
    nodes={}
    ways={}
    tags={}
    bounds=park.buffer(2.5)
    shp.prepare(bounds)
    for file in ('output/transit/south.osm','output/relief/morningside.osm'):
        raw=ET.parse(file).getroot()
        for n in raw.iter('node'):
            i=int(n.get('id'))
            nodes[i]=project(float(n.get('lon')),float(n.get('lat')))
            if len(n) and bounds.contains(Point(nodes[i])): tags[i]={t.get('k'):t.get('v') for t in n.iter('tag')}
        for w in raw.iter('way'):
            i=int(w.get('id'))
            a=[int(t.get('ref')) for t in w.iter('nd')]
            if len(a)<2 or not all(k in nodes for k in a):continue
            pts=[nodes[k] for k in a]
            if not any(228<x<547 and -490<y<560 for x,y in pts):continue
            line=LineString(pts)
            if bounds.intersects(line):ways[i]=({t.get('k'):t.get('v') for t in w.iter('tag')},line)
    return ways,[(nodes[i],t) for i,t in tags.items()]
def paths(ways):
    return [(i,t,l) for i,(t,l) in ways.items() if t.get('highway') in ('steps','footway','cycleway','path','pedestrian','bridleway') and l.distance(park)<.5]
if __name__=='__main__':
    ways,nodes=items()
    print(park.bounds,len(ways),len(nodes))
    for key in ('highway','natural','leisure','amenity','man_made','barrier','waterway','sport','tourism','historic'):
        print(key,Counter(t[key] for t,l in ways.values() if key in t),Counter(t[key] for p,t in nodes if key in t))
    for p,t in nodes:
        if 'tourism' in t or 'historic' in t or 'waterway' in t:print(p,t.get('name',t.get('waterway')))
    im=Image.new('RGB',(700,2140),'#555');draw=ImageDraw.Draw(im)
    def pt(x,y):return ((x-220)*2,(570-y)*2)
    draw.polygon([pt(*p) for p in park.exterior.coords],fill='#374a42')
    for i,(t,l) in ways.items():
        typ=t.get('highway')
        if t.get('natural')=='water' or t.get('leisure') in ('pitch','playground') or t.get('waterway'):
            print(i,l.bounds,t.get('name'),t.get('sport'),t.get('waterway'))
            draw.polygon([pt(*p) for p in l.coords],fill='#118daa' if 'natural' in t else '#a65d35')
        if typ in ('footway','steps','path','pedestrian','cycleway'):
            draw.line([pt(*p) for p in l.coords],fill='#ff7261' if typ=='steps' else '#ddd',width=5 if typ=='steps' else 2)
    for y in range(-450,560,50):draw.text(pt(223,y),str(y))
    for x in range(250,560,50):draw.text(pt(x,565),str(x))
    for p,t in nodes:
        if 'tourism' in t or 'historic' in t or 'waterway' in t:draw.text(pt(*p),t.get('name','X'),fill='yellow')
    im.save('output/lightwalk/map.png')
