"""Cross-check the pitches against the engraved noteheads in BGA, vol. 38.
Extract likely heads from ink only, independently of manual entry. All pitch names are diatonic here.
"""
from pathlib import Path
from PIL import Image
import numpy as np
from scipy import ndimage as nd
from scipy import signal
import json
D=Path(__file__).resolve().parent/'inspect'
staves=np.load(D/'staves.npy')
letters='cdefgab'
def pitch(n,clef):
    a=(38 if clef=='G' else 26)-n
    return letters[a%7]+str(a//7)
def heads(si):
    pg=si//10-1;system=si%10-1
    rows=staves[pg,system]
    rows=rows-rows[0,0]+80
    a=np.asarray(Image.open(D/f's{si}.png').convert('L')).astype('float32')
    a=1.-a/255.
    n=max(210 if si!=11 else 245,0)
    # True bar lines pass continuously through the three staves in this edition.
    bars=signal.find_peaks(np.mean(a[83:rows[2,-1]-3],axis=0),distance=125,height=.70)[0].tolist()
    bars=[b for b in bars if b>n+80]
    if not bars or bars[-1]<1880:bars.append(a.shape[1]-5)
    # Use the shape of the engraved filled and unfilled note head, excluding the stems.
    y,x=np.mgrid[-12:13,-14:15]
    Y=y+.34*x
    z=(x/10.2)**2+(Y/8.4)**2
    blob=(z<=.82).astype('float32')
    hole=(z<.24).astype('float32')
    flank=((z>1.46)&(z<2.3)&(np.abs(x)<8)).astype('float32')
    avg=lambda mask:signal.fftconvolve(a,mask/mask.sum(),mode='same')
    mid=avg(blob); around=avg(flank)
    extra=avg(((abs(x)>=12)&(abs(y)<4)).astype('float32'))
    head=mid-.33*around-.45*extra; heads=[]
    for ty,staff in enumerate(rows):
        step=(staff[-1]-staff[0])/8
        mx=nd.maximum_filter(head,size=(13,17))
        yy,xx=np.nonzero((mx==head)&(head>.665)&(mid>.822))
        for cy,cx in zip(yy,xx):
            if cx<n:continue
            pos=round((cy-staff[0])/step)
            if pos< -7 or pos>15 or abs((cy-staff[0])/step-pos)>.451:continue
            k=sum(cx>b for b in bars)
            heads.append(dict(st=ty,x=int(cx),y=int(cy),pos=pos,score=round(float(head[cy,cx]),2),bar=int(k)))
    return sorted(heads,key=lambda p:p['x']),bars
def clef(i,t,x):
    if t==0:return 'G'
    if t==2:return 'F'
    if i==21 and x>1157 or i==22 and x<1740 or i==53 and 917<x<1500 or i==54 and x<1660:return 'G'
    return 'F'
if __name__=='__main__':
    found={}
    for pg in range(1,6):
        for l in range(1,6):
            i=pg*10+l
            h,b=heads(i)
            print(i,b,len(h))
            found[i]=dict(notes=h,lines=b)
    (D/'heads.json').write_text(json.dumps(found))

