"""Timebase for the travelling-camera cut. All sources are independent 3D renders at native resolution."""
from cut import *
from math import pi,cos
import struct
shots=SHOTS
TRACK='BWV578_Principale.wav'
CLOSE=TOTAL-35
def dimensions(p):
    with p.open('rb') as f:
        assert f.read(8)==b'\x89PNG\r\n\x1a\n'
        f.seek(16);dims=struct.unpack('>IIBB',f.read(10))
        f.seek(-8,2);assert f.read(8)==b'IEND\xaeB\x60\x82'
        return dims
def relative(s,f):return 'frames/'+fn(s,f)
def active(f):return [s for s in shots if s['first']<=f<=s['last']]
def track(s):return 4 if s['blend'] else 3
def width(s):return 1920
def fade(t):return .5-.5*cos(pi*max(0.,min(1.,t)))
def opacity(s,f):
    n=s['blend']
    if n and f<=s['start']+n:return fade((f-s['first'])/(n*2))
    if s['i']==len(shots) and f>=CLOSE:return fade((TOTAL-f)/(TOTAL-CLOSE))
    return 1.
def raw_frame(f):
    slots=active(f)
    if len(slots)==1 and opacity(slots[0],f)==1.:return relative(slots[0],f)
    return None
def check_timeline():
    assert len(shots)==40 and len([s for s in shots if s['blend']])==11
    assert shots[0]['first']==1 and shots[-1]['last']==TOTAL
    assert sum(s['last']+1-s['first'] for s in shots)==7512
    for f in range(1,TOTAL+1):
        slots=active(f)
        assert 1<=len(slots)<=2
        if len(slots)==2:assert track(slots[0])<track(slots[1]) and opacity(slots[0],f)==1.
        elif f<CLOSE:assert opacity(slots[0],f)==1.
    assert opacity(shots[-1],TOTAL)==0
if __name__=='__main__':
    check_timeline()
    print('VSE blend frames:',sum(raw_frame(f) is None for f in range(1,TOTAL+1)))
