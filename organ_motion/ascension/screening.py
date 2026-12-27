"""A short sync screening of the entry of the pedals, or a segment of the release."""
import os,sys,math,json
from pathlib import Path
from encode import *
from timeline import select,fn
from scipy.signal import correlate
folder=D/os.getenv('CACHE','screening')
folder.mkdir(exist_ok=True)
first=int(os.getenv('FIRST',1716));last=int(os.getenv('LAST',2184))
assert 1<=first<last<=TOTAL
dest=folder/os.getenv('NAME','BWV578_脚键与琴台_运镜预览.mp4')
paths=[folder/fn(select(f),f) if not os.getenv('MASTER') else source(f) for f in range(first,last+1)]
assert all(p.is_file() for p in paths)
audio=pcm()[:,(first-1)*SAMPLES:last*SAMPLES].copy()
n0=round(.074*RATE)
n1=round(.35*RATE)
if first>1:audio[:,:n0]*=np.linspace(0,1,n0)[None,:]**1.5
if last<TOTAL:audio[:,-n1:]*=np.linspace(1,0,n1)[None,:]**1.5
local=dest.with_suffix('.npy')
if not dest.exists():
    assert dest.parent!=D
    encode(paths,audio,dest,True)
    dest.with_name('video_reference.npy').replace(local)
refs=np.load(local if local.exists() else dest.with_name('video_reference.npy'),mmap_mode='r')
before=None;changes=[];err=[];sounds=[]
with av.open(str(dest)) as stream:
    n=0
    for frame in stream.decode():
        assert not frame.is_corrupt
        if isinstance(frame,av.AudioFrame):
            sounds.append(frame.to_ndarray().reshape(2,-1))
        else:
            assert abs(frame.time-n/FPS)<1.e-6
            img=signature(frame).astype('float32')
            err.append(float(np.mean(abs(img-refs[n]))))
            if before is not None:changes.append((first+n,float(abs(img-before).mean())))
            before=img;n+=1
assert n==len(paths) and max(err)<2.5
raw=np.concatenate(sounds,axis=1)[:,:audio.shape[1]]
offset=int(np.argmax(correlate(raw.mean(0),audio.mean(0),'full',method='fft'))-raw.shape[1]+1)
corr=float(np.corrcoef(raw.ravel(),audio.ravel())[0,1])
assert abs(offset)<=1 and corr>.99
stats=dict(frames=n,seconds=n/FPS,mean=float(np.mean([v for f,v in changes])),largest=sorted(changes,key=lambda x:-x[1])[:6],worst_mae=max(err),correlation=corr,sample_offset=offset,bytes=dest.stat().st_size)
print('SCREENED',stats)
dest.with_suffix('.json').write_text(json.dumps(stats,indent=1))
