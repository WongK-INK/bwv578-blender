"""Verify the chosen 10 s stop balance against the continuous performance, without the preview fades."""
from pathlib import Path
import json,wave
import numpy as np
from scipy import signal
from scipy.io import wavfile
from meter import db,loudness,rms
from timeline import TRACK,TOTAL
D=Path(__file__).resolve().parent
RATE=48000
def read(path):
    r,x=wavfile.read(str(path),mmap=True)
    assert r==RATE and x.dtype==np.int16 and x.ndim==2 and x.shape[1]==2
    return x
def match(clip):
    x=clip.astype('float64')/32768.
    return x*10**((-14-loudness(x))/20)
def bands(x):
    out={}
    for lo,hi in [(24,50),(50,90),(90,140),(140,260),(260,1000),(1000,4500),(4500,12000)]:
        y=signal.sosfilt(signal.butter(4,(lo,hi),btype='bandpass',output='sos',fs=RATE),x,axis=0)
        out[f'{lo}-{hi}']=round(float(db(rms(y))),2)
    return out
def compare():
    p=read(D/'BWV578_正常高音_低音修订_10秒.wav')
    body=read(D/TRACK)
    assert len(body)==TOTAL*1600 and len(p)==10*RATE
    a,b=round(.16*RATE),round(9.6*RATE)
    start=round(RATE*57.1)
    sample=match(p[a:b]);performance=match(body[start+a:start+b])
    lag=int(np.argmax(signal.correlate(sample.mean(1),performance.mean(1),'full',method='fft'))-len(sample)+1)
    corr=float(np.corrcoef(sample.ravel(),performance.ravel())[0,1])
    ref=bands(sample);final=bands(performance)
    diff={key:round(final[key]-ref[key],2) for key in final}
    print('Direct comparison',round(corr,6),'offset',lag,'samples',diff,flush=True)
    assert lag==0 and corr>.98 and max(abs(diff[k]) for k in ['260-1000','1000-4500','4500-12000'])<1.0
    result=dict(file=TRACK,check=[57.26,66.70],compare_after_loudness_match=-14.,sample_offset=lag,
                correlation=round(corr,8),approved=ref,whole=final,delta_db=diff)
    if (D/'BWV578_Maestoso.wav').is_file():
        old=read(D/'BWV578_Maestoso.wav')
        for key,t0,t1 in [('treble_pedal',57.26,66.7),('long_pedal',93.,102.),('bass_entrance',137.9,145.25),
                         ('low_c',164.2,167.15),('runs',175.70,183.91),('return',215.1,230.95),('cadence',231.37,236.75)]:
            take=slice(round(t0*RATE),round(t1*RATE))
            before=bands(match(old[take]));after=bands(match(body[take]))
            change={k:round(after[k]-before[k],2) for k in before}
            print(key,t0,t1,change,flush=True)
            result[key]=dict(interval=[t0,t1],previous=before,final=after,delta_db=change)
        assert result['low_c']['delta_db']['24-50']<-6.
    (D/'audio_match.json').write_text(json.dumps(result,indent=1,ensure_ascii=False),encoding='utf8')
    print('APPROVED CLIP OK',flush=True)
if __name__=='__main__':compare()
