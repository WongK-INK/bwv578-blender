"""Confirm the original, full-size PNGs and the exact shaped fades against the Blender edit."""
import os,sys,json,numpy as np
from PIL import Image
from timeline import *
from encode import M,VSE
def rgb(p):
    with Image.open(p) as im:
        assert im.mode=='RGB' and im.size==(1920,1080)
        return np.array(im,dtype=np.float32)
def main():
    probe=os.getenv('PROBE')
    numbers=list(map(int,probe.split(','))) if probe else [f for f in range(1,TOTAL+1) if raw_frame(f)==None]
    stats=[]
    for f in numbers:
        slots=active(f)
        p=VSE/f'B_{f:04d}.png'
        actual=rgb(p)
        p1=M/relative(slots[0],f)
        l0=rgb(p1)
        alpha=opacity(slots[-1],f)
        if len(slots)==2:
            l1=rgb(M/relative(slots[-1],f))
            want=l0*(1.-alpha)+l1*alpha
        else:want=l0*alpha
        delta=abs(actual-want)
        item=dict(frame=f,contributions=[s['i'] for s in slots],alpha=round(alpha,6),
            mean=round(float(delta.mean()),5),peak=round(float(delta.max()),4),luma=round(float(actual.mean()),4))
        stats.append(item)
        if probe or len(stats)%40==0:print('VSE',item,flush=True)
        if raw_frame(f):assert item['peak']<=1.
    assert probe or len(stats)==281
    path=D/'qa'/('vse_raw.json' if probe else 'dissolves.json')
    path.write_text(json.dumps(stats,indent=1),'utf8')
    max_mae=max(i['mean'] for i in stats);max_pixel=max(i['peak'] for i in stats)
    print('TRANSITIONS',len(stats),'max mean error',max_mae,'max pixel error',max_pixel,flush=True)
    assert max_mae<.86 and max_pixel<2.7
if __name__=='__main__':main()
