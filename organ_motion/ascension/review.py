"""Read-only contact sheets and continuity diagnostics, never used as video inputs."""
from PIL import Image,ImageDraw
from timeline import *
import numpy as np
import os,sys,json,statistics,math
from pathlib import Path
def preview(s,f,stage):
    file=(D/'tests'/'decoded'/('f%04d.png'%f)) if stage=='film' else (D/relative(s,f))
    if not file.exists():return None
    try:
        with Image.open(file) as im:
            return im.convert('RGB')
    except (OSError,ValueError):return None
def sheet(tag,ids,points,cols,width,stage='raw'):
    inputs=[]
    for i in ids:
        s=shots[i-1]
        for t in points:
            a=s['start'];b=s['end'] if s['i']!=40 or stage=='film' else CLOSE
            inputs.append((s,int(a+(b-a)*t)))
    nh=round(width*9/16)
    page=Image.new('RGB',(cols*width,math.ceil(len(inputs)/cols)*(nh+3)),(18,16,16))
    pen=ImageDraw.Draw(page);ok=0
    for i,(s,f) in enumerate(inputs):
        im=preview(s,f,stage);x=i%cols*width;y=i//cols*(nh+3)
        if not im:continue
        im.thumbnail((width,nh),Image.Resampling.LANCZOS);page.paste(im,(x,y))
        pen.text((x+7,y+5),'S%02d   %s'%(s['i'],fmt((f-1)/30)),fill='white',stroke_width=1,stroke_fill='black')
        ok+=1
    page.save(D/'qa'/(tag+'.jpg'),subsampling=0,quality=94)
    print('Review',tag,'images present',ok,'/',len(inputs))
def inspect(i):
    s=shots[i-1];prev=None;gaps=[];rows=[];before=None;time=[]
    for f in range(s['first'],s['last']+1):
        p=D/relative(s,f)
        if not p.is_file():gaps.append(f);continue
        assert dimensions(p)==(1920,1080,8,2),p
        with Image.open(p) as im:
            im=im.resize((192,108),Image.Resampling.BOX).convert('L')
            y=np.asarray(im,dtype=np.float32)
        mu=float(y.mean());sd=float(y.std());pct=np.percentile(y,[1,5,95,99,99.9]).round(2).tolist()
        diff=float(abs(y-prev).mean()) if prev is not None else 0.
        tm=p.stat().st_mtime
        rows.append(dict(frame=f,mean=round(mu,3),std=round(sd,2),pct=pct,delta=round(diff,4)))
        if before and tm>before:time.append(tm-before)
        prev=y;before=tm
    assert not gaps,gaps[:5]
    assert len(rows)==s['last']-s['first']+1
    values=[r['mean'] for r in rows]
    diffs=[r['delta'] for r in rows[1:]]
    peaks=sorted(rows,key=lambda q:-q['delta'])[:4]
    hdr=dict(shot=i,frames=len(rows),mean=np.percentile(values,[0,50,100]).round(2).tolist(),
        change=np.percentile(diffs,[0,5,50,95,100]).round(4).tolist(),peaks=[p['frame'] for p in peaks],
        per_frame=round(statistics.median(time),3) if time else 0.)
    print(hdr,flush=True)
    assert min(values)>10 and max(values)<174
    assert i==40 or min(diffs)>.009
    assert max(diffs)<18
    (D/'qa'/('take_%02d.json'%i)).write_text(json.dumps(dict(info=hdr,samples=rows),indent=1),'utf8')
if __name__=='__main__':
    ids=list(map(int,sys.argv[1].split(',')))
    name=sys.argv[2] if len(sys.argv)>2 else 'review'
    stage=os.getenv('STAGE','raw')
    points=list(map(float,os.getenv('POINTS','0,.5,1').split(',')))
    sheet(name,ids,points,int(os.getenv('COLS',len(points))),int(os.getenv('WIDTH','418')),stage)
    if os.getenv('STATS'): 
        for i in ids:inspect(i)
