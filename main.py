#!/usr/bin/env python3
"""The Wisp Open - golf card. Pure stdlib PNG renderer (supersampled)."""
import math, os, struct, zlib

SS = 2
W = H = 1024
CW, CH = W * SS, H * SS
buf = bytearray(CW * CH * 3)

def blend(x, y, col, a=1.0):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        if a >= 1.0:
            buf[i], buf[i+1], buf[i+2] = col
        else:
            buf[i]   = int(buf[i]   * (1-a) + col[0] * a)
            buf[i+1] = int(buf[i+1] * (1-a) + col[1] * a)
            buf[i+2] = int(buf[i+2] * (1-a) + col[2] * a)

def S(v): return v * SS

def span_fill(yy, x0, x1, col, a=1.0):
    if yy < 0 or yy >= CH: return
    x0 = max(0, x0); x1 = min(CW-1, x1)
    if x1 < x0: return
    i0 = (yy*CW + x0)*3; i1 = (yy*CW + x1 + 1)*3
    if a >= 1.0:
        buf[i0:i1] = bytes(col) * (x1-x0+1)
    else:
        ia = 1-a; cr, cg, cb = col
        for i in range(i0, i1, 3):
            buf[i] = int(buf[i]*ia + cr*a)
            buf[i+1] = int(buf[i+1]*ia + cg*a)
            buf[i+2] = int(buf[i+2]*ia + cb*a)

def rect(x, y, w, h, col, a=1.0):
    for yy in range(int(S(y)), int(S(y+h))):
        span_fill(yy, int(S(x)), int(S(x+w))-1, col, a)

def rrect(x, y, w, h, r, col, a=1.0):
    for yy in range(int(S(y)), int(S(y+h))):
        fy = yy / SS
        dy = max(y + r - fy, 0, fy - (y + h - r))
        inset = r - math.sqrt(max(0.0, r*r - dy*dy)) if dy > 0 else 0
        span_fill(yy, int(S(x+inset)), int(S(x+w-inset))-1, col, a)

def ellipse(cx, cy, rx, ry, col, a=1.0):
    for yy in range(int(S(cy-ry)), int(S(cy+ry))+1):
        fy = (yy/SS - cy) / ry
        if abs(fy) > 1: continue
        span = rx * math.sqrt(1 - fy*fy)
        span_fill(yy, int(S(cx-span)), int(S(cx+span)), col, a)

def circle(cx, cy, r, col, a=1.0):
    ellipse(cx, cy, r, r, col, a)

def poly(pts, col, a=1.0):
    ys = [p[1] for p in pts]
    for yy in range(int(S(min(ys))), int(S(max(ys)))+1):
        fy = yy / SS
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
            if (y1 <= fy < y2) or (y2 <= fy < y1):
                xs.append(x1 + (fy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            span_fill(yy, int(S(xs[i])), int(S(xs[i+1])), col, a)

def line(x1, y1, x2, y2, w, col, a=1.0):
    dx, dy = x2-x1, y2-y1
    d = math.hypot(dx, dy) or 1.0
    nx, ny = -dy/d*w/2, dx/d*w/2
    poly([(x1+nx,y1+ny),(x2+nx,y2+ny),(x2-nx,y2-ny),(x1-nx,y1-ny)], col, a)
    circle(x1, y1, w/2, col, a)
    circle(x2, y2, w/2, col, a)

def arc(cx, cy, r, a0, a1, w, col, alpha=1.0):
    steps = max(8, int(abs(a1-a0) * r * SS))
    for i in range(steps+1):
        t = a0 + (a1-a0) * i / steps
        circle(cx + r*math.cos(t), cy + r*math.sin(t), w/2, col, alpha)

# ---- stroke font, grid 6 wide x 10 tall (y down) ----
F = {
'A':[[(0,10),(3,0),(6,10)],[(1.2,6.5),(4.8,6.5)]],
'B':[[(0,0),(0,10)],[(0,0),(4,0),(5.5,1.5),(5.5,3.5),(4,5),(0,5)],[(0,5),(4.5,5),(6,6.5),(6,8.5),(4.5,10),(0,10)]],
'C':[[(6,2),(4.5,0.3),(2,0.3),(0.3,2),(0.3,8),(2,9.7),(4.5,9.7),(6,8)]],
'D':[[(0,0),(0,10)],[(0,0),(3.5,0),(6,2.5),(6,7.5),(3.5,10),(0,10)]],
'E':[[(6,0),(0,0),(0,10),(6,10)],[(0,5),(4.5,5)]],
'F':[[(6,0),(0,0),(0,10)],[(0,5),(4.5,5)]],
'G':[[(6,2),(4.5,0.3),(2,0.3),(0.3,2),(0.3,8),(2,9.7),(4.5,9.7),(6,8),(6,5.5),(3.5,5.5)]],
'H':[[(0,0),(0,10)],[(6,0),(6,10)],[(0,5),(6,5)]],
'I':[[(3,0),(3,10)],[(1,0),(5,0)],[(1,10),(5,10)]],
'J':[[(6,0),(6,8),(4.5,9.7),(1.5,9.7),(0,8)]],
'K':[[(0,0),(0,10)],[(6,0),(0.5,5.5)],[(1.8,4.2),(6,10)]],
'L':[[(0,0),(0,10),(6,10)]],
'M':[[(0,10),(0,0),(3,5),(6,0),(6,10)]],
'N':[[(0,10),(0,0),(6,10),(6,0)]],
'O':[[(2,0.3),(4,0.3),(5.7,2),(5.7,8),(4,9.7),(2,9.7),(0.3,8),(0.3,2),(2,0.3)]],
'P':[[(0,10),(0,0),(4.2,0),(6,1.8),(6,4),(4.2,5.8),(0,5.8)]],
'Q':[[(2,0.3),(4,0.3),(5.7,2),(5.7,8),(4,9.7),(2,9.7),(0.3,8),(0.3,2),(2,0.3)],[(3.8,7),(6.2,10)]],
'R':[[(0,10),(0,0),(4.2,0),(6,1.8),(6,4),(4.2,5.8),(0,5.8)],[(3.2,5.8),(6,10)]],
'S':[[(6,1.8),(4.5,0.3),(1.8,0.3),(0.3,1.8),(0.3,3.8),(1.8,5),(4.5,5.6),(5.7,7),(5.7,8.5),(4.2,9.7),(1.5,9.7),(0,8.2)]],
'T':[[(0,0),(6,0)],[(3,0),(3,10)]],
'U':[[(0,0),(0,8),(1.8,9.7),(4.2,9.7),(6,8),(6,0)]],
'V':[[(0,0),(3,10),(6,0)]],
'W':[[(0,0),(1.5,10),(3,4),(4.5,10),(6,0)]],
'X':[[(0,0),(6,10)],[(6,0),(0,10)]],
'Y':[[(0,0),(3,4.5),(6,0)],[(3,4.5),(3,10)]],
'Z':[[(0,0),(6,0),(0,10),(6,10)]],
'0':[[(2,0.3),(4,0.3),(5.7,2),(5.7,8),(4,9.7),(2,9.7),(0.3,8),(0.3,2),(2,0.3)]],
'1':[[(1.5,2),(3.5,0),(3.5,10)],[(1.5,10),(5.5,10)]],
'2':[[(0.5,2),(2,0.3),(4.2,0.3),(5.7,2),(5.7,4),(0.3,10),(6,10)]],
'3':[[(0.5,1.5),(2,0.3),(4.2,0.3),(5.7,2),(4.5,4.5),(2.5,4.8)],[(4.5,4.5),(5.7,6.5),(5.7,8.5),(4.2,9.7),(1.8,9.7),(0.3,8.2)]],
'4':[[(4.5,10),(4.5,0),(0,7),(6,7)]],
'5':[[(6,0),(0.5,0),(0.5,4.5),(4,4.2),(5.7,6),(5.7,8.5),(4.2,9.7),(1.5,9.7),(0,8.2)]],
'6':[[(5.5,1.5),(3.5,0.3),(1.2,2),(0.3,5),(0.3,8),(1.8,9.7),(4.2,9.7),(5.7,8),(5.7,6.2),(4.2,4.8),(1.5,5),(0.3,6.5)]],
'7':[[(0,0),(6,0),(2.5,10)]],
'8':[[(2,0.3),(4,0.3),(5.5,1.8),(5.5,3.5),(4,5),(2,5),(0.5,3.5),(0.5,1.8),(2,0.3)],[(2,5),(4,5),(5.7,6.8),(5.7,8.5),(4.2,9.7),(1.8,9.7),(0.3,8.5),(0.3,6.8),(2,5)]],
'9':[[(0.5,8.5),(2.5,9.7),(4.8,8),(5.7,5),(5.7,2),(4.2,0.3),(1.8,0.3),(0.3,2),(0.3,3.8),(1.8,5.2),(4.5,5),(5.7,3.5)]],
' ':[], '.':[[(3,9.6),(3,10)]], '-':[[(1,5),(5,5)]], '/':[[(5.5,0),(0.5,10)]],
'·':[[(3,4.8),(3,5.2)]], "'":[[(3,0),(3,2.5)]], '!':[[(3,0),(3,7)],[(3,9.6),(3,10)]],
}

def text_w(s, size, tracking=0.22):
    u = size / 10.0
    return sum((6 + tracking*10) * u if ch != ' ' else 4.2*u for ch in s) - tracking*10*u

def text(s, x, y, size, col, w=None, align='left', tracking=0.22, alpha=1.0):
    u = size / 10.0
    w = w if w else max(2.2, size * 0.13)
    total = text_w(s, size, tracking)
    if align == 'center': x -= total/2
    if align == 'right': x -= total
    cx = x
    for ch in s.upper():
        if ch == ' ':
            cx += 4.2*u; continue
        for stroke in F.get(ch, []):
            for i in range(len(stroke)-1):
                (gx1,gy1),(gx2,gy2) = stroke[i], stroke[i+1]
                line(cx+gx1*u, y+gy1*u, cx+gx2*u, y+gy2*u, w, col, alpha)
            if len(stroke) == 1:
                circle(cx+stroke[0][0]*u, y+stroke[0][1]*u, w/2, col, alpha)
        cx += (6 + tracking*10) * u
    return total

# palette
NAVY=(10,26,48); TEAL=(13,74,80); DEEP=(7,42,52)
CREAM=(252,244,220); PAPER=(255,250,235); INK=(24,44,54)
GOLD=(255,196,64); GLOW=(255,224,130); MINT=(120,230,190)
GREEN=(26,120,82); GREEN2=(18,92,64); RED=(224,84,74)

# sky gradient
for yy in range(CH):
    t = yy / CH
    if t < 0.55:
        k = t/0.55
        col = tuple(int(NAVY[i]*(1-k)+TEAL[i]*k) for i in range(3))
    else:
        k = (t-0.55)/0.45
        col = tuple(int(TEAL[i]*(1-k)+DEEP[i]*k) for i in range(3))
    base = yy*CW*3
    row = bytes(col)*CW
    buf[base:base+CW*3] = row

# stars / fireflies (deterministic)
import random
rng = random.Random(49)
for _ in range(150):
    x, y = rng.uniform(0,1024), rng.uniform(0,430)
    r = rng.uniform(1.2,3.2)
    circle(x,y,r,(255,246,200),rng.uniform(0.25,0.9))
for _ in range(26):
    x, y = rng.uniform(20,1004), rng.uniform(300,470)
    circle(x,y,7,MINT,0.16); circle(x,y,2.6,(210,255,225),0.9)

# moon
circle(922,92,62,GLOW,0.16); circle(922,92,46,GLOW,0.20)
circle(922,92,34,(255,240,190))
circle(910,82,7,(240,220,165)); circle(934,102,5,(240,220,165)); circle(916,108,4,(240,220,165))

# distant hills + fairway
poly([(0,470),(180,400),(380,452),(560,398),(760,448),(1024,396),(1024,1024),(0,1024)],(14,80,74))
poly([(0,520),(240,462),(500,512),(780,458),(1024,506),(1024,1024),(0,1024)],GREEN2)
# winding fairway ribbon
for i in range(90):
    t=i/89
    x=90+850*t; y=512-58*math.sin(t*math.pi*1.15)+26*t
    ellipse(x,y,86,25,(38,150,96),0.85)
# green + flag (right, behind card top edge)
ellipse(838,470,120,34,(52,175,110))
line(838,470,838,382,5,(245,245,240))
poly([(838,382),(892,396),(838,412)],RED)
ellipse(838,472,13,5,(8,50,40))

# pine silhouettes
def pine(x,y,s,col):
    poly([(x,y-64*s),(x-24*s,y-8*s),(x+24*s,y-8*s)],col)
    poly([(x,y-88*s),(x-18*s,y-38*s),(x+18*s,y-38*s)],col)
    rect(x-3*s,y-10*s,6*s,14*s,col)
for (x,y,s) in [(52,486,1.15),(112,500,0.85),(700,486,0.95),(958,492,1.2),(640,498,0.7)]:
    pine(x,y,s,(9,58,58))

# ---- title ----
text("THE WISP OPEN", 512, 38, 66, CREAM, w=10, align='center', tracking=0.14)
line(300,124,474,124,4,GOLD); circle(512,124,7,GOLD); line(550,124,724,124,4,GOLD)
text("GOLF CARD", 512, 140, 36, GLOW, w=6, align='center', tracking=0.55)

# ---- wisp golfer (left of green, hovering over fairway) ----
wx, wy = 212, 362
for r,a in [(118,0.10),(92,0.13),(68,0.16)]:
    circle(wx,wy,r,GLOW,a)
# flame body: teardrop via stacked ellipses + tip
for i in range(46):
    t=i/45
    cy=wy+78-150*t
    rx=62*math.sin(math.pi*(0.18+0.72*t))**0.8*(1-0.55*t)
    ellipse(wx+14*math.sin(t*2.6),cy,max(rx,3),17,(255,214,110) if t<0.6 else (255,190,84))
ellipse(wx,wy+22,44,52,(255,236,170))
ellipse(wx,wy+40,28,34,(255,250,220))
# cheeks + eyes + smile
circle(wx-30,wy+16,9,(255,150,110),0.75); circle(wx+30,wy+16,9,(255,150,110),0.75)
ellipse(wx-17,wy-2,6.5,10,INK); ellipse(wx+17,wy-2,6.5,10,INK)
circle(wx-15,wy-6,2.4,(255,255,255)); circle(wx+19,wy-6,2.4,(255,255,255))
arc(wx,wy+10,15,0.25*math.pi,0.75*math.pi,5,INK)
# golf cap
arc(wx,wy-34,40,math.pi,2*math.pi,17,(20,110,96))
ellipse(wx+38,wy-36,30,9,(16,92,80))
circle(wx,wy-74,8,GOLD)
# arm + club to a glowing ball
line(wx+38,wy+30,wx+84,wy+58,11,(255,214,110))
line(wx+84,wy+58,wx+132,wy+108,6,(210,220,225))
ellipse(wx+140,wy+114,16,9,(200,210,215))
circle(wx+178,wy+118,24,GLOW,0.25); circle(wx+178,wy+118,12,(255,252,240))
# sparkles
for (sx,sy,s) in [(wx-105,wy-70,13),(wx+118,wy-96,10),(wx-88,wy+58,9)]:
    line(sx-s,sy,sx+s,sy,4.5,GLOW); line(sx,sy-s,sx,sy+s,4.5,GLOW)

# dotted ball-flight trail from the wisp's ball toward the flag
for i in range(13):
    t = i/12
    bx = 404 + 398*t
    by = 472 - 150*math.sin(t*math.pi) - 6*t
    circle(bx, by, 4.5-2*t, GLOW, 0.75)

text("MUYU", 600, 222, 64, (255,255,255), w=10, align='center', tracking=0.4)
text("BYTES ARE STROKES", 600, 306, 30, MINT, w=4.5, align='center', tracking=0.22)
text("FEWER IS BETTER", 600, 348, 30, MINT, w=4.5, align='center', tracking=0.22)

# ---- scorecard panel ----
px,py,pw,ph = 64,500,896,464
rrect(px+8,py+12,pw,ph,30,(4,24,32),0.45)
rrect(px,py,pw,ph,30,PAPER)
rrect(px,py,pw,66,30,(16,92,80))
rect(px,py+38,pw,28,(16,92,80))
text("HOLE", px+52, py+16, 34, CREAM, w=5.5, tracking=0.25)
text("PROBLEM SOLVED", px+210, py+16, 34, CREAM, w=5.5, tracking=0.18)
text("BYTES", px+pw-52, py+16, 34, GLOW, w=5.5, align='right', tracking=0.25)

rows=[(1,"FIRST LIGHT",12),(2,"ECHO POND",18),(3,"TINY ORCHARD",9),(4,"MOON LEDGER",24),
      (5,"VELVET STAIRS",15),(6,"GLASS HARBOR",21),(7,"EMBER CLOCK",11),(8,"WISP FINALE",17)]
ry=py+80
for idx,(hole,name,b) in enumerate(rows):
    if idx%2==0:
        rrect(px+24,ry-6,pw-48,38,12,(238,246,226))
    circle(px+72,ry+13,18,(16,92,80))
    text(str(hole),px+72,ry+2,23,(255,255,255),w=4,align='center')
    text(name,px+122,ry,29,INK,w=5,tracking=0.14)
    # dotted leader
    for dx in range(px+560,px+pw-170,26):
        circle(dx,ry+21,2.6,(170,185,165))
    text(str(b),px+pw-58,ry-2,34,(176,64,44),w=6.2,align='right')
    ry+=41

line(px+36,ry+4,px+pw-36,ry+4,4,(16,92,80))
text("8 HOLES SOLVED",px+52,ry+18,31,(16,92,80),w=5.2,tracking=0.15)
text("TOTAL 127 BYTES",px+pw-52,ry+14,38,(176,64,44),w=6.8,align='right',tracking=0.12)

# downsample 2x2 box via SWAR big-int averaging (error <=1 per channel)
out=bytearray(W*H*3)
_row=CW*3
_mask=int.from_bytes(b"\xfe\xfe\xfe\x00\x00\x00"*(CW//2),"little")
_mask2=int.from_bytes(b"\xfe"*(W*3),"little")
def _havg(row):
    x=int.from_bytes(row,"little")
    avg=((x&_mask)>>1)+(((x>>24)&_mask)>>1)
    b=avg.to_bytes(_row,"little")
    o=bytearray(W*3)
    o[0::3]=b[0::6]; o[1::3]=b[1::6]; o[2::3]=b[2::6]
    return bytes(o)
for y in range(H):
    r1=_havg(buf[(2*y)*_row:(2*y+1)*_row])
    r2=_havg(buf[(2*y+1)*_row:(2*y+2)*_row])
    a=int.from_bytes(r1,"little"); b=int.from_bytes(r2,"little")
    avg=((a&_mask2)>>1)+((b&_mask2)>>1)
    out[y*W*3:(y+1)*W*3]=avg.to_bytes(W*3,"little")

def chunk(tag,data):
    c=struct.pack(">I",len(data))+tag+data
    return c+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
raw=b"".join(b"\x00"+bytes(out[y*W*3:(y+1)*W*3]) for y in range(H))
png=(b"\x89PNG\r\n\x1a\n"
     +chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2,0,0,0))
     +chunk(b"IDAT",zlib.compress(raw,9))
     +chunk(b"IEND",b""))
import sys
if "--local" in sys.argv:
    dest=os.path.join(os.path.dirname(os.path.abspath(__file__)),"entry.png")
    open(dest,"wb").write(png)
else:
    dest="/output/entry.png"
    try:
        os.makedirs("/output",exist_ok=True)
        open(dest,"wb").write(png)
    except OSError:
        dest=os.path.join(os.path.dirname(os.path.abspath(__file__)),"entry.png")
        open(dest,"wb").write(png)
print(dest,len(png))
