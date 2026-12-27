"""Inspect the longest pedal holds, spectral concentration and speaker excursion in the mixed file."""
from pathlib import Path
import sys,os,json
import numpy as np
from scipy.io import wavfile
from scipy import signal as sig
from meter import rms,db
D=Path(__file__).resolve().parent
SR=48000
def analyse(path):
    sr,x=wavfile.read(str(path),mmap=True)
    assert sr==SR
    s=sig.resample_poly(x.astype('float32')/32768,1,12,axis=0)
    rate=sr//12
    # 0.3 second analysis window, 50 ms hop
    freqs,t,w=sig.stft(s,rate,window='hann',nperseg=1200,noverlap=1000,nfft=4000,axis=0)
    p=(abs(w)**2).mean(1)*2*1200/4000/1.5
    del w
    ranges=[(15,35),(35,55),(55,90),(90,130),(130,180),(180,300),(300,600),(600,1000),(1000,1800)]
    print('FILE',path.name,flush=True)
    r=[]
    for lo,hi in ranges:
        power=p[lo:hi].sum(0)
        amp=db(np.sqrt(power))
        maximum=np.argmax(amp)
        low=int(np.argmax(p[lo:hi,maximum]))+lo
        item=[f'{lo:4d}–{hi:<4d}',round(float(db(np.sqrt(power.mean()))),1),*np.round(np.percentile(amp,[90,99,100]),1).tolist(),float(t[maximum]),low]
        print(*item)
        r.append(item)
    moments=[(0,17),(18,35),(36,56),(57,73),(88,92),(93,103),(104,109),(138,154),(160,177),(177,186),(196,211),(215,231),(232,237)]
    weight=(80./np.maximum(22.,freqs[:,None]))**4
    excursion=db(np.sqrt((p*weight).sum(axis=0)))
    print('Relative cone travel index',round(float(np.percentile(excursion,95)),2),round(float(excursion.max()),2),round(t[np.argmax(excursion)],2))
    for a,b in moments:
        u=(t>=a)&(t<b)
        lo=p[:160,u].mean(1)
        peak=sig.find_peaks(lo,distance=6)[0]
        fs=peak[np.argsort(-lo[peak])[:3]]
        print(a,b,'LF',round(float(db(np.sqrt(lo.sum()))),1),'dominant Hz',fs.tolist(),'index',round(float(excursion[u].max()),1),flush=True)
    return dict(bands=r,excursion_p95=round(float(np.percentile(excursion,95)),2),excursion_max=round(float(excursion.max()),2))
if __name__=='__main__':
    for f in sys.argv[1:]:
        p=Path(f)
        (D/'inspect'/(p.stem+'_bass.json')).write_text(json.dumps(analyse(p),indent=1))

