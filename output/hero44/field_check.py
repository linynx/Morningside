"""Check the South Field native input and the proposed Butler Walk seating fit.

Run uv run --frozen python -B output/hero44/field_check.py. All coordinates
are local metres east, north, up. The optional annotated ortho is a coarse
raster cross-check of longitudinal spacing. It cannot determine exact seat
edges or distinguish every stone surface from visitors or pavement.
"""
import json
import mmap
from pathlib import Path
import re

import numpy as np
from PIL import Image


OUTPUT = Path(__file__).resolve().parents[1]
SCENE = OUTPUT / "ue-cathedral36/scene.json"
ORTHO = OUTPUT / "south-grove/ortho.jpg"
BEDS = "Garden • Front lawns"
SEATS = "Garden • South evergreen"
DECK = "Ground • Terraces"
PROPOSED_N = [-35.7, -50.7, -65.8, -80.8]
INPUTS = {
    (BEDS, "Grass", False), (BEDS, "Grass3", False),
    (SEATS, "Columbia_IndianaLimestone", True), (SEATS, "Sand", False),
    (DECK, "Sidewalk", True),
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def materials():
    """Read just the five flat batches from the compact city export."""
    pattern = re.compile(rb'\{"name":"([^"]+)","material":"([^"]+)","collision":(true|false)')
    data = {}
    with SCENE.open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as mm:
        for match in pattern.finditer(mm):
            name, mat, collision = match.groups()
            key = name.decode(), mat.decode(), collision == b"true"
            if key not in INPUTS:
                continue
            require(key not in data, f"Duplicate batch {key}")
            part = json.loads(mm[match.start():mm.find(b"}", match.end())+1])
            p = np.asarray(part["vertices"]).reshape(-1, 3)
            i = np.asarray(part["indices"]).reshape(-1, 3)
            require(i.min() >= 0 and i.max() < len(p), f"Bad indices for {key}")
            data[key] = p[i]
    require(data.keys() == INPUTS, "Missing native inputs")
    return data


def lawns(data):
    result = {}
    for mat in ("Grass", "Grass3"):
        t = data[BEDS, mat, False]
        a, b, c = t.transpose(1, 0, 2)
        area = np.cross(b-a, c-a)[:, 2] / 2
        e, n, _ = t.mean(axis=1).T
        ok = (abs(e) < 48) & (n > -103) & (n < -22) & (area > .000005)
        for label, keep in (("west", e < 0), ("east", e > 0)) if mat == "Grass" else [("butler", ok)]:
            use = ok & keep
            result[label] = {"top_faces": int(use.sum()), "plan_m2": round(float(area[use].sum()), 5)}
    total = sum(r["plan_m2"] for r in result.values())
    require(abs(total-5945.392) < .01, "Unexpected lawn footprint")
    return {"regions": result, "plan_m2": round(total, 4)}


def height(t, x, y):
    """Interpolate the highest upward-facing triangle at a point."""
    a, b, c = t.transpose(1, 0, 2)
    u, v, w = b-a, c-a, (x, y, 0)-a
    area = np.cross(u, v)[:, 2]
    p = np.cross(w, v)[:, 2]
    q = np.cross(u, w)[:, 2]
    use = (area > 1.e-9) & (p >= -1.e-9) & (q >= -1.e-9) & (p+q <= area+1.e-9)
    require(use.any(), "No upward face under seat")
    return float((a[use, 2]+(u[use, 2]*p[use]+v[use, 2]*q[use])/area[use]).max())


def seats(data):
    body = data[SEATS, "Columbia_IndianaLimestone", True]
    finish = data[SEATS, "Sand", False]
    deck = data[DECK, "Sidewalk", True]
    deck = deck[(deck[:, :, 0].max(1) > -10) & (deck[:, :, 0].min(1) < 10)]
    # The seat slab has two full rectangular top triangles per solid.
    a, b, c = body.transpose(1, 0, 2)
    up = np.cross(b-a, c-a)[:, 2] > .1
    tops = body[up & (abs(a[:, 0]) < 10)]
    lo, hi = tops.min(1), tops.max(1)
    require(len(tops) == 20 and np.allclose(hi[:, :2]-lo[:, :2], [.708, 3.04]), "Seat slab bounds")
    centers = np.unique(np.round((lo[:, :2]+hi[:, :2])/2, 4), axis=0)
    east = np.unique(centers[:, 0]).tolist()
    north = np.unique(centers[:, 1])[::-1].tolist()
    require(east == [-8.022, 8.022] and len(north) == 5 and len(centers) == 10, "Seat count")
    for x, y in centers:
        z = height(finish, x, y)
        require(abs(z-height(body, x, y)-.036) < .001, "Stone cap thickness")
        require(abs(z-height(deck, x, y)-.587) < .001, "Seat offset above walk")
    fitted = [round(height(deck, east[0], y)+.587, 4) for y in PROPOSED_N]
    for y, z in zip(PROPOSED_N, fitted):
        require(abs(height(deck, east[1], y)+.587-z) < .001, "Crossfall exceeds model allowance")
    # The runtime fit lowers the cap 73 mm. Slate is 42 mm above the
    # collision deck, leaving a 472 mm seat above the visible path.
    adjusted = [round(z-.073, 4) for z in fitted]
    return {"source": {"count": len(centers), "rows_n": north, "collision_wh": [.708, 3.04],
                       "cap_above_collision": .036},
            "fit": {"count": 2*len(PROPOSED_N), "columns_e": east, "rows_n": PROPOSED_N,
                    "unadjusted_top_z": fitted, "center_top_z": adjusted,
                    "above_collision_deck": .514, "above_visible_path": .472}}


def raster():
    if not ORTHO.is_file():
        return {"available": False}
    with Image.open(ORTHO) as image:
        luma = np.asarray(image.convert("L"), dtype=float)
    require(luma.shape == (1006, 1150), "Recheck annotated ortho grid")
    # Read the 10-m grid printed on the local overlay. Remove the median
    # background per column so the vertical annotations do not drive peaks.
    e = (np.arange(luma.shape[1])-575) / 4.79
    n = (431-np.arange(luma.shape[0])) / 4.79
    rows = (n <= -32) & (n >= -85)
    residual = luma-np.median(luma[rows], axis=0)
    windows = []
    for sign in (-1, 1):
        # Search a strip, independently of the proposed bench locations.
        inside = (e*sign >= 7.35) & (e*sign < 10.1)
        outside = (e*sign >= 10.1) & (e*sign < 11.1)
        def profile(mask):
            raw = residual[:, mask].clip(0).mean(axis=1)
            return np.convolve(raw, np.full(15, 1/15), mode="same")
        scores = np.where(rows, profile(inside), 0.)
        outer = profile(outside)
        found = []
        while scores.max() > 16:
            k = int(scores.argmax())
            weight = (residual[k-7:k+8, inside].mean(axis=0)-20).clip(0)
            require(weight.sum() > 0, "No localized contrast")
            found.append([float(np.average(e[inside], weights=weight)), n[k], outer[k]])
            scores[k-20:k+21] = 0.
        windows.append(sorted(found, key=lambda r: -r[1]))
    w, e = np.asarray(windows)
    require(len(w) > 0 and np.max(abs(w[:, 1]-e[:, 1])) < 1., "Unpaired bright patches")
    # A brighter transverse opening extends well beyond both seat bands.
    broad = (w[:, 2]+e[:, 2])/2 > 17
    mids = (w[:, 1]+e[:, 1])/2
    require(broad.sum() == 1 and (~broad).sum() == 4, "Unexpected raster signature")
    return {"available": True, "metres_per_pixel_approx": .209,
            "west_contrast_en": w[~broad, :2].round(2).tolist(),
            "east_contrast_en": e[~broad, :2].round(2).tolist(),
            "paired_rows_n": mids[~broad].round(2).tolist(),
            "broad_opening_n": round(float(mids[broad][0]), 2),
            "max_paired_row_residual_m": round(float(abs(mids[~broad]-PROPOSED_N).max()), 2),
            "limits": "Contrast centers include curb and clearing. Only northing spacing is fitted."}


if __name__ == "__main__":
    mesh = materials()
    print(json.dumps({"native_lawns": lawns(mesh), "seating_m": seats(mesh), "ortho": raster()}))
