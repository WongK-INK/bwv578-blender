"""Post-export QA for the entire picture and sound. Use a fresh process after encoding."""
from pathlib import Path
import numpy as np
from scipy import signal
from PIL import Image
import sys,av,os,json,math,struct
from meter import db,rms,report
from timeline import shots,TOTAL,FPS,DURATION,TRACK,active,opacity,CLOSE,check_timeline
from encode import D,M,RATE,SAMPLES,FILE,faststart,pcm,source,signature,TAGS
N=TOTAL*SAMPLES
def verify_audio(path):
    with av.open(str(path)) as fd:
        a=fd.streams.audio[0]
        assert a.codec_context.name=='aac' and a.start_time==0
        assert a.codec_context.sample_rate==RATE and a.codec_context.channels==2
        assert abs(float(a.duration*a.time_base)-DURATION)<.001
        orig=pcm().T
        encoded=np.zeros((N,2),np.float32)
        samples=0
        for f in fd.decode(audio=0):
            assert not f.is_corrupt and f.sample_rate==RATE and len(f.layout.channels)==2
            assert abs(float(f.time)-samples/RATE)<1/RATE
            x=f.to_ndarray().reshape(2,-1).T if f.format.is_planar else f.to_ndarray().reshape(-1,2)
            count=min(f.samples,N-samples)
            if count>0:encoded[samples:samples+count]=x[:count]
            samples+=f.samples
        assert N<=samples<N+1024
        br=int(a.codec_context.bit_rate or 0)
    assert np.max(abs(encoded))<.99 and np.isfinite(encoded).all()
    matched=[]
    for s in shots:
        start=round((s['start']-1)*SAMPLES)
        end=min(start+3*RATE,N)
        ref=orig[start:end].mean(1);real=encoded[start:end].mean(1)
        delta=int(np.argmax(signal.correlate(real,ref,'full',method='fft'))-len(ref)+1)
        corr=float(np.corrcoef(ref,real)[0,1])
        assert abs(delta)<=1 and corr>.99,(s['i'],delta,corr)
        matched.append(dict(shot=s['i'],samples=delta,corr=round(corr,7)))
    sim=float(np.corrcoef(orig.ravel(),encoded.ravel())[0,1])
    assert sim>.99
    del orig
    stats=report(encoded.astype('float64'))
    assert stats['true_peak']<-.6 and -14.4<stats['integrated']<-13.6
    first=np.argmax(np.max(abs(encoded),axis=1)>.01)/RATE
    assert abs(first-.8)<.02
    releases=[float(db(rms(encoded[round(t*RATE):round((t+.3)*RATE)]))) for t in (236.8,237.8,238.8,239.8,240.8,241.8)]
    assert all(b<a-4 for a,b in zip(releases,releases[1:])) and releases[-1]<-64
    print('AUDIO',br,'bit/s',samples,'samples',round(sim,7),'correlation.',stats['true_peak'],'dBTP',stats['integrated'],'LUFS',flush=True)
    return dict(samples_per_channel=N,decoded_samples=samples,sample_rate=RATE,bitrate=br,correlation=round(sim,8),
                first_above_minus40_db=round(float(first),6),last_release_per_second_db=[round(v,1) for v in releases],
                sync=matched,levels=stats)
def audio_identity(path,other):
    """Compare AAC payloads and timestamps with the approved edition, without decoding or resampling."""
    import hashlib
    def fingerprint(p):
        with av.open(str(p)) as c:
            h=hashlib.sha256()
            count=0
            for packet in c.demux(audio=0):
                if not packet.size:continue
                h.update(struct.pack('<qqqq',packet.pts,packet.dts,packet.duration,packet.size))
                h.update(bytes(packet));count+=1
            return count,h.hexdigest()
    p=fingerprint(path);q=fingerprint(other)
    print('AAC',p,q,flush=True)
    assert p==q and p[0]>10000
    return dict(matches_original=True,packets=p[0],sha256_with_timestamps=p[1])
def verify_video(path):
    refs=path.with_name('video_reference.npy')
    reference=np.load(refs,mmap_mode='r') if refs.exists() else None
    if reference is not None:assert reference.shape==(TOTAL,108,192)
    review=D/'tests'/'decoded'
    review.mkdir(exist_ok=True,parents=True)
    mid={((s['start']+s['end'])//2):s['i'] for s in shots}
    tests={1,23,24,25,26,50,51,52,1720,1920,3203,6941,6942,6950,7104,7162,7226,CLOSE,CLOSE+18,TOTAL}
    for s in shots:
        tests.update({s['first'],s['start'],s['end'],s['last'],s['start']+s['blend']})
    tests.update(mid)
    means=[];stds=[];changes=[];color_delta=[];sampled=[];reference_delta=[];previous=None
    cuts=[s['start'] for s in shots[1:] if not s['blend']]
    if len(cuts)!=28:raise ValueError(cuts)
    with av.open(str(path)) as fd:
        assert len(fd.streams.video)==len(fd.streams.audio)==1
        assert abs(fd.duration/av.time_base-DURATION)<.001
        assert fd.metadata.get('title','')==TAGS['title']
        assert '1891' in fd.metadata['comment'] and 'Lars Palo' in fd.metadata['comment']
        assert 'creativecommons.org/licenses/by-sa/2.5/se/' in fd.metadata['comment']
        v=fd.streams.video[0];vc=v.codec_context
        assert v.start_time==0 and v.average_rate==FPS and v.frames==TOTAL
        assert (vc.width,vc.height,vc.name,vc.pix_fmt)==(1920,1080,'h264','yuv420p')
        assert vc.colorspace==vc.color_trc==vc.color_primaries==vc.color_range==1
        assert abs(float(v.duration*v.time_base)-DURATION)<.0001
        bitrate=vc.bit_rate
        vc.thread_count=6
        for f,fr in enumerate(fd.decode(video=0),1):
            assert not fr.is_corrupt and (fr.width,fr.height)==(1920,1080)
            assert abs(fr.time-(f-1)/FPS)<1.e-5,(f,fr.time)
            y=signature(fr).astype(np.float32)
            mu=float(y.mean());std=float(y.std())
            means.append(mu);stds.append(std)
            if reference is not None:
                mae=float(np.abs(y-reference[f-1]).mean())
                assert mae<2.5,(f,mae)
                reference_delta.append(mae)
            if f<=CLOSE:assert 12<mu<160 and std>7,(f,mu,std)
            if previous is not None:
                diff=float(np.abs(y-previous).mean())
                changes.append((f,diff))
                if f not in cuts:assert diff<21.,(f,diff)
            previous=y
            if f in tests:
                rgb=fr.to_ndarray(format='rgb24')
                p=source(f)
                with Image.open(p) as image:
                    err=float(np.abs(rgb.astype('int16')-np.asarray(image)).mean())
                assert err<4.75,(f,err,p)
                color_delta.append([f,round(err,3)])
                if f in mid or f in (23,25,1720,6942,7162,7226,CLOSE,CLOSE+18,TOTAL):
                    img=Image.fromarray(rgb)
                    img.thumbnail((960,540),Image.Resampling.LANCZOS)
                    img.save(review/('f%04d.png'%f))
                    sampled.append(f)
            if f%900==0:print('DECODE',f,'/',TOTAL,flush=True)
    assert len(means)==TOTAL
    assert all(means[j-1]>=means[j]-.09 for j in range(CLOSE,TOTAL)),means[CLOSE-1:]
    assert means[-1]<.15 and max(means[-3:])<1.5
    assert all(changes[c-2][1]>7 for c in cuts),[(s,changes[s-2]) for s in cuts]
    parts=[]
    for s in shots:
        a=s['start']+s['blend'];b=min(CLOSE,s['end'])
        next_index=s['i']
        if next_index<len(shots):b=min(b,s['end']-shots[next_index]['blend'])
        rng=[v for q,v in changes if a<q<=b]
        assert len(rng)>5
        assert np.mean(rng)>.12 and max(rng)<16.,(s['i'],float(np.mean(rng)),max(rng))
        assert np.percentile(rng,10)>.019,(s['i'],'motion check',np.percentile(rng,10))
        parts.append(dict(shot=s['i'],name=s['name'],frames=[a,b],mean_luma=round(float(np.mean(means[a-1:b])),2),
                          mean_change=round(float(np.mean(rng)),4),maximum_change=round(max(rng),4)))
    print('VIDEO',len(means),'frames,',len(parts),'shots,',len(color_delta),'RGB comparisons,',
          len(reference_delta),'luma comparisons,',len(cuts),'hard cuts. Last frame',means[-1],flush=True)
    return dict(frames=TOTAL,fps=FPS,size=[1920,1080],duration=DURATION,bitrate=bitrate,hard_cuts=cuts,
                dissolves=[s['start'] for s in shots if s['blend']],luma_comparisons=len(reference_delta),
                worst_luma_mae=round(max(reference_delta),3) if reference_delta else None,source_rgb_mae=color_delta,
                final_black=round(means[-1],3),shots=parts,stills=sampled)
if __name__=='__main__':
    check_timeline()
    p=(D/os.getenv('MP4',FILE)).resolve(strict=True)
    faststart(p)
    result=dict(file=p.name,byte_count=p.stat().st_size,audio=verify_audio(p),video=verify_video(p))
    if os.getenv('REFERENCE_MP4'):result['aac_comparison']=audio_identity(p,Path(os.environ['REFERENCE_MP4']))
    (D/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
    print('VERIFIED',p,flush=True)
