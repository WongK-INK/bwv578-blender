"""BWV 578, 1891 BGA vol. 38 p.117, mm.17.3–21.2. Offline mix of GrandOrgue Demo V1 samples by Lars Palo.
No external audio or added notes. The stops use octave transposition. The space is a synthetic room response.
See 音源/GrandOrgue/音源说明.txt for the sample licence and attribution.
"""
import os,sys,json,math
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy import signal as sig
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, gaussian_filter1d
D=Path(__file__).resolve().parent
HOME=Path(os.getenv('BWV_ROOT',str(D.parents[1])))
sys.path.insert(0,str(HOME/'音源'/'GrandOrgue'))
import render_organ as demo
from meter import db,rms,loudness,true_peak,read,report
SR=48000
N=SR*10
events=json.loads((D/'registration.json').read_text())
assert len(events)==159 and {a[-1] for a in events}=={'Pedal','Manual_I','Manual_II'}
# GrandOrgue source rank, transposition relative to concert pitch, linear level, slight tuning offset, voicing group.
REG={
'Pedal':[
    ('Bourdon8',-24,.29,-.3,'sub'),
    ('Bourdon8',-12,1.04,-.55,'bass'),
    ('Montre8',-12,.85,.7,'bass'),
    ('Trompette8',-12,.205,-1.1,'reed'),
    ('Montre8',0,.752,.2,'core'),
    ('Bourdon8',0,.47,1.47,'core'),
    ('Gamba8',0,.145,1.6,'reed')],
'Manual_I':[
    ('Bourdon8',-12,.54,-.85,'fund'),
    ('Montre8',-12,.22,.63,'fund'),
    ('Montre8',0,.81,.17,'core'),
    ('Bourdon8',0,.365,-1.6,'core'),
    ('Gamba8',0,.177,1.23,'reed'),
    ('Trompette8',0,.082,-.73,'reed'),
    ('Montre8',12,.31,1.3,'bright'),
    ('Octavin2',24,.095,-1.14,'bright')],
'Manual_II':[
    ('Bourdon8',-12,.28,-.92,'fund'),
    ('Montre8',0,.793,.71,'core'),
    ('FlHarm8',0,.37,-1.12,'core'),
    ('Bourdon8',0,.211,.25,'core'),
    ('Gamba8',0,.11,1.33,'reed'),
    ('Hautbois8',0,.047,-.31,'reed'),
    ('Montre8',12,.312,1.9,'bright'),
    ('Octavin2',24,.102,-1.64,'bright')]
}
def filt(x,cut,kind='lowpass',order=2):
    return sig.sosfilt(sig.butter(order,cut,btype=kind,output='sos',fs=SR),x,axis=0)

@lru_cache(maxsize=256)
def setup(rank,pitch,cents):
    # Make the centre substantial even on a single speaker. Fit one stereo matrix to an entire pipe,
    # then keep it constant for the attack, key hold and natural recorded release.
    take=demo.voice(rank,pitch,cents,16560)[:16560]
    ref=take[1950:]
    x,y=ref.T
    cc=np.corrcoef(x,y)[0,1]
    sx,sy=rms(x),rms(y)
    dominant=np.array([1.,0.]) if sx>=sy else np.array([0.,1.])
    ratio=max(sx,sy)/max(.01,min(sx,sy))
    w=np.clip((.48-cc)*.92+(ratio-1.)*.14,.03,.96)
    mono=np.ones(2)*(.5-.5*w)+w*dominant
    side=np.array([.5,-.5])
    m=rms(ref@mono)
    # No wide, anti-phase bass; upper ranks retain the native stereo information.
    stereo=np.interp(pitch,[30,49,57,72,94],[.016,.067,.283,.586,.73])
    matrix=np.stack((mono+side*stereo,mono-side*stereo),axis=1)
    relative=rms(ref)/max(.015,rms(ref@matrix))
    matrix*=np.clip(relative,.65,1.38)
    return matrix

@lru_cache(maxsize=576)
def pipe(rank,pitch,cents,hold):
    return demo.voice(rank,pitch,cents,hold)@setup(rank,pitch,cents)

def make_ranks():
    stems={(g,label):np.zeros((N,2),float) for g,regs in REG.items() for *_,label in regs}
    for a,b,note,g in events:
        start=int(round(a*SR));hold=int(round(b*SR))-start
        for j,(rank,delta,energy,tune,label) in enumerate(REG[g]):
            pitch=note+delta
            # The lowest extension uses the same Bourdon source. After octave transposition
            # the original buildup is very slow, so retain the breath but shorten the lead.
            if label=='sub':
                skip=round(.134*SR)
                v=pipe(rank,pitch,tune,hold+skip)[skip:].copy()
                fade=min(len(v),round(.084*SR))
                v[:fade]*=np.sin(np.linspace(0,np.pi/2,fade))[:,None]**2
            else:v=pipe(rank,pitch,tune,hold)
            # Each rank has a physical place in the case. No automated panning.
            pan=(-.065 if g=='Manual_I' else .077 if g=='Manual_II' else 0.)
            pan+=(.026 if note%2==0 else -.026)+(.014*(j-3))
            if pitch<48:pan*=.14
            elif pitch<56:pan*=.58
            vol=energy*np.exp(-.0084*max(0,pitch-72))
            if g=='Pedal':
                # Large pipes need time to speak. Reinforce a short attack with the register's recorded body.
                vol*=1. if label in ['core','reed'] else (1.105 if hold<7300 else 1.)
                if label=='sub':vol*=1.08 if hold>11000 else .72
            end=min(N,start+len(v))
            stems[g,label][start:end]+=vol*v[:end-start]*np.array([1.-pan,1.+pan])
    return stems

def space(ranks,rev=1.,decay=1.):
    # Stone nave. Separate direct and early reflections from late, diffuse returns.
    # Early returns reflect different paths from the three pipe positions; a common late field binds the sound.
    rng=np.random.default_rng(57817)
    direct=np.zeros((N,2),float);early=direct.copy();send=direct.copy()
    for index,(g,x) in enumerate(ranks.items()):
        direct+=x
        y=x*.84+x[:,::-1]*.16
        for sec,vol,az in [(0.019,.117,-.75),(.032,.124,.59),(.042,.097,-.35),(.056,.123,.63),(.068,.082,-.68),(.091,.058,.31),(.111,.041,-.13)]:
            for ch in range(2):
                q=1 if ch else -1
                off=round(SR*(sec+q*az*.00145+.0007*index+rng.uniform(-.0011,.0011)))
                early[off:,ch]+=vol*(1+az*q*.52)*y[:-off,1-ch]
        send+=(.78*y+.22*y[:,::-1])*(.78 if g=='Pedal' else 1.)
    early=filt(early,5300)
    L=round(4.95*SR);t=np.arange(L)/SR
    wet=np.zeros_like(direct)
    a=filt(send,49.,'highpass')
    a+=.44*early
    levels=[(0,165,3.65,.334),(165,620,3.94,.419),(620,2100,3.27,.374),(2100,5700,2.48,.297),(5700,12500,1.59,.166)]
    for lo,hi,rt,gain in levels:
        incoming=filt(a,hi) if lo==0 else filt(a,(lo,hi),'bandpass')
        # Normalisation after measuring each band avoids the bass build-up of a filtered noise response.
        diffuse=rng.standard_normal(L)
        for ch in range(2):
            coeff=.735 if lo==0 else .31 if lo<600 else .16
            noise=diffuse*coeff+rng.standard_normal(L)*np.sqrt(1-coeff**2)
            ir=noise*np.exp(-6.908*t/(rt*decay))*np.sin(.5*np.pi*np.clip((t-.036)/.072,0.,1.))**2
            ir/=np.linalg.norm(ir)
            src=.76*incoming[:,ch]+.24*incoming[:,1-ch]
            reflection=sig.fftconvolve(src,ir,mode='full')[:N]
            adj=np.clip(rms(src)/max(rms(reflection),1.e-8),.63,1.59)
            wet[:,ch]+=gain*reflection*adj
    return direct+rev*(early+wet)

def finish(x,target):
    x=filt(filt(x,22.,'highpass',3),14400.,'lowpass',3)
    # Phase-safe bass centering by narrowing the stereo difference below the pedal ranks.
    side=(x[:,0]-x[:,1])*.5
    low=sig.sosfiltfilt(sig.butter(2,149,fs=SR,output='sos'),side)
    x-=.923*np.stack([low,-low],axis=1)
    x[:round(.1*SR)]=0.
    # The original ten seconds include a short lead-in and space for the cut.
    tail=round(.454*SR)
    x[-tail:]*=(np.cos(np.linspace(0,np.pi/2,tail))**1.46)[:,None]
    # Stereo-linked broad dynamics and transparent true-peak headroom.
    x*=np.array([rms(x)/rms(v) for v in x.T])**.65
    env=np.sqrt(np.maximum(0,sig.fftconvolve(np.mean(x*x,axis=1),np.hanning(9217)/4608.,mode='same')))
    x*=np.clip((rms(x)/np.maximum(env,.05))**.296,.754,1.13)[:,None]
    x*=10.**((target-loudness(x))/20.)
    for _ in range(3):
        m=np.abs(x).max(1)
        window=maximum_filter1d(m,size=1601,mode='nearest')
        gain=np.minimum(1.,.807/np.maximum(window,.001))
        # Smooth control curve; the fast limiter only catches crest transients.
        u=sig.fftconvolve(gain,np.hanning(1249)/624.,'same')
        x=x*u[:,None]
        x*=10**((target-loudness(x))/20.)
    x*=min(1.,10.**((-1.56-true_peak(x))/20.))
    return x

def mix(stems,sub=1.,bass=1.,fund=1.,reed=1.,core=1.,bright=1.,pedal=1.,rev=1.,decay=1.,target=-12.,recit=1.,trill=1.):
    tags=dict(sub=sub,bass=bass,fund=fund,reed=reed,core=core,bright=bright)
    audio={k:sum(x*tags[label] for (g,label),x in stems.items() if g==k)*(pedal if k=='Pedal' else 1.) for k in REG}
    # Voicing, not additional notes. Tame the sustained high-register ornament as one phrase.
    curve=np.clip((np.arange(N)/SR-4.67)/.395,0,1)
    audio['Manual_II']*=recit*(1+(trill-1)*(.5-.5*np.cos(np.pi*curve)))[:,None]
    x=space(audio,rev,decay)
    return finish(x,target)

def output(x,name):
    rng=np.random.default_rng(578)
    data=x*32767.
    dither=(rng.random(x.shape)-rng.random(x.shape))*(np.abs(data)>0.5)
    assert np.max(np.abs(x))<.977
    wavfile.write(D/(name+'.wav'),SR,np.rint(data+dither).astype('int16'))
    stats=report(x)
    (D/(name+'.json')).write_text(json.dumps(stats,indent=2))
    print(name,stats,flush=True)
if __name__=='__main__':
    stems=make_ranks()
    print(len(stems),'stems',len(events),'key events',flush=True)
    output(mix(stems,sub=1.56,bass=1.35,fund=1.43,reed=2.43,bright=1.13,pedal=1.087,rev=1.37,decay=1.17,recit=.926,trill=.77),'BWV578_v2')

