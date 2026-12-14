from pathlib import Path
from PIL import Image
import struct
here=Path(__file__).resolve().parent
with (here/'maps.dat').open('wb') as fp:
    for i in range(4):
        im=Image.open(here/f'map-{i}.webp').convert('RGBA')
        print(i,im.size)
        assert max(im.size)<=2048
        fp.write(struct.pack('<II',*im.size))
        fp.write(im.tobytes('raw','BGRA'))
        if i==1:
            fp.write(im.getchannel('A').convert('RGBA').tobytes('raw','BGRA'))
