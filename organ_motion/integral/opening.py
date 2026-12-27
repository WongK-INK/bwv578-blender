"""First 36 seconds, encoded identically to the feature and independently decoded.
The last 0.6 s of this short screening file only has a listening fade.
"""
import os,sys,math,json
from pathlib import Path
from encode import *
from scipy.signal import correlate
from meter import true_peak
def verify_opening(out,master):
    image_ref=np.load(out.with_name('video_reference.npy'),mmap_mode='r')
    residual=[];deltas=[];audio=[];counter=0;cursor=0;before=None
    with av.open(str(out)) as c:
        assert c.streams.video[0].frames==1080 and c.streams.video[0].average_rate==30
        assert abs(c.duration/av.time_base-36)<.001
        for f in c.decode():
            assert not f.is_corrupt
            if isinstance(f,av.AudioFrame):
                assert abs(f.time-cursor/RATE)<1/RATE
                audio.append(f.to_ndarray().reshape(2,-1))
                cursor+=f.samples
            else:
                assert abs(f.time-counter/FPS)<1.e-6
                y=signature(f).astype('float32')
                residual.append(float(np.abs(y-image_ref[counter]).mean()))
                assert 30<y.mean()<150 and y.std()>15
                if before is not None:deltas.append((counter+1,float(np.abs(y-before).mean())))
                before=y;counter+=1
    assert counter==1080 and max(residual)<2.5
    assert [i for i,y in deltas if y>16]==[539]
    assert max(y for i,y in deltas if i<539)<7
    assert max(y for i,y in deltas if 540<=i<839)<7
    assert max(y for i,y in deltas if i>=857)<7
    raw=np.concatenate(audio,axis=1)[:,:master.shape[1]]
    assert raw.shape==master.shape
    offset=int(np.argmax(correlate(raw.mean(0),master.mean(0),'full',method='fft'))-raw.shape[1]+1)
    assert abs(offset)<=1
    corr=float(np.corrcoef(raw.ravel(),master.ravel())[0,1])
    assert corr>.99
    stats=dict(frames=counter,peak_db=true_peak(raw.T),bytes=out.stat().st_size,
               worst_mae=max(residual),cuts=[539],offset=offset,similarity=corr)
    print('OPENING PASS',stats,flush=True)
    out.with_suffix('.json').write_text(json.dumps(stats,indent=2))
if __name__=='__main__':
    output=D/'tests'/'opening'/'BWV578_开场36秒.mp4'
    TAGS['title']='巴赫《g 小调小赋格》BWV 578 · 开场 36 秒'
    TAGS['description']+=' 开场三个镜头。试听片段末尾淡出。'
    master=pcm()[:,:36*RATE].copy()
    dur=round(.6*RATE)
    master[:,-dur:]*=np.linspace(1,0,dur)[None,:]**1.65
    if not output.exists():
        files=[source(f) for f in range(1,1081)]
        assert all(dimensions(p)==(1920,1080,8,2) for p in files)
        encode(files,master,output)
    verify_opening(output,master)
