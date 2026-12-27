"""Stereo loudness and spectral balance at 48 kHz. K weighting and two-stage gate per BS.1770."""
from pathlib import Path
import numpy as np
import scipy.signal as sig
from scipy.io import wavfile
import sys
FS=48000
def read(p):
    sr,x=wavfile.read(str(p))
    assert sr==FS and x.shape==(480000,2)
    if x.dtype.kind=='i':x=x.astype('float64')/np.exp2(8*x.dtype.itemsize-1)
    return x
def db(x):return 20*np.log10(np.maximum(1e-12,x))
def rms(x):return np.sqrt(np.mean(x*x))
def k_weight(x):
    # 48 kHz coefficients
    y=sig.lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0)
    return sig.lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],y,axis=0)
def loudness(x):
    a=(k_weight(x)**2).sum(axis=1)
    blocks=np.array([np.mean(a[k:k+19200]) for k in range(0,len(x)-19200+1,4800)])
    def lu(b):return -.691+10*np.log10(np.maximum(b,1.e-20))
    above=blocks[lu(blocks)>-70]
    if not len(above):return -100.
    return float(lu(np.mean(above[above>.1*np.mean(above)])))
def true_peak(x):
    return float(db(np.max(np.abs(sig.resample_poly(x,4,1,axis=0,window=('kaiser',9.0))))))
def bands(x):
    limits=[(25,50),(50,100),(100,200),(200,400),(400,1000),(1000,4500),(4500,12000),(35,180),(70,320),(22,120),(100,450)]
    res={}
    for l,h in limits:
        y=sig.sosfilt(sig.butter(4,[l,h],fs=FS,output='sos',btype='bandpass'),x,axis=0)
        res[l,h]=[round(float(db(rms(y))),2),round(float(db(rms(y.mean(1)))),2),round(float(np.corrcoef(y.T)[0,1]),3)]
    return res
def report(x):
    return dict(integrated=round(loudness(x),2),true_peak=round(true_peak(x),2),rms=round(float(db(rms(x))),2),stereo_corr=round(float(np.corrcoef(x.T)[0,1]),3),LR_rms=[round(float(db(rms(y))),2) for y in x.T],by_band={str(k):v for k,v in bands(x).items()})
if __name__=='__main__':
    for n in sys.argv[1:]:print(Path(n).name,report(read(n)))
