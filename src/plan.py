"""Reconcile NYC DoITT outlines with individual university buildings and floor series."""

import json
from pathlib import Path

from shapely.geometry import Polygon
from shapely.geometry import box as rect
from shapely.geometry.polygon import orient

from gis import polygons

# Approximate level ranges, ordered bottom to top. These are modelling hypotheses
# wherever the campus directories only supply the total, not every level label.
# Name, city id, range, entrance, front, facade, display height override (m).
TABLE = """Alfred J. Lerner Hall|397140|B2 B 1-8|2|E|curtain|30
Avery Hall|292783|B 1-7|3|W|red|24
Buell Hall|816230|1-3|1|W|brick|11
Butler Library|913176|SB 2-11|2|N|library|37.1
Carman Hall|92109|B 1-13|1|E|dorm|
Casa Italiana|843872|1-6|1|W|stone|27
Chandler Hall|66862|1-11|3|E|red|33
Computer Center|0|B 1 2|2|S|below|
Computer Science|251922|4-5|4|W|modern|9.2
Dodge Hall|510053|B 1-7|3|N|red|23
Dodge Physical Fitness Center|0|B3 B2 B1 1-3|3|S|below|
Earl Hall|517191|1-4|2|E|red|15
East Campus|173692|B 1-23|1|W|dorm|
Engineering Terrace|251922|B 1-3|3|S|terrace|8.6
Faculty House|47114|B 1-5|1|S|brick|20
Fairchild Center|407921|1-12|4|W|modern|39
Fayerweather Hall|526972|1-8|3|W|red|25
Furnald Hall|614968|B 1-10|1|E|brick|
Hamilton Hall|42345|1-8|1|S|red|
Hartley Hall|116242|B 1-10|1|W|brick|
Havemeyer Extension|1264159|1-8|3|E|brick|26
Havemeyer Hall|1264159|1-8|3|S|red|27
Heyman Center|173692|B 1-3|1|W|stone|12
International Affairs Building|482852|1-18|4|W|modern|50
Jerome Greene Annex|671179|1-3|1|E|stone|11.4
Jerome Greene Hall|671179|B 1-10|3|W|stone|32
John Jay Hall|816386|B 1-15|1|N|brick|
Kent Hall|512314|2-6|3|N|red|18
Lewisohn Hall|77434|B 1-6|3|E|red|23
Low Library|551695|B 1-4|2|S|limestone|19
Mathematics|824231|B 1-6|3|E|red|22
Mudd Building|777076|B 1-18|4|S|modern|56
Northwest Corner Building|1114434|1-14|4|E|metal|53
Philosophy Hall|165715|B 1-7|3|W|red|24
President's House|61176|1-4|1|S|brick|17
Pulitzer Hall|586334|B 1-8|1|S|red|
Pupin Hall|1273173|B 1-14|5|S|brick|41
Schapiro CEPSR|1273174|1-12|4|S|modern|39
Schermerhorn Extension|532626|1-13|4|W|brick|37
Schermerhorn Hall|765125|1-9|4|S|red|24
St. Paul's Chapel|593730|B 1-2|1|W|chapel|14
University Hall|186607|1-4|2|E|stone|13
Uris Hall|186607|B3 B2 B 1-9|1|S|modern|34
Wallach Hall|552723|B 1-10|1|W|brick|
Wien Hall|47114|B 1-12|1|W|brick|
William and June Warren Hall|865197|LL 1-9|1|W|modern|
William C. Warren Hall|996555|B 1-10|1|N|modern|
420 West 116th Street|1264341|B 1-10|1|N|dorm|
School of Social Work|990138|0-12|1|W|modern|
The Greenhouse|126|1-3|1|N|brick|
Butler Hall|67324|B 1-15|1|N|brick|"""


def as_ranges(text):
    levels = []
    for w in text.split():
        if "-" in w:
            a, b = w.split("-")
            levels.extend(str(i) for i in range(int(a), int(b) + 1))
        else:
            levels.append(w)
    return levels


def split(name, p):
    if name == "John Jay Hall":
        return p.simplify(0.8)
    if name == "Low Library":
        return Polygon(
            [
                (-17.2, 77),
                (17.2, 77),
                (17.2, 81),
                (21.2, 85),
                (29.85, 85),
                (29.85, 119.4),
                (21.2, 119.4),
                (17.4, 123.6),
                (17.4, 132.4),
                (-17.4, 132.4),
                (-17.4, 123.6),
                (-21.2, 119.4),
                (-29.85, 119.4),
                (-29.85, 85),
                (-21.2, 85),
                (-17.2, 81),
            ]
        )
    if name == "Butler Library":
        return rect(-40, -158, 40, -108)
    if name == "St. Paul's Chapel":
        return Polygon(
            [
                (65.5, 93),
                (77, 93),
                (80.4, 92),
                (80.4, 89.5),
                (92.3, 89.5),
                (92.3, 92.7),
                (95, 92.7),
                (96, 94),
                (102.7, 94),
                (102.7, 96),
                (106, 97),
                (109, 100),
                (109, 104),
                (106, 107),
                (102.7, 108),
                (102.7, 110),
                (96, 110),
                (95, 111.4),
                (92.3, 111.4),
                (92.3, 114.5),
                (80.4, 114.5),
                (80.4, 111.4),
                (77, 111.4),
                (76, 111),
                (65.5, 111),
            ]
        )
    if name == "Dodge Physical Fitness Center":
        return rect(-88, 237, -39, 277)
    if name == "Computer Center":
        return rect(-38, 256, -29, 279)
    if name == "Engineering Terrace":
        return rect(77.22, 235.2, 98.6, 269.7)
    if name == "Computer Science":
        return p.intersection(rect(98.75, 234, 120, 277))
    if name == "Havemeyer Extension":
        return p.intersection(rect(-78, 211, -51, 230))
    if name == "Havemeyer Hall":
        return p.difference(rect(-78, 211, -51, 230))
    if name == "Uris Hall":
        return p.intersection(rect(-38, 169, 37, 219))
    if name == "University Hall":
        return p.intersection(rect(-38, 219, 37, 255))
    if name == "Heyman Center":
        return p.intersection(rect(246, 139, 268, 155))
    if name == "East Campus":
        return p.difference(rect(246, 139, 268, 155))
    if name == "Wien Hall":
        return p.intersection(rect(220, 10, 249.3, 77))
    if name == "Faculty House":
        return p.intersection(rect(249.3, 40, 286, 77))
    if name == "Jerome Greene Hall":
        return p.intersection(rect(148, 12, 208.6, 82))
    if name == "Jerome Greene Annex":
        return rect(208.6, 55.5, 220.4, 77)
    if name == "International Affairs Building":
        return p.intersection(rect(147, 125.9, 217, 155))
    return p


def shape_plan():
    props = {f["name"]: f for f in json.loads(Path("data/floors.json").read_bytes())}
    city = {k: (p, h, z) for k, p, h, z in polygons()}
    out = []
    rows = TABLE.splitlines()
    for key, f in props.items():
        if f.get("city_id") and key != "The Greenhouse":
            face = (
                "E"
                if "Drive" in key
                else ("N" if "116th" in key or "119th" in key else "S")
            )
            rows.append(
                f"{key}|{f['city_id']}|B 1-{f['above_ground_count'] or 6}|1|{face}|brick|"
            )
    for row in rows:
        name, k, range_, entry, side, style, height = row.split("|")
        k = int(k)
        p, ch, street = city.get(k, (None, 0, None))
        p = split(name, p).simplify(0.6)
        assert p.geom_type == "Polygon" and p.is_valid, name
        x, y = p.centroid.coords[0]
        ground = (
            6.0 if x < 120 and y > 8 else (6.0 if name == "Jerome Greene Hall" else 0.0)
        )
        f = props.get(name, {})
        levels = as_ranges(range_)
        i = levels.index(entry)
        h = float(height or ch)
        if style == "below":
            top = ground - 0.25
            zs = [top - (len(levels) - j) * 3.8 for j in range(len(levels) + 1)]
        elif name == "Low Library":
            zs = [1.4, 5.2, 9.0, 14.5, 20.0, 25.0]
        elif name == "St. Paul's Chapel":
            zs = [2.5, 6.0, 10.5, 20.0]
        elif name == "Butler Library":
            zs = [-3.8, 0, 4.2, 8.4, 12.4, 16.2, 20, 23.42, 26.84, 30.26, 33.68, 37.1]
        elif name == "Engineering Terrace":
            zs = [-9, -5.25, -1.5, 2.25, 6.0]
        else:
            zs = [
                ground + (j - i) * (3.75 if j < i else h / (len(levels) - i))
                for j in range(len(levels) + 1)
            ]
        out.append(
            {
                "name": name,
                "polygon": [list(pt) for pt in orient(p).exterior.coords[:-1]],
                "levels": levels,
                "z": [round(v, 3) for v in zs],
                "ground": ground,
                "entry": entry,
                "front": side,
                "style": style,
                "city_id": k or None,
                "city_roof_m": ch or None,
                "city_ground_m": street,
                "source": f.get("source"),
                "official_stories": f.get("stories_count"),
                "confirmed_levels": f.get("levels", []),
                "official_entrance": f.get("campus_level"),
            }
        )
    return out, city
