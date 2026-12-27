"""Write and independently read back a 3-division MIDI performance with conductor track.
The one-beat pre-roll leaves the first note of the piece on a downbeat. Time map
resolution is one sixteenth at 10080 PPQ. The score and final audio are in music.py and restoration.py.
"""
import bisect, json, math, struct
from pathlib import Path
from music import DURATION,LEAD,CLOCK,D,units,parse,render
PPQ=10080
START=PPQ
FINAL=START+272*PPQ
STOP=FINAL+6*PPQ
DIVISIONS=['Manual_I','Manual_II','Pedal']
def varlen(v):
    assert 0<=v<=0x0fffffff
    data=[v&127]
    while v>127:
        v>>=7;data.insert(0,128|(v&127))
    return bytes(data)
def track(events):
    end=0;k=bytearray()
    for t,priority,message in sorted(events+[(STOP,100,b'\xff\x2f\x00')]):
        k+=varlen(t-end)+message
        end=t
    return b'MTrk'+struct.pack('>I',len(k))+k
def word(kind,txt):
    b=txt.encode('ascii')
    return bytes([255,kind])+varlen(len(b))+b
def tempo(us):
    return bytes([255,81,3])+us.to_bytes(3,'big')
def make(notes):
    clock=[(0,0,word(3,'J.S. Bach | Fugue in G minor BWV 578 | BGA 38 (1891)')),
           (0,1,tempo(round(LEAD*1e6))),(0,2,bytes([255,88,4,1,2,24,8])),
           (0,3,word(6,'Pre-roll | 0.8s')),
           (START,2,bytes([255,88,4,4,2,24,8])),(START,3,bytes([255,89,2,254,1]))]
    now=LEAD*1e6
    for i,t in enumerate(CLOCK[1:]):
        us=round(4*(t*1e6-now))
        clock.append((START+i*(PPQ//4),1,tempo(us)))
        now+=.25*us
    assert abs(now-CLOCK[-1]*1e6)<1.
    for i in (1,6,12,17,22,25,32,35,41,45,51,54,58,63,66,68):
        clock.append((START+(i-1)*4*PPQ,6,word(6,'Measure %02d'%i)))
    clock.append((FINAL,1,tempo(round(1e6*(DURATION-CLOCK[-1])/6))))
    clock.append((FINAL,2,word(6,'Organ release')))
    data=b'MThd'+struct.pack('>IHHH',6,1,4,PPQ)+track(clock)
    for i,group in enumerate(DIVISIONS):
        rows=[(0,0,word(3,group)),(0,1,bytes([192+i,19]))]
        for start,end,n,g in notes:
            if g!=group:continue
            for t,kind in [(start,144),(end,128)]:
                tick=START+round(units(t)*PPQ/4)
                rows.append((tick,kind,bytes([kind+i,n,91 if kind==144 else 0])))
        data+=track(rows)
    return data
def decode(b):
    def unpack(x):return int.from_bytes(x,'big')
    def get():
        nonlocal j
        v=0;z=128
        while z&128:
            z=b[j];j+=1;v=(v<<7)|(z&127)
        return v
    assert b[:4]==b'MThd'
    N,div=struct.unpack('>HH',b[10:14])
    j=14
    timing=[];at=[]
    for track_i in range(N):
        assert b[j:j+4]==b'MTrk';end=j+8+unpack(b[j+4:j+8]);j+=8;tick=0
        while j<end:
            tick+=get()
            status=b[j];j+=1
            if status==255:
                ty=b[j];j+=1;length=get()
                if ty==81:timing.append((tick,unpack(b[j:j+length])))
                if ty==47:assert tick==STOP
                j+=length
            elif status&240==192:j+=1
            elif status&240 in (128,144):
                ch=status&15
                assert ch+1==track_i
                at.append((tick,ch,b[j],status&240))
                j+=2
            else:raise ValueError(status)
        assert j==end
    assert j==len(b)
    tempos=sorted(timing);times=[];now=0;last=0;rate=500000
    for tick,rate_next in tempos:
        now+=(tick-last)*rate/(div*1e6);times.append((tick,now,rate_next));last=tick;rate=rate_next
    def seconds(t):
        i=bisect.bisect_right(tempos,(t,99999999))-1
        tick,begin,micros=times[i]
        return begin+(t-tick)*micros/(div*1e6)
    active={};notes=[]
    for t,ch,pitch,kind in sorted(at):
        key=(ch,pitch)
        if kind==144:
            assert key not in active
            active[key]=seconds(t)
        else:notes.append([active.pop(key),seconds(t),pitch,DIVISIONS[ch]])
    assert not active and abs(seconds(STOP)-DURATION)<.00001
    return notes
def verify(path,notes):
    items=decode(path.read_bytes())
    by_key=lambda n:(n[3],n[2],n[0])
    assert len(items)==len(notes)
    worst=0.
    for a,b in zip(sorted(notes,key=by_key),sorted(items,key=by_key)):
        assert a[2:]==b[2:]
        worst=max(worst,abs(a[0]-b[0]),abs(a[1]-b[1]))
    assert worst<.0001,worst
    print('MIDI round-trip OK:',len(items),'notes in three divisions,',DURATION,'seconds. Max error %.5f ms'%(worst*1000))
if __name__=='__main__':
    path=D/'BWV578_Principale.mid'
    notes=json.loads((D/'registration.json').read_text())
    path.write_bytes(make(notes));verify(path,notes)

