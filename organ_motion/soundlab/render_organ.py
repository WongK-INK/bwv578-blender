"""Render a short timed event list through the GrandOrgue demo V1 pipe recordings.
Run with Python, NumPy and SciPy. Arguments: events.json output.wav [--duration 10].
Source attribution, licensing and processing notes are in 音源说明.txt.
"""
from pathlib import Path
from functools import lru_cache
import argparse, json, math, wave
import numpy as np
from scipy import signal
from scipy.io import wavfile

FS=48000
PIPES=Path(__file__).resolve().parent/'pipes'
META=json.loads((PIPES/'pipes.json').read_text(encoding='utf-8'))
# Sample family, transposition in semitones, gain and voicing offset in cents.
STOPS={
    'Manual_I':(('Montre8',0,.95,0),('Bourdon8',0,.23,-1.4),('Montre8',12,.40,1.7),
                ('Octavin2',24,.20,-1.2),('FlHarm8',19,.087,.6)),
    'Manual_II':(('Montre8',0,.82,.7),('FlHarm8',0,.33,-1.4),('Montre8',12,.39,1.9),
                 ('Octavin2',24,.18,-1.5)),
    'Pedal':(('Bourdon8',-12,.83,-1.2),('Montre8',-12,.37,.7),('Montre8',0,.69,-.2),
             ('Bourdon8',0,.16,1.7)),
}

@lru_cache(maxsize=84)
def pipe(name):
    q=META[name]
    with wave.open(str(PIPES/name),'rb') as f:
        assert f.getnchannels()==2 and f.getsampwidth()==2 and f.getframerate()==44100
        pcm=np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape((-1,2)).astype(float)/32768
    pcm=signal.sosfilt(signal.butter(2,19,fs=44100,btype='highpass',output='sos'),pcm,axis=0)
    rms=np.sqrt(np.mean(pcm[q['begin']:q['end']]**2))
    pcm/=max(.005,rms)
    # Only trim near-silence at the onset; retain the individual pipe's breath and attack.
    contour=np.sqrt(np.mean(pcm[:44100].reshape(-1,210,2)**2,axis=(1,2)))
    start=int(np.argmax(contour>.07))*210
    start=max(0,start-100)
    return pcm,start

def sample(x,idx):
    # Cubic interpolation on the stereo PCM stream.
    k=idx.astype(np.int64)
    t=(idx-k)[:,None]
    y0=x[np.maximum(0,k-1)]
    a,b,c=x[k],x[k+1],x[k+2]
    return a+.5*t*(b-y0+t*(2*y0-5*a+4*b-c+t*(3*(a-b)+c-y0)))

def voice(family,note,cents,hold):
    name=min((n for n in META if n.startswith(family+'/')), key=lambda n:abs(note-META[n]['root']))
    q=META[name]
    pcm,start=pipe(name)
    step=(44100/FS)*2**((note-q['root']+cents*.01)/12)
    fade=int(FS*.030)
    pos=start+np.arange(hold+fade)*step
    mask=pos>=q['end']
    pos[mask]=q['begin']+np.mod(pos[mask]-q['begin'],q['end']-q['begin'])
    body=sample(pcm,pos)
    body[:100]*=np.sin(np.linspace(0,np.pi/2,100))[:,None]**2
    # Use the real release recording. Seek a phase-compatible transition just ahead of
    # its cue point so short legato notes do not produce a click or a second attack.
    window=min(int(44100/(440*2**((q['root']-69)/12)))+20,1650)
    seg=int(step*fade/2)
    near=q['release']-window
    a=body[hold:hold+fade//2].mean(axis=1)
    a=np.interp(np.arange(seg)/step,np.arange(len(a)),a)
    ref=pcm[near:q['release']+seg].mean(axis=1)
    corr=signal.correlate(ref,a,'valid')
    release=near+int(np.argmax(corr))
    tail_len=min(round(.88*FS),int((len(pcm)-release-4)/step))
    tail=sample(pcm,release+np.arange(tail_len)*step)
    level=np.sqrt(np.mean(body[max(0,hold-2200):hold]**2))
    scale=min(1., max(.035,level/max(.1,np.sqrt(np.mean(tail[:2000]**2)))))
    tail*=scale*np.exp(-np.arange(len(tail))[:,None]/(FS*.37))
    tail[-1200:]*=np.linspace(1,0,1200)[:,None]
    fade_v=np.sin(np.linspace(0,np.pi/2,fade))[:,None]**2
    tail[:fade]=body[hold:]*(1-fade_v)+tail[:fade]*fade_v
    return np.vstack((body[:hold],tail))

def ambience(mix):
    rng=np.random.default_rng(578)
    t=np.arange(round(2.45*FS))/FS
    wet=np.zeros_like(mix)
    for ch in range(2):
        noise=rng.normal(size=t.size)
        mids=signal.sosfilt(signal.butter(2,[125,3700],fs=FS,btype='bandpass',output='sos'),noise)
        ir=mids*np.exp(-6.908*t/2.34)+.25*noise*np.exp(-6.908*t/1.04)
        ir*=np.clip((t-.029)/.044,0,1)
        ir*=.19/np.linalg.norm(ir)
        for delta,g in ((.019,.145),(.032,.116),(.055,.093),(.082,.076)):
            ir[int((delta+rng.uniform(-.005,.005))*FS)]+=g
        wet[:,ch]=signal.fftconvolve(.73*mix[:,ch]+.27*mix[:,1-ch],ir)[:len(mix)]
    return mix+wet

def render(events,duration,dst):
    mix=np.zeros((round(FS*duration),2))
    assert events and duration>.35
    for start,release,midi,part in events:
        if part not in STOPS or not (0<=midi<=127) or release<=start:
            raise ValueError((start,release,midi,part))
        if start>=duration or release<=0:
            continue
        begin=round(max(0,start)*FS)
        hold=max(120,round(min(release,duration)*FS)-begin)
        pan=.085*np.clip((midi-64)/18,-1,1) if part!='Pedal' else 0.
        for family,offset,amount,cents in STOPS[part]:
            pitch=midi+offset
            v=voice(family,pitch,cents,hold)
            end=min(len(mix),begin+len(v))
            gain=amount*np.exp(-.0105*max(0,pitch-69))
            mix[begin:end]+=v[:end-begin]*gain*np.array([1-pan,1+pan])
    mix=ambience(mix)
    mix=signal.sosfilt(signal.butter(2,[25,12000],fs=FS,btype='bandpass',output='sos'),mix,axis=0)
    n=round(min(.32,duration*.10)*FS)
    mix[-n:]*=np.cos(np.linspace(0,np.pi/2,n))[:,None]**2
    rms=np.sqrt(np.mean(mix**2))
    if rms<=1.e-9:
        raise ValueError('No sound inside requested time range')
    # Reserve headroom for AAC encoding, preserving the original keyboard dynamics.
    mix=np.tanh(mix*(.205/rms))
    mix*=.845/np.max(abs(mix))
    print('%d events  %.3f s  48 kHz stereo  %.1f dBFS RMS  %.1f dBFS peak'%(
        len(events),len(mix)/FS,10*np.log10(np.mean(mix**2)),20*np.log10(np.max(np.abs(mix)))))
    wavfile.write(dst,FS,np.round(32767*mix).astype('<i2'))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('events',type=Path)
    p.add_argument('wav',type=Path)
    p.add_argument('--duration',type=float,default=10.)
    args=p.parse_args()
    render(json.loads(args.events.read_text(encoding='utf-8-sig')),args.duration,args.wav)
