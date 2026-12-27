"""Independent screen-space checks of actual key movements in the encoded film.
Excludes occluded/dissolved shots, edge cuts and key releases too close for a rest frame.
The Blender check in validate_model.py separately proves all 1798 fractional-frame attacks.
"""
from pathlib import Path
from collections import defaultdict,Counter
import json,math,sys
import av
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from timeline import D,load,shots,raw_frame,lens,FPS,TOTAL
def table():
    guide=load('framing.json');targets=defaultdict(list)
    events=load('registration.json')
    last={}
    for a,b,n,k in events:
        fa=1+a*FPS
        rest=math.floor(fa-(1.06 if k=='Pedal' else .87)+.00001)
        hit=math.ceil(fa-.00001)
        prev=last.get((n,k),-10)
        last[n,k]=b*FPS+1
        if rest<=prev+.79 or not (raw_frame(rest) and raw_frame(hit)):continue
        s=next(z for z in shots if z['start']<=hit<=z['end'])
        if rest<s['start'] or (k=='Pedal' and s['short']!='Console'):continue
        coord=guide[s['short']]['points'][k+'_'+str(n)]
        l=lens[s['short']+str(s['i'])]
        ratio=l[hit-s['first']]/l[-1]
        to_old=l[rest-s['first']]/l[hit-s['first']]
        # Use the projected tip in the real camera, and cancel the calibrated change in focal length.
        px=959.5+(coord[0]-.5)*1920*ratio
        py=539.5-(coord[1]-.5)*1080*ratio
        distance=math.dist(s['at'],s['eye'])
        w=(.064 if k=='Pedal' else .0235)*1920*l[hit-s['first']]/(distance*36)
        targets[hit].append((rest,s['i'],k,n,px,py,w,to_old))
    return targets
def check(before,frame,target):
    rest,i,k,n,px,py,w,ratio=target
    rx=max(5.,w*.49);ry=max(8.,w*.49)
    xx=np.arange(round(px-rx),round(px+rx+1)).astype('float32')
    yy=np.arange(round(py-ry),round(py+ry+1)).astype('float32')
    X,Y=np.meshgrid(xx,yy)
    matched=map_coordinates(before,[(Y-539.5)*ratio+539.5,(X-959.5)*ratio+959.5],
            order=1,mode='nearest',output=np.float32)
    patch=frame[round(py-ry):round(py+ry+1),round(px-rx):round(px+rx+1)]
    d=np.abs(patch.astype('float32')-matched)
    return (round(float(d.mean()),3),round(float(np.percentile(d,96)),2),round(float(np.max(d)),2))
def measure(path=None):
    targets=table()
    use=set(targets)|{x[0] for row in targets.values() for x in row}
    def sequence():
        if path is None:
            for f in sorted(use):
                p=D/'manuals'/('K_%04d.png'%f)
                if p.exists():
                    with Image.open(p) as im:yield f,np.asarray(im.convert('L'))
        else:
            with av.open(str(path)) as media:
                media.streams.video[0].codec_context.thread_count=5
                for f,frame in enumerate(media.decode(video=0),1):
                    if f not in use:continue
                    p=frame.planes[0]
                    y=np.frombuffer(p,dtype=np.uint8).reshape(-1,p.line_size)[:1080,:1920].copy()
                    yield f,y
    cache={};rows=[]
    for f,y in sequence():
        cache[f]=y
        for t in targets.get(f,()):
            rest,i,key,n,x0,y0,w,ratio=t
            if rest not in cache:
                if path is None:continue
                raise ValueError((rest,f))
            values=check(cache[rest],y,t)
            rows.append([i,f,key,n,rest,int(x0),int(y0),*values])
        for q in list(cache):
            if q<f-4:del cache[q]
    if path is not None:assert len(rows)==sum(map(len,targets.values()))
    stats=Counter(a[0] for a in rows)
    for i in stats:
        sub=[r for r in rows if r[0]==i]
        print(i,len(sub),'median local change',round(float(np.median([x[7] for x in sub])),2),'weakest',min(sub,key=lambda x:x[8]))
    weak=[x for x in rows if x[8]<4 or x[9]<10]
    print(len(rows),'performed checks',sum(map(len,targets.values())),'possible. Low contrast examples:',len(weak),weak[:20])
    if path is not None:
        (D/'checked_motion.json').write_text(json.dumps(dict(count=len(rows),per_shot=stats,review=weak,measurements=rows),indent=1),encoding='utf8')
if __name__=='__main__':measure(Path(sys.argv[1]) if len(sys.argv)>1 else None)
