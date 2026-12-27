"""Draw the static 360 px glass dial plate as little-endian RGB565."""
import math
import struct
from pathlib import Path

SIZE = 360
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
data = bytearray()

def smooth(lo, hi, v):
    t = max(0, min(1, (v-lo)/(hi-lo)))
    return t*t*(3-2*t)

for y in range(SIZE):
    for x in range(SIZE):
        dx, dy = x-180, y-180
        r = math.hypot(dx,dy)
        soft_cyan = math.exp(-((x-109)**2/101**2+(y-84)**2/114**2))
        radial = max(0, 1-r/183)
        bounce = math.exp(-((x-251)**2/102**2+(y-228)**2/114**2))
        lens = 1-smooth(112,122,r)
        dark = (5+5*radial, 19+13*radial, 26+17*radial)
        rgb = tuple(k+a*soft_cyan+b*bounce+c*lens for k,a,b,c in zip(dark,(6,26,34),(2,10,14),(1,5,8)))
        # Thin bevel around the dial. The upper-left edge catches the light.
        direction = max(0,(-dx-dy)/(math.sqrt(2)*max(1,r)))
        if r > 167:
            rim = smooth(167,173,r)*(1-smooth(178.5,179.6,r))
            seam = max(0,1-abs(r-175.5)/1.8)
            rgb = tuple(k*(1-.45*rim)+rim*a+seam*direction*b for k,a,b in zip(rgb,(4,13,16),(40,80,89)))
        if r >= 180:
            rgb = (2, 8, 13)
        dither = BAYER[y&3][x&3]/16-.47
        r5,g6,b5 = (min(n,max(0,round(c*n/255+dither))) for c,n in zip(rgb,(31,63,31)))
        data += struct.pack('<H',(r5<<11)|(g6<<5)|b5)

Path(__file__).with_name('rotor_glass.rgb565').write_bytes(data)
