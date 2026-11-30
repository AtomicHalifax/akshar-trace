# ponytail: heuristic stroke order (smooth chaining + top-left first, headline last); hand-tune P in strokes.py if a teacher disagrees
import json, math, numpy as np
from skel import skel, branches
from strokes import rs
from PIL import Image, ImageDraw
GU=['ઇ','ઈ','ઉ','ઊ','ઋ','એ','ઐ','ઓ','ઔ','ઘ','ઙ','ચ','છ','જ','ઝ','ઞ','ટ','ઠ','ડ','ઢ','ણ','ત','થ','દ','ધ','ન','પ','ફ','બ','ભ','ય','ર','લ','વ','શ','ષ','સ','હ','ળ','ક્ષ','જ્ઞ']
LS={'en':'ABCDEFGHIJKLMNOPQRSTUVWXYZ','gx':GU,'hi':'अआकगम','ta':'அஆகமப','bn':'অআকগম','kn':'ಅಆಕಗಮ'}
def ang(v):return math.atan2(v[1],v[0])
def chain(br):
    deg={}
    for b in br:
        for e in (tuple(b[0]),tuple(b[-1])):deg[e]=deg.get(e,0)+1
    br=[b for b in br if not(len(b)<34 and (deg[tuple(b[0])]==1 or deg[tuple(b[-1])]==1))]  # drop serif spurs
    deg={}
    for b in br:
        for e in (tuple(b[0]),tuple(b[-1])):deg[e]=deg.get(e,0)+1
    near=lambda a,b:abs(a[0]-b[0])<=3 and abs(a[1]-b[1])<=3
    used=[False]*len(br);out=[]
    while not all(used):
        cand=[i for i in range(len(br)) if not used[i]]
        def startkey(i):
            b=br[i];ends=[(b,deg[tuple(b[0])]==1),(b[::-1],deg[tuple(b[-1])]==1)]
            return min((0 if e else 1, s[0][0]*.6+s[0][1]) for s,e in ends)
        i=min(cand,key=startkey);b=br[i]
        if (deg[tuple(b[-1])]==1 and deg[tuple(b[0])]!=1) or (deg[tuple(b[0])]!=1 and deg[tuple(b[-1])]!=1 and b[-1][0]*.6+b[-1][1]<b[0][0]*.6+b[0][1]):b=b[::-1]
        used[i]=True;s=list(b)
        while True:
            e=s[-1];d=np.subtract(s[-1],s[-8]);best=None
            for j in range(len(br)):
                if used[j]:continue
                for q in (br[j],br[j][::-1]):
                    if near(q[0],e):
                        t=abs((ang(np.subtract(q[min(7,len(q)-1)],q[0]))-ang(d)+math.pi)%(2*math.pi)-math.pi)
                        if t<2.4 and (best is None or t<best[0]):best=(t,j,q)
            if not best:break
            used[best[1]]=True;s+=list(best[2][1:])
        out.append(s)
    return out
res={};tiles=[]
for lg,chs in LS.items():
    for ch in chs:
        m,sk=skel(ch);br=[[(x,y) for x,y in b] for b in branches(sk)]
        uniq=[]
        for b in br:
            if not any(b[0]==u[-1] and b[-1]==u[0] and abs(len(b)-len(u))<3 for u in uniq):uniq.append(b)
        S=[rs(s) for s in chain(uniq) if len(s)>22]
        if not S:  # ponytail: closed loop (O) has no branch nodes; order by angle from top, counter-clockwise
            ys,xs=np.nonzero(sk);cx,cy=xs.mean(),ys.mean();o=np.argsort(-np.arctan2(xs-cx,-(ys-cy)));S=[rs(list(zip(xs[o],ys[o])))]
        a=np.vstack(S);top=a[:,1].min()
        head=lambda s:(np.ptp(s[:,0])>3*max(np.ptp(s[:,1]),1)) and s[:,1].mean()<top+25 and lg in('hi','bn') or lg=='en' and False
        S.sort(key=lambda s:(head(s),s[0][0]*.6+s[0][1]))
        lo,hi=a.min(0),a.max(0);sc=0.74*320/max(hi-lo);c=(lo+hi)/2
        res[ch]=[[[round(float(v),1) for v in (p-c)*sc+160] for p in s] for s in S]
        im=Image.new('RGB',(320,320),'white');d=ImageDraw.Draw(im);cols=[(220,0,0),(0,140,0),(0,0,220),(180,0,180),(0,150,150)]
        for k,s in enumerate(res[ch]):
            d.line([tuple(p) for p in s],fill=cols[k%5],width=4);p=s[0];d.ellipse([p[0]-6,p[1]-6,p[0]+6,p[1]+6],fill=cols[k%5]);d.text((p[0]+8,p[1]-14),str(k+1),fill=cols[k%5])
        tiles.append(im)
R=(len(tiles)+9)//10;W=Image.new('RGB',(320*10,320*R),'white')
for i,t in enumerate(tiles):W.paste(t,((i%10)*320,(i//10)*320))
W.resize((1600,160*R)).save('auto.png')
g=json.load(open('gu.json'));g.update(res);json.dump(g,open('all.json','w'),separators=(',',':'))
print({k:len(v) for k,v in res.items()})
