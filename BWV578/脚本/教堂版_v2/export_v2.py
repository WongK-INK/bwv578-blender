"""H.264 / AAC export with composition, cadence, audio identity and video fidelity checks."""
import json,sys,os,wave,math
from pathlib import Path
import av
import numpy as np
from scipy import signal
from PIL import Image
D=Path(__file__).resolve().parent
from meter import read,report,db,loudness,true_peak
import encode
encode.TAGS['title']='巴赫《g 小调小赋格》BWV 578 · 教堂版 V2'
encode.TAGS['description']='巴赫 BWV 578。依据 1891 年巴赫全集第 38 卷第 117 页。GrandOrgue Demo V1 录音经八度移调、组合音栓、混响、淡出及动画同步处理。原始音管由 Lars Palo 录制。采样许可 CC BY-SA 2.5 SE。'
encode.TAGS['comment']+=' Score: Bach-Gesellschaft, vol.38 (1891), p.117. Registration includes octave-transposed pedal and manual stops. 3 camera positions.'
src=Path(os.getenv('BWV_MEDIA',str(D)))
folder=D/os.getenv('FOLDER','complete')
root=Path(os.environ.get('BWV_ROOT',str(D.parents[1])))
old=root/'脚本/教堂版/BWV578.wav'
track=src/'BWV578_v2.wav'
def measure(path,match=True):
    import math
    with av.open(str(path)) as file:
        audio=np.concatenate([f.to_ndarray().reshape(2,-1).T for f in file.decode(audio=0)],axis=0)[:480000].astype(float)
    original=read(track)
    assert original.shape==audio.shape
    offset=np.argmax(signal.correlate(original.mean(1),audio.mean(1),method='fft',mode='full'))-len(audio)+1
    similarity=np.corrcoef(original.ravel(),audio.ravel())[0,1]
    assert abs(offset)<=1 and similarity>.985,(offset,similarity)
    stats=report(audio);old_stats=report(read(old))
    assert stats['true_peak']<-.65,stats
    energy=stats['by_band']['(35, 180)'][0]-old_stats['by_band']['(35, 180)'][0]+old_stats['integrated']-stats['integrated']
    assert energy>3.2
    print('Sound | offset samples',offset,'corr',round(float(similarity),6),'Low end delta dB matched LUFS',round(energy,2),'peak',stats['true_peak'],'LUFS',stats['integrated'],flush=True)
    mean=[];delta=[];mae=[];p99=[];p10=[]
    prev=None;scene_samples=[1,12,42,70,101,135,139,143,148,156,157,172,190,219,220,246,270,300]
    with av.open(str(path)) as file:
        v=file.streams.video[0]
        assert (v.width,v.height)==(1920,1080) and v.average_rate==30
        for f,fr in enumerate(file.decode(video=0),1):
            y=fr.reformat(width=320,height=180,format='gray').to_ndarray().astype('float32')
            mean.append(float(y.mean()));p10.append(float(np.percentile(y,10)));p99.append(float(np.percentile(y,99)))
            assert 12<mean[-1]<195 and np.std(y)>7,(f,mean[-1])
            if prev is not None:delta.append((f,float(np.abs(y-prev).mean())))
            prev=y
            if match and f in scene_samples:
                rgb=fr.to_ndarray(format='rgb24')
                with Image.open(folder/('B_%04d.png'%f)) as im:
                    v=np.abs(rgb.astype('int16')-np.asarray(im.convert('RGB'))).mean()
                    assert v<5,(f,v)
                    mae.append([f,round(float(v),3)])
    assert f==300
    cuts=[f for f,m in delta if m>18]
    assert cuts==[220],cuts
    # Still hands of the clock: gentle optical movement should not introduce large jumps or flicker.
    sections=[]
    for a,b in [(1,139),(140,156),(157,219),(220,300)]:
        pairs=[m for f,m in delta if a<f<=b]
        summary=dict(frames=[a,b],mean_luma=round(float(np.mean(mean[a-1:b])),2),p10=round(float(np.mean(p10[a-1:b])),1),p99=round(float(np.mean(p99[a-1:b])),1),
                     mean_change=round(float(np.mean(pairs)),3),max_change=round(max(pairs),3))
        sections.append(summary)
        print('Scene',summary,flush=True)
        if a==1:assert max(pairs)<7
        if a>=157:assert max(pairs)<3 and np.mean(pairs)>.006
    assert np.min(mean[219:])>30
    assert 22<np.median(mean[156:219])<140
    assert max(mean[139:156])<max(mean[:139])+5
    assert len({round(v,5) for v in mean[160:219]})>18
    assert len({round(v,5) for v in mean[225:294]})>20
    audit=dict(samples_offset=int(offset),correlation=round(float(similarity),6),matched_low_gain_db=round(energy,2),audio=stats,original_audio=old_stats,cuts=cuts,scenes=sections,frame_mae=mae)
    (D/'audit_v2.json').write_text(json.dumps(audit,indent=2))
    print('PASS | 1 dissolve, 1 cut, no blank frames, 10.000 s, stereo audio, 3 shots.',flush=True)
if __name__=='__main__':
    path=D/os.getenv('MP4','BWV578_10秒预览_v2.mp4')
    if not path.exists():
        imgs=[folder/('B_%04d.png'%f) for f in range(1,301)]
        assert all(p.is_file() and p.stat().st_size>90000 for p in imgs)
        encode.encode(imgs,encode.load_pcm(track),path,(1920,1080))
    encode.verify(path,(1920,1080))
    measure(path)
