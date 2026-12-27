"""Measure the picture change at the key tips projected by Blender, after accounting
for camera travel. All image sampling is read-only and used exclusively for QA.
The authoritative attack and release times are tested on every key by movement.py.
"""
import sys,os,json,math
from pathlib import Path
from collections import defaultdict,Counter
import av,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from encode import D,M,FILE
from timeline import select,relative
def level(img,x,y):
    return map_coordinates(img,[y,x],order=1,mode='nearest',output=np.float32)
def motion(a,b,item):
    w=item['width'];x,y=item['before'];px,py=item['static'];tx,ty=item['contact']
    drop=math.hypot(tx-px,ty-py)
    rx=min(72.,max(4.8,w*.338));ry=min(92.,max(5.8,w*.186,drop*1.11))
    U,V=np.meshgrid(np.linspace(-rx,rx,33,dtype=np.float32),np.linspace(-ry,ry,37,dtype=np.float32))
    rest=level(a,U+x,V+y)
    moved=level(b,U+px,V+py)
    e=abs(rest-moved)
    # A pressed key can expose the front of its neighbour. Permit the peak to move laterally.
    d=level(b,U+tx,V+ty)
    diff=abs(rest-d)
    return dict(distance=round(drop,3),mean=round(float(e.mean()),3),p98=round(float(np.percentile(e,98)),3),
        max=round(float(e.max()),2),registered=round(float(diff.mean()),3))
def samples(source):
    v=json.loads((D/'qa/tip_positions.json').read_text('utf8'))
    frames=set();timing=defaultdict(list)
    select_ids={int(i) for i in os.getenv('IDS','').split(',') if i}
    for t in v:
        if select_ids and t['shot'] not in select_ids:continue
        frames.update([t['start'],t['hit']])
        timing[t['hit']].append(t)
    def decode():
        if source:
            with av.open(str(source)) as fd:
                fd.streams.video[0].codec_context.thread_count=5
                for i,fr in enumerate(fd.decode(video=0),1):
                    if i not in frames:continue
                    assert not fr.is_corrupt
                    p=fr.planes[0]
                    image=np.frombuffer(p,dtype=np.uint8).reshape(-1,p.line_size)[:1080,:1920].copy()
                    yield i,image
        else:
            for i in sorted(frames):
                p=M/relative(select(i),i)
                if not p.exists():continue
                with Image.open(p) as im:
                    yield i,np.asarray(im.convert('L'))
    cache={};results=[]
    for f,Y in decode():
        for q in list(cache):
            if q<f-6:del cache[q]
        for item in timing[f]:
            anchor=item['start']
            if source:assert anchor in cache
            if anchor not in cache:continue
            v=motion(cache[anchor],Y,item)
            results.append({**item,**v})
        cache[f]=Y
    return results
def report():
    source=(D/os.getenv('MP4',FILE)).resolve() if os.getenv('RAW')!='1' else None
    data=samples(source)
    if not data:raise RuntimeError('No material')
    for g in ['k','t','p']:
        rows=[t for t in data if t['kind']==g]
        if not rows:continue
        print(g,len(rows),'traces','luma change [min, 5%, median]',np.percentile([t['mean'] for t in rows],[0,5,50]).round(2),
            'high-response',np.percentile([t['p98'] for t in rows],[0,5,50]).round(2),'travel in pixels',np.percentile([t['distance'] for t in rows],[0,50,100]).round(2),flush=True)
    quiet=[t for t in data if t['p98']<4. or t['max']<8.]
    print('Low-contrast cases:',len(quiet),[(t['shot'],t['note'],t['hit'],t['p98']) for t in quiet[:18]],flush=True)
    if source and not os.getenv('IDS'):
        assert len(data)==len(json.loads((D/'qa/tip_positions.json').read_text('utf8')))
        assert len({t['shot'] for t in data})==26
        assert len(quiet)<.035*len(data)
        assert all(any(t['p98']>10 and t['group']=='Pedal' for t in data if t['shot']==i) for i in {t['shot'] for t in data if t['kind'] in 'pt'})
    out=D/'qa'/os.getenv('TRACE_OUT','verified_tips.json' if source else 'raw_tips.json')
    out.write_text(json.dumps(dict(sample_count=len(data),per_shot=dict(Counter(t['shot'] for t in data)),low_contrast=quiet,measurements=data),ensure_ascii=False,indent=1),'utf8')
    print('Measured',len(data),'decoded key attacks' if source else 'source-frame key attacks',flush=True)
if __name__=='__main__':report()
