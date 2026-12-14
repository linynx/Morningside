"""Triangulate local station sign lettering in cap-height units. No font is bundled."""
from pathlib import Path
import struct
import sys
from PIL import ImageFont

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parents[1] / "src"))
import landmarks as outlines  # noqa: E402

for name in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"):
    try:
        face = ImageFont.truetype(name, size=85)
        break
    except OSError:
        continue
else:
    face = ImageFont.load_default(size=85)
outlines._face = lambda: face
cap = face.getmask("H").size[1]
out = bytearray(b"SIG8")
for code in range(32, 127):
    ch = chr(code)
    width, triangles = outlines._letter(ch)
    left, top, right, bottom = face.getbbox(ch, anchor="ls")
    out.extend(struct.pack("<fi", width/cap + .019, 3*len(triangles)))
    for triangle in triangles:
        for x, y in triangle:
            out.extend(struct.pack("<ff", (left+x)/cap, (y-bottom)/cap-.5))
target = base / "Campus/Content/Station48/Letters48.bin"
target.parent.mkdir(exist_ok=True)
target.write_bytes(out)
print("Station48 letters", len(out), "bytes")
