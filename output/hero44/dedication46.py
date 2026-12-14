"""Generate original letter outlines and pins, without embedding a font or photo."""
from math import cos, sin, tau
from pathlib import Path
import struct
import sys

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parents[1] / 'src'))
from landmarks import _text  # noqa: E402


class Inlay:
    def __init__(self):
        self.vertices = []

    def t(self, ink, *points):
        for e, _, n in points:
            assert abs(e) < 1.4 and abs(n) < 1.6
            self.vertices.extend((float(e), float(n)))


# Text and arrangement from the CUFO September 2026 close-up. Widths are
# estimates relative to the long sides, not a measured historic drawing.
inlay = Inlay()
for line, offset, width, height in [
    ('CHARLES·FOLLEN·MᶜKIM', .71, 2.59, .104),
    ('ARCHITECT', .53, 1.45, .105),
    ('MDCCCXLVII · MDCCCCIX', .33, 1.66, .067),
    ('DESVPER·ARTIFICIS', -.008, 1.56, .10),
    ('SPECTANT·MONVMENTA', -.205, 2.04, .10),
    ('PER·ANNOS', -.399, .974, .105),
]:
    _text(inlay, line, 0., 0., offset, width, height, spacing=8.)
for x in (-.47, 0., .47):
    for i in range(24):
        a, b = i*tau/24, (i+1)*tau/24
        inlay.t(None, (x, 0., .16), (x+.032*cos(a), 0., .16+.032*sin(a)),
                (x+.032*cos(b), 0., .16+.032*sin(b)))
assert len(inlay.vertices) % 6 == 0
target = base / 'Campus/Content/Plaza46/Inlay46.bin'
target.parent.mkdir(exist_ok=True)
target.write_bytes(b'PL46' + struct.pack('<%df' % len(inlay.vertices), *inlay.vertices))
print('Inlay triangles', len(inlay.vertices)//6)
