"""BGA XXXVIII (1891), no. XVIII, pp. 116-120. Text to a common performance clock.
Units are written sixteenths. b and e stand for the signature flats; n cancels them.
The source, not a reference recording, defines the four voices and ties.
"""
from pathlib import Path
import json, re, math, collections, bisect
D=Path(__file__).resolve().parent
score=D/'score'
groups={'s':'Manual_II','a':'Manual_I','t':'Manual_I','p':'Pedal'}
LOW={'Manual_II':36,'Manual_I':36,'Pedal':36}
HIGH={'Manual_II':96,'Manual_I':96,'Pedal':65}
def decode(name):
    if name=='r':return None
    let,acc,oct=re.fullmatch(r'([a-g])([bn#]?)([1-6])',name).groups()
    natural={'c':0,'d':2,'e':4,'f':5,'g':7,'a':9,'b':11}[let]
    return 12*(int(oct)+1)+natural+{'b':-1,'n':0,'#':1,'':-int(let in 'eb')}[acc]
def parse():
    bars={}
    for page in range(116,121):
        for line in (score/f'p{page}.txt').read_text(encoding='utf8').splitlines():
            if not line or line.startswith('#'):continue
            if line.isdigit():
                m=int(line);assert m==len(bars)+1,m
                bars[m]={};continue
            part,*tokens=line.split()
            assert part in groups and part not in bars[m]
            events=bars[m][part]=[]
            u=0.
            for tok in tokens:
                main,_,orn=tok.partition('^')
                tie=main.startswith('~')
                name,_,dur=main.lstrip('~').partition(':')
                dur=float(dur or 1)
                n=decode(name)
                if n is not None:
                    pitchIndex=int(name[-1])*7+'cdefgab'.index(name[0])
                    assert LOW[groups[part]]<=n<=HIGH[groups[part]],(m,part,n,tok)
                    events.append(dict(u=u,beg=(m-1)*16+u,note=n,diatonic=pitchIndex,part=part,
                                  length=dur,tie=tie,bar=m,token=tok,trill=decode(orn or 'r')))
                u+=dur
            assert u==16,(m,part,u,tokens)
    assert len(bars)==68
    return bars
def tied(bars):
    notes=[]; last={}
    for m,bar in bars.items():
        for part,row in bar.items():
            for n in row:
                if n['tie']:
                    a=last[part]
                    assert a['note']==n['note'] and a['beg']+a['length']==n['beg'] and not n['trill'],(a,n)
                    a['length']+=n['length']
                else:
                    last[part]=n.copy();notes.append(last[part])
    return notes
LEAD=.80
# Slower full performance requested after the preview. The last two bars before
# the fermata ease out over an additional quarter, then the final G adds 2 s.
BPM=70
QUARTER=60./BPM
# Small, continuous agogic arches at the subject entries and cadences.
# Measure, beat, amount of breathing (relative). No independently jittered voices.
PHRASES=[(1,1,1),(6,1,.90),(9,1,.69),(12,3,.85),(17,3,1.0),(22,1,.75),
         (25,1,1.0),(28,1,.75),(32,1,.85),(35,1,.86),(38,1,.67),(41,1,1.0),
         (45,3,1.0),(48,1,.80),(51,1,.84),(55,1,1.0),(58,1,.70),(61,1,.68),
         (63,3,.91),(66,1,.78),(68,1,1)]
STARTS=[(m-1)*16+(beat-1)*4 for m,beat,_ in PHRASES]
def ticktime(u):
    r=min(1.,max(0.,(u-65*16)/32))
    base=LEAD+u*(QUARTER/4)+QUARTER*r**3+2.*max(0.,(u-67*16)/16)
    j=bisect.bisect_right(STARTS,u)-1
    if j<0 or j>=len(STARTS)-2:return base
    t=STARTS[j];length=STARTS[j+1]-t;p=(u-t)/length
    wave=math.sin(2.*math.pi*p)*.00295-.0085*math.sin(math.pi*p)**2*p
    return base+min(length,64)*QUARTER/4*PHRASES[j][2]*wave
CLOCK=[ticktime(u) for u in range(1089)]
def time(u):
    i=int(u)
    if i==1088:return CLOCK[-1]
    return CLOCK[i]+(CLOCK[i+1]-CLOCK[i])*(u-i)
def units(seconds):
    i=min(1087,max(0,bisect.bisect_right(CLOCK,seconds)-1))
    return i+(seconds-CLOCK[i])/(CLOCK[i+1]-CLOCK[i])
def separation(n,u,sec):
    # Slightly detached speaking articulation. Keep stepwise lines singing through
    # the room, give repeated notes clear key lift and let cadences breathe.
    if n['bar']==68:return 0.
    if n['trill']:return min(.022,sec*.105)
    if n['part']=='p':return min(.060,sec*.099)
    key=(n['part'],u)
    gap=min(.078,.107*sec)
    if n['length']>=8:gap=min(.068,.08*sec)
    if n['length']==1:gap=.0245 if (u%4 in (0,2)) else .028
    if n['length']<1:gap=.0125
    if n['length']>=2 and u%4==2:gap+=.010
    if n['length']>=2 and n['bar']<6:gap+=.009
    if (u+n['length']) in STARTS and n['length']>=1:gap+=.014
    return gap
DURATION=242.2
assert abs(DURATION-time(68*16)-5.4)<1.e-7
FPS=30
TOTAL=round(FPS*DURATION)
def division(n):
    # Choir voices crossing between staves in the old print. Where the left hand carries
    # the tenor on I, share II with the soprano for the inner part. See mm. 58–61.
    u=n['beg']
    # Carry longer notes on a single manual. Transfer the alto with the figures, at
    # rests or shared heads, so that every simultaneous grip fits within a tenth.
    if n['part']=='a' and (196<=u<216 or 233<=u<256 or 336<=u<400 or 542<=u<576 or
                           924<=u<926 or u in (942,950) or 958<=u<1030):
        return 'Manual_II'
    return groups[n['part']]
def render(bars):
    events=[]; prior={}
    for n in tied(bars):
        start=n['beg'];count=1;length=n['length'];orn=n['trill']
        # At mm. 21 & 45 the last principal of a long trill resolves over a tied sixteenth.
        extension=0
        if orn:
            assert length in [3,33],n
            if length>3:extension=1
            count=6 if length==3 else 48
        d=(length-extension)/count
        for j in range(count):
            k=n['part'];pitch=orn if orn and j%2==0 else n['note']
            u=start+j*d
            b=u+d
            if j==count-1:b+=extension
            onset=time(u);end=time(b)
            release=end-separation(n,u,end-onset)
            g=division(n)
            if n['bar']==68:release=end
            events.append(dict(start=round(onset,7),end=round(release,7),pitch=pitch,group=g,bar=n['bar'],part=k,
                                clock=round(u,8),duration=round(b-u,8),ornament=bool(orn)))
    events.sort(key=lambda ev:(ev['start'],ev['end'],ev['pitch'],ev['group']))
    performed=[]
    for e in events:
        ix=(e['group'],e['pitch'])
        if ix in prior and prior[ix]['end']>e['start']:
            p=prior[ix]
            assert (p['bar'],p['clock'],ix) in [(58,926,('Manual_I',50)),(59,942,('Manual_II',65)),(60,950,('Manual_II',67)),(60,958,('Manual_II',69))] and p['clock']==e['clock'],(p,e)
            # Two stems share a single engraved head. The longer note determines the release.
            p['end']=max(p['end'],e['end']);p['duration']=max(p['duration'],e['duration']);p['part']+=e['part']
            continue
        prior[ix]=e
        performed.append(e)
    for g in ('Manual_I','Manual_II'):
        previous=[]
        for e in (e for e in performed if e['group']==g):
            previous=[n for n in previous if n['end']>e['start']]
            assert all(abs(e['pitch']-n['pitch'])<=15 for n in previous),(e,previous)
            previous.append(e)
    return performed
def preview(reg):
    # Compare the new performance to the V2 excerpt in score time, allowing the
    # slower tempo and the held resolution to the last trill outside the excerpt.
    src=score/'preview.json'
    if not src.exists():src=D.parent/'maestoso'/'registration.json'
    prev=json.loads(src.read_text(encoding='utf-8-sig'))
    origin=time(16*16+8)
    seen=sorted([[round((units(a)-264)*.15+.1,6),n,g] for a,b,n,g in reg if origin-1.e-6<=a<time(328)-1e-5])
    print('matching notes in preview',len(prev),len(seen))
    assert len(prev)==len(seen)==159
    assert sorted([[round(a,6),n,g] for a,b,n,g in prev])==seen
def write(path,items):
    path.write_text(json.dumps(items,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':
    bars=parse()
    ev=render(bars)
    print('engraved',sum(len(row) for bar in bars.values() for row in bar.values()),'tied',len(tied(bars)))
    print('performance', len(ev),collections.Counter(v['group'] for v in ev))
    reg=[[v[k] for k in ('start','end','pitch','group')] for v in ev]
    preview(reg)
    write(D/'registration.json',reg)
    write(score/'performance.json',ev)
    print('piece',round(time(68*16),4),'duration',DURATION,'frames',TOTAL)
