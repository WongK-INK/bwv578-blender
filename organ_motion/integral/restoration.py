"""Revoice GrandOrgue Demo V1 for a clear, centred bass. Timings always come from registration.json.
An excerpt is generated with a real lead-in for the room impulse response, then trimmed to 10.00 s.
"""
import os,sys
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d
from meter import db,rms,read,report,true_peak,loudness
import voicing as v
from music import DURATION,LEAD,time
D=Path(__file__).resolve().parent
FS=v.SR
PEDAL=[
 ('Bourdon8',-12,.98,-.55,'bass'),
 ('Montre8',-12,.53,.7,'bass'),
 ('Montre8',0,.94,.2,'core'),
 ('Bourdon8',0,.62,1.47,'core'),
 ('Montre8',12,.124,.83,'bright')]
UPPER=[
 ('Bourdon8',-12,.28,-.92,'fund'),
 ('Montre8',0,.793,.71,'core'),
 ('FlHarm8',0,.37,-1.12,'core'),
 ('Bourdon8',0,.211,.25,'core'),
 ('Gamba8',0,.11,1.33,'reed'),
 ('Hautbois8',0,.047,-.31,'reed'),
 ('Montre8',12,.312,1.9,'bright'),
 ('Octavin2',24,.102,-1.64,'bright')]
def split(x,hz,order=2):
    return signal.sosfiltfilt(signal.butter(order,hz,fs=FS,output='sos'),x,axis=0)
def ranks(start,end,normal=True):
    reg={'Pedal':PEDAL,'Manual_I':v.REG['Manual_I'],'Manual_II':UPPER if normal else v.REG['Manual_II']}
    N=end-start
    stems={g:np.zeros((N,2),np.float32) for g in reg}
    gains=dict(bass=1.095,fund=1.52,reed=2.40,core=1.025,bright=1.065)
    for ix,(a,b,n,g) in enumerate(v.events):
        anchor=round(a*FS)
        start_rel=anchor-start
        if b+1.<start/FS or start_rel>=N:continue
        if ix%180==0:print('PIPES',ix,g,round(a,2),flush=True)
        hold=round(b*FS)-anchor
        for j,(rank,delta,level,cents,label) in enumerate(reg[g]):
            pitch=n+delta
            x=v.pipe(rank,pitch,cents,hold)
            p=(-.065 if g=='Manual_I' else .077 if g=='Manual_II' else 0.)
            p+=(.026 if n%2==0 else -.026)+(.014*(j-3))
            if pitch<48:p*=.14
            elif pitch<56:p*=.58
            gain=level*gains[label]*np.exp(-.0084*max(0,pitch-72))
            if g=='Manual_II':
                gain*=.947
                if not normal and n>=70:
                    high=min(1.,(n-70)/12.)
                    gain*=1.-high*dict(fund=-.085,core=.026,reed=.16,bright=.255)[label]
            if g=='Pedal':
                if label=='bass':gain*=np.interp(n,[36,41,46,51,57,62],[.64,.83,.96,1.,.93,.84])
                if label=='core':gain*=np.interp(n,[36,45,55,62],[1.07,1.,.96,.87])
                if label=='bright':gain*=np.interp(n,[36,52,62],[1.,.63,.48])
            if g=='Manual_I':
                if label=='reed':gain*=np.interp(n,[36,48,58,66],[.11,.22,.47,.89])
                if label=='fund':gain*=np.interp(n,[36,46,56,66],[.4,.72,.93,1.])
                if rank=='Bourdon8' and delta==0:gain*=1.15
            i=max(0,start_rel);k=min(N,start_rel+len(x))
            if i<k:stems[g][i:k]+=x[i-start_rel:k-start_rel]*np.array([gain*(1.-p),gain*(1.+p)],np.float32)
    v.pipe.cache_clear();v.demo.pipe.cache_clear()
    for u in [18*16+8,42*16]:
        a,b=max(0,round(FS*(time(u)-.23))-start),min(N,round(FS*(time(u+33)+.36))-start)
        if b<=a:continue
        t=(np.arange(a,b)+start)/FS
        ramp=np.clip(np.minimum((t-time(u)+.23)/.395,(time(u+33)+.36-t)/.41),0,1)
        stems['Manual_II'][a:b]*=(1.-(.20 if normal else .23)*(.5-.5*np.cos(np.pi*ramp)))[:,None]
    return stems
def room(stems,normal=True):
    # Send much less sub-bass into the nave. The manual II direct path is unfiltered in normal mode.
    N=len(stems['Pedal']);v.N=N
    feeds={k:x-.77*split(x,130.).astype('float32') for k,x in stems.items()}
    mix=v.space(feeds,rev=1.54,decay=1.43)
    for g,x in stems.items():
        if g=='Manual_II':
            mix+=x-(.935*(.77*feeds[g]+.23*v.filt(feeds[g],1530.))) if normal else .935*(.77*(x-feeds[g])+.23*v.filt(x-feeds[g],1530.))
        else:mix+=x-feeds[g]
    return mix
def tighten(x):
    # Low crossover has no new resonant peak. A slow, linked control trims strong single-note swells.
    x=signal.sosfiltfilt(signal.butter(2,43,fs=FS,btype='highpass',output='sos'),x,axis=0)
    low=split(x,140.)
    bass=low.mean(1)
    envelope=np.sqrt(np.maximum(0,signal.oaconvolve(bass**2,np.hanning(13921)/6960.,mode='same')))
    level=rms(x)
    trim=.93/(1+(envelope/(level*.556))**4)**.193
    x-=low
    x+=low*trim[:,None]
    return x
def render(begin=57.1,length=10.,normal=True):
    sample0=round(begin*FS);outlen=round(length*FS)
    start=max(0,sample0-7*FS);end=min(round(DURATION*FS),sample0+outlen+FS)
    stems=ranks(start,end,normal)
    print('PIPES READY',begin,length,flush=True)
    x=room(stems,normal);del stems
    x=tighten(x)
    print('ROOM READY',flush=True)
    x=v.finish(x,-14.)
    x=x[sample0-start:sample0-start+outlen]
    if length<DURATION:
        head=int(.095*FS);tail=int(.324*FS)
        x[:head]*=(np.sin(np.linspace(0,np.pi/2,head))**2)[:,None]
        x[-tail:]*=(np.cos(np.linspace(0,np.pi/2,tail))**2)[:,None]
        x*=10**(min(-14.-loudness(x),-1.6-true_peak(x))/20.)
    assert x.shape==(outlen,2) and np.max(np.abs(x))<.92
    return x
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--whole',action='store_true')
    p.add_argument('--soft',action='store_true')
    p.add_argument('--start',type=float,default=57.1)
    p.add_argument('--name')
    args=p.parse_args()
    if not args.name:
        args.name='BWV578_Principale' if args.whole else 'BWV578_正常高音_低音修订_10秒'
        if args.soft:args.name+='_soft'
    assert not (D/(args.name+'.wav')).exists()
    x=render(0. if args.whole else args.start,DURATION if args.whole else 10.,not args.soft)
    v.output(x,args.name)
