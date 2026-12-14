import json
import os
from pathlib import Path

from architecture import build, spawn
from geom import group, save
from plan import shape_plan


def scene():
    Path("output").mkdir(exist_ok=True)
    bs, city = shape_plan()
    places = [
        spawn("College Walk", 0, -12, 0),
        spawn("Low Plaza", -6, 28, 2),
        spawn("South Field", 6, -35, 0, 180),
        spawn("Butler Library", 0, -103, 0, 180),
        spawn("St. Paul's Chapel", 52, 102, 6, 90),
        spawn("Engineering Terrace", 87, 242, 6, 0),
        spawn("Broadway", -119, -2, 0, 90),
        spawn("Revson Plaza", 132, 59, 6, 90),
        spawn("Low Rotunda", 0, 89, 9),
    ]
    for b in bs:
        places.extend(build(b))
    import landmarks
    import lerner

    lerner.detail(next(b for b in bs if b["name"] == "Alfred J. Lerner Hall"))
    group("Low • Rotunda and portico")
    landmarks.low(0, 102, 6, 59.7, 60, 19)
    group("Butler • Colonnade")
    landmarks.butler(0, -133, 0, 80, 50, 37.1)
    group("Chapel • Sanctuary")
    landmarks.chapel(87, 102, 6, 43, 25, 14)
    group("Low • Alma Mater")
    landmarks.alma(0, 49, 4.5)
    from landscape import site

    site(bs, city)
    path = "output/scene.json"
    save(path + ".tmp", places, bs)
    os.replace(path + ".tmp", path)
    print(
        path, len(bs), "buildings", len(places) - 9, "floors", len(places), "locations"
    )
    Path("data/plan.json").write_text(json.dumps(bs, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    scene()
