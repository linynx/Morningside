"""Compare optional -CrowdTrace44 log against the independently loaded survey."""
import re
import sys
from pathlib import Path

import numpy as np

from check import local_rays, route, solids

if len(sys.argv) != 2:
    raise SystemExit('Usage: runtime.py <UE game log produced with -CrowdTrace44>')
pattern = re.compile(r'Crowd44 i=(\d+) hit=(\d+) x=(-?[.\d]+) y=(-?[.\d]+) ground=(-?[.\d]+) root=(-?[.\d]+)')
log = Path(sys.argv[1]).read_text(errors='replace')
rows = np.asarray(pattern.findall(log), dtype=float)
if not len(rows):
    raise SystemExit('No -CrowdTrace44 output found')
tri = np.concatenate([t for _, _, t in solids()])
failed = False
for k in range(14):
    lane = rows[rows[:, 0] == k]
    if not len(lane):
        print('Missing walker', k)
        failed = True
        continue
    _, hit, x, y, g, z = lane.T
    trace = local_rays(tri, *route(k))
    expected = trace(x, y, np.full(len(x), 270.), np.full(len(x), -130.))
    # Account for rounded XY in the log at a 14.5 cm step edge.
    err = np.abs(g-expected)
    for dx, dy in ((.051,0.), (-.051,0.), (0.,.051), (0.,-.051)):
        if not np.any(err > .2):
            break
        offset = trace(x+dx, y+dy, np.full(len(x), 270.), np.full(len(x), -130.))
        err = np.minimum(err, np.abs(g-offset))
    bad = (hit != 1) | (err > .2) | (z-g < 45.) | (z-g > 130.)
    print(f'i={k:2} n={len(x)} hit={int(hit.sum())}/{len(hit)} '
          f'max floor error={err.max():.2f}cm root offset={(z-g).min():.2f}..{(z-g).max():.2f}cm')
    if np.any(bad):
        print(lane[bad][:5])
        failed = True
raise SystemExit(1 if failed else 0)
