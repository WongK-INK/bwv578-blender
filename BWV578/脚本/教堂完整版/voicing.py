"""BWV 578, 1891 BGA vol. 38 pp.116–120. Complete performance. Offline mix of GrandOrgue Demo V1 samples by Lars Palo.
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
from music import DURATION,time,LEAD
N=round(SR*DURATION)
events=json.loads((D/'registration.json').read_text())
assert len(events)==1798 and {a[-1] for a in events}=={'Pedal','Manual_I','Manual_II'}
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
    ('Montre8',12,.282,1.3,'bright'),
    ('Octavin2',24,.064,-1.14,'bright')],
'Manual_II':[
    ('Bourdon8',-12,.405,-.92,'fund'),
    ('Montre8',0,.76,.71,'core'),
    ('FlHarm8',0,.414,-1.12,'core'),
    ('Bourdon8',0,.326,.25,'core'),
    ('Gamba8',0,.103,1.33,'reed'),
    ('Hautbois8',0,.032,-.31,'reed'),
    ('Montre8',12,.253,1.9,'bright'),
    ('Octavin2',24,.054,-1.64,'bright'),
    ('Montre8',-12,.146,.53,'fund')]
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

@lru_cache(maxsize=240)
def pipe(rank,pitch,cents,hold):
    return (demo.voice(rank,pitch,cents,hold)@setup(rank,pitch,cents)).astype('float32')

def make_ranks():
    stems={g:np.zeros((N,2),dtype='float32') for g in REG}
    gains=dict(sub=1.86,bass=1.515,fund=1.59,reed=2.40,core=1.025,bright=1.065)
    for index,(a,b,note,g) in enumerate(events):
        if index%150==0:print('Organ',index,'/',len(events),round(a,1),'s',flush=True)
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
            if g=='Manual_II' and note>=70:
                # Progressive rounding in the top octave. The open 8' foundation stays
                # present while the upper partials of the reeds and bright ranks recede.
                high=min(1.,(note-70)/12.)
                vol*=1.-high*dict(fund=-.085,core=.026,reed=.16,bright=.255)[label]
            if g=='Pedal':
                # Large pipes need time to speak. Reinforce a short attack with the register's recorded body.
                vol*=1. if label in ['core','reed'] else (1.105 if hold<7300 else 1.)
                if label=='sub':vol*=1.08 if hold>11000 else .72
            end=min(N,start+len(v))
            vol*=gains[label]*(1.107 if g=='Pedal' else .947 if g=='Manual_II' else 1.)
            stems[g][start:end]+=vol*v[:end-start]*np.array([1.-pan,1.+pan],dtype='float32')
    pipe.cache_clear()
    demo.pipe.cache_clear()
    # The two sustained treble trills are voiced a little softer. Hold the
    # adjustment only for the ornaments and restore the upper division gradually.
    for u in (18*16+8,42*16):
        a,b=round(SR*(time(u)-.23)),round(SR*(time(u+33)+.36))
        q=np.arange(a,b)/SR
        blend=np.clip(np.minimum((q-time(u)+.23)/.395,(time(u+33)+.36-q)/.41),0,1)
        stems['Manual_II'][a:b]*=(1.-.23*(.5-.5*np.cos(np.pi*blend)))[:,None]
    return stems

def space(ranks,rev=1.,decay=1.):
    # Stone nave. Separate direct and early reflections from late, diffuse returns.
    # Early returns reflect different paths from the three pipe positions; a common late field binds the sound.
    rng=np.random.default_rng(57817)
    direct=np.zeros((N,2),float);early=direct.copy();send=direct.copy()
    for index,(g,x) in enumerate(ranks.items()):
        if g=='Manual_II':
            # Soften the direct edge of the upper division while allowing its
            # airier flute sound to survive in the reflected field.
            direct+=.935*(.77*x+.23*filt(x,1530.))
        else:direct+=x
        y=x*.84+x[:,::-1]*.16
        for sec,vol,az in [(0.019,.117,-.75),(.032,.124,.59),(.042,.097,-.35),(.056,.123,.63),(.068,.082,-.68),(.091,.058,.31),(.111,.041,-.13),(.137,.059,.56),(.173,.045,-.67),(.206,.032,.136),(.241,.024,-.33)]:
            for ch in range(2):
                q=1 if ch else -1
                off=round(SR*(sec+q*az*.00145+.0007*index+rng.uniform(-.0011,.0011)))
                early[off:,ch]+=vol*(1+az*q*.52)*y[:-off,1-ch]
        send+=(.78*y+.22*y[:,::-1])*(.78 if g=='Pedal' else 1.085 if g=='Manual_II' else 1.)
    early=filt(early,4850)
    L=round(6.37*SR);t=np.arange(L)/SR
    wet=np.zeros_like(direct)
    a=filt(send,48.,'highpass')
    a+=.38*early
    levels=[(0,165,3.83,.331),(165,620,3.94,.424),(620,2100,3.27,.383),(2100,5700,2.48,.282),(5700,12500,1.59,.156)]
    for lo,hi,rt,gain in levels:
        incoming=filt(a,hi) if lo==0 else filt(a,(lo,hi),'bandpass')
        # Normalisation after measuring each band avoids the bass build-up of a filtered noise response.
        diffuse=rng.standard_normal(L)
        for ch in range(2):
            coeff=.735 if lo==0 else .31 if lo<600 else .16
            noise=diffuse*coeff+rng.standard_normal(L)*np.sqrt(1-coeff**2)
            ir=noise*np.exp(-6.908*t/(rt*decay))*np.sin(.5*np.pi*np.clip((t-.049)/.088,0.,1.))**2
            ir/=np.linalg.norm(ir)
            src=.76*incoming[:,ch]+.24*incoming[:,1-ch]
            reflection=sig.oaconvolve(src,ir,mode='full')[:N]
            adj=np.clip(rms(src)/max(rms(reflection),1.e-8),.63,1.59)
            wet[:,ch]+=gain*reflection*adj
    return direct+rev*(.92*early+wet)

def finish(x,target):
    x=filt(filt(x,22.,'highpass',3),14400.,'lowpass',3)
    # Phase-safe bass centering by narrowing the stereo difference below the pedal ranks.
    side=(x[:,0]-x[:,1])*.5
    low=sig.sosfiltfilt(sig.butter(2,149,fs=SR,output='sos'),side)
    x-=.923*np.stack([low,-low],axis=1)
    x[:round(LEAD*SR)]=0.
    # Leave 5.4 seconds of nave decay after release. Fade only at the very end.
    tail=round(.84*SR)
    x[-tail:]*=(np.cos(np.linspace(0,np.pi/2,tail))**1.46)[:,None]
    # Stereo-linked broad dynamics and transparent true-peak headroom.
    x*=np.array([rms(x)/rms(v) for v in x.T])**.65
    env=np.sqrt(np.maximum(0,sig.oaconvolve(np.mean(x*x,axis=1),np.hanning(9217)/4608.,mode='same')))
    x*=np.clip((rms(x)/np.maximum(env,.05))**.296,.754,1.13)[:,None]
    x*=10.**((target-loudness(x))/20.)
    for _ in range(3):
        m=np.abs(x).max(1)
        window=maximum_filter1d(m,size=1601,mode='nearest')
        gain=np.minimum(1.,.807/np.maximum(window,.001))
        # Smooth control curve; the fast limiter only catches crest transients.
        u=sig.oaconvolve(gain,np.hanning(1249)/624.,'same')
        x=x*u[:,None]
        x*=10**((target-loudness(x))/20.)
    x*=min(1.,10.**((-1.56-true_peak(x))/20.))
    return x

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
    print('Voicing ready, adding early and diffuse reflections.',flush=True)
    if os.environ.get('STORE_PIPES'):
        for name,x in stems.items():np.save(D/'inspect'/('rank_tutti_'+name+'.npy'),x)
    audio=space(stems,rev=1.73,decay=1.47)
    del stems
    print('Room complete. Balancing dynamics.',flush=True)
    output(finish(audio,-12.),'BWV578_Maestoso')

