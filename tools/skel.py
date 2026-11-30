import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from skimage.morphology import skeletonize
F = ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSerif.ttf', 260)
S = 320
LET = 'અઆકખગમ'

FS = ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSans.ttf', 260)
def skel(ch):
    F_=FS if ch.isascii() else F
    im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im)
    b = d.textbbox((0, 0), ch, font=F_)
    d.text(((S - (b[2]-b[0]))/2 - b[0], (S - (b[3]-b[1]))/2 - b[1]), ch, font=F_, fill=255)
    m = np.array(im) > 128
    from scipy.ndimage import binary_dilation, binary_closing
    m = binary_closing(binary_dilation(m, iterations=3), iterations=3)  # monoline-ish
    return m, skeletonize(m)

def branches(sk):
    pts = set(zip(*np.nonzero(sk)))
    nb = lambda p: [(p[0]+a, p[1]+b) for a in (-1,0,1) for b in (-1,0,1) if (a or b) and (p[0]+a, p[1]+b) in pts]
    nodes = {p for p in pts if len(nb(p)) != 2}
    seen = set(); out = []
    for n in nodes:
        for q in nb(n):
            if (n, q) in seen: continue
            path = [n, q]; prev, cur = n, q
            while cur not in nodes:
                nx = [r for r in nb(cur) if r != prev and r not in path[-3:]]
                if not nx: break
                prev, cur = cur, nx[0]; path.append(cur)
            seen.add((path[-1], path[-2])); seen.add((n, q))
            if len(path) > 6: out.append(path)
    # loops with no nodes
    return out

if __name__ == '__main__':
    res = {}
    tiles = []
    for ch in LET:
        m, sk = skel(ch); br = branches(sk)
        # dedupe reversed
        uniq = []
        for b in br:
            if not any(b[0] == u[-1] and b[-1] == u[0] and abs(len(b)-len(u)) < 3 for u in uniq): uniq.append(b)
        res[ch] = [[(int(x), int(y)) for y, x in b] for b in uniq]
        im = Image.new('RGB', (S, S), 'white'); d = ImageDraw.Draw(im)
        im.paste(Image.fromarray((m*60+180).astype('uint8')).convert('RGB'))
        for g in range(0, S, 40): d.line([(g,0),(g,S)], fill=(220,220,255)); d.line([(0,g),(S,g)], fill=(220,220,255))
        cols = [(230,0,0),(0,150,0),(0,0,230),(200,0,200),(0,160,160),(200,120,0),(120,0,0),(0,90,0),(90,90,90),(0,0,120)]
        for i, b in enumerate(res[ch]):
            c = cols[i % len(cols)]; d.line(b, fill=c, width=3)
            mx, my = b[len(b)//2]; d.text((mx+3, my-12), str(i), fill=c, font=ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSans.ttf', 18))
            d.ellipse([b[0][0]-4, b[0][1]-4, b[0][0]+4, b[0][1]+4], outline=c)
        tiles.append(im)
    W = Image.new('RGB', (S*3, S*2), 'white')
    for i, t in enumerate(tiles): W.paste(t, ((i % 3)*S, (i//3)*S))
    W.save('br.png'); json.dump(res, open('br.json', 'w'))
    for ch in LET: print(ch, [(i, len(b), b[0], b[-1]) for i, b in enumerate(res[ch])])
