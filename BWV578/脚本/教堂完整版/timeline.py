"""Common edit decisions, used in the Blender timeline and independent export checks.
Frames in this file are one-based and inclusive, except for Blender's right_handle.
"""
from pathlib import Path
import json,math,struct
from music import TOTAL,DURATION,FPS
from shots import storyboard
D=Path(__file__).resolve().parent
shots=storyboard()
TRACK='BWV578_Principale.wav'
CLOSE=TOTAL-96
def load(f):
    return json.loads((D/f).read_text(encoding='utf8'))
lens=load('lens.json')
def dimensions(file):
    with file.open('rb') as stream:
        assert stream.read(8)==b'\x89PNG\r\n\x1a\n',file
        stream.seek(16)
        result=struct.unpack('>IIBB', stream.read(10))
        stream.seek(-8,2)
        assert stream.read(8)==b'IEND\xaeB\x60\x82',file
        return result
def width(s):
    return 1920 if s['keys'] else 2208 if s['short'] in ('Pipes','Nave') else 2304
def relative(s,f):
    return ('manuals/K_%04d.png'%f) if s['keys'] else ('church/'+s['short']+'.png')
def scale(s,f):
    if s['keys']:return 1.
    ticks=lens[s['short']+str(s['i'])]
    return (1920./width(s))*(ticks[f-s['first']]/ticks[0])
def fade(t):
    return .5-.5*math.cos(math.pi*min(1.,max(0.,t)))
def opacity(s,f):
    n=s['blend']
    if n and f<=s['start']+n:return fade((f-s['first'])/(2*n))
    if s['i']==len(shots) and f>=CLOSE:return fade((TOTAL-f)/(TOTAL-CLOSE))
    return 1.
def track(s):
    return 4 if s['blend'] else 3
def active(f):
    return [s for s in shots if s['first']<=f<=s['last']]
def raw_frame(f):
    # A single opaque keyboard plate with an identity transform has exactly its source pixels.
    r=active(f)
    if len(r)==1 and r[0]['keys'] and opacity(r[0],f)==1.:return relative(r[0],f)
    return None
def check_timeline():
    assert len(shots)==23 and sum(s['blend']>0 for s in shots)==10
    assert shots[0]['first']==1 and shots[-1]['last']==TOTAL
    assert len(set(s['short'] for s in shots if not s['keys']))==9
    assert sum(s['last']-s['first']+1 for s in shots if s['keys'])==4777
    for f in range(1,TOTAL+1):
        items=active(f)
        assert 0<len(items)<=2 and len(set(track(s) for s in items))==len(items)
        if len(items)>1:
            assert track(items[0])<track(items[1])
            assert items[1]['blend'] and opacity(items[0],f)==1.
        if f<CLOSE and len(items)==1:assert opacity(items[0],f)==1.
        for s in items:
            assert 1920-.01<=width(s)*scale(s,f)<=1920*1.031
    assert opacity(shots[-1],TOTAL)==0
if __name__=='__main__':
    check_timeline()
    print('Timeline OK.',TOTAL,'frames.',sum(raw_frame(f) is not None for f in range(1,TOTAL+1)),'direct frames.')
