"""Non-destructive V19 native scene build. Run with uv run --frozen."""
from __future__ import annotations

from hashlib import file_digest
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'output/ue-steps19'
WEB = os.environ.setdefault('WEB_DIST', 'web-steps/.sites-checkout/dist')


def digest(path: Path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def build():
    from ue_district import packet
    OUT.mkdir(exist_ok=True, parents=True)
    data, stats = packet()
    base = ROOT/'output/district/scene.json'
    windows = ROOT/'output/blender-district'
    if digest(base) != json.loads((windows/'openings.json').read_text())['sourceHash']:
        raise ValueError("The fenestrated Blender District model does not match the district source")
    web_files = ('model.js', 'walk.js', 'alma.js', 'low-steps.js', 'low-garden.js',
                 'assets/alma/bronze.bin', 'assets/terrain.bin', 'assets/streets.bin',
                 'assets/streets.json', 'assets/campus.bin')
    sources = {name: digest(ROOT/WEB/name) for name in web_files}
    subprocess.run(['node', '--max-old-space-size=6144', 'src/ue_steps19.mjs'], cwd=ROOT, check=True)
    if any(digest(ROOT/WEB/name) != sha for name, sha in sources.items()):
        raise RuntimeError('Source changed during conversion. Rebuild the native model.')
    (OUT/'district.dat.tmp').write_bytes(data)
    (OUT/'district.dat.tmp').replace(OUT/'district.dat')
    stats.update(assets=WEB, inputs=sources, bytes=len(data),
                 sha256=digest(OUT/'district.dat'), scene_sha256=digest(OUT/'scene.json'),
                 blender_sha256=digest(windows/'render.json'))
    (OUT/'input.json.tmp').write_text(json.dumps(stats, indent=2, ensure_ascii=False))
    (OUT/'input.json.tmp').replace(OUT/'input.json')
    print('V19 native model', OUT, stats['scene_sha256'])


if __name__ == '__main__':
    build()
