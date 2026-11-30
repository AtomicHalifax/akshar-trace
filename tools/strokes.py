import json, numpy as np
br=json.load(open('br.json'))
P={ # letter: list of strokes; each stroke = list of branch ids, 'r' suffix = reversed
'અ':[['4','5','6r'],['0'],['1r','2']],
'આ':[['3r','7','6r'],['2r'],['4r','1r'],['0']],
'ક':[['1r','2','4'],['3r','2','0']],
'ખ':[['0'],['3r'],['1r','2']],
'ગ':[['1r'],['0']],
'મ':[['2r','0','3'],['4r','1']]}
def rs(p,step=4):
    p=np.array(p,float); k=5
    if len(p)>k: p=np.vstack([p[:1],np.array([p[max(0,i-k):i+k+1].mean(0) for i in range(1,len(p)-1)]),p[-1:]])
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.arange(0,d[-1],step)
    return np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
out={}
for ch,ss in P.items():
    S=[]
    for s in ss:
        pts=[]
        for b in s:
            q=br[ch][int(b.rstrip('r'))]; q=q[::-1] if b.endswith('r') else q
            pts+=q if not pts else q[1:]
        S.append(rs(pts))
    a=np.vstack(S); lo,hi=a.min(0),a.max(0); sc=0.74*320/max(hi-lo); c=(lo+hi)/2
    out[ch]=[[[round(float(v),1) for v in (p-c)*sc+160] for p in s] for s in S]
json.dump(out,open('gu.json','w'),separators=(',',':'))
from PIL import Image,ImageDraw
W=Image.new('RGB',(960,640),'white');d=ImageDraw.Draw(W);cols=[(220,0,0),(0,140,0),(0,0,220),(180,0,180)]
for i,(ch,S) in enumerate(out.items()):
    ox,oy=(i%3)*320,(i//3)*320
    for k,s in enumerate(S):
        s=[(x+ox,y+oy) for x,y in s];d.line(s,fill=cols[k],width=4);d.ellipse([s[0][0]-6,s[0][1]-6,s[0][0]+6,s[0][1]+6],fill=cols[k]);d.text((s[0][0]+8,s[0][1]-14),str(k+1),fill=cols[k])
        e=s[-1];d.rectangle([e[0]-4,e[1]-4,e[0]+4,e[1]+4],outline=cols[k])
W.save('gu.png');import os;print(os.path.getsize('gu.json'))
