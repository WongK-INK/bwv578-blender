"""Bach Gesellschaft 38 (1891), p.117, bar 17 beat 3 onward, time in sixteenths."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
rows=json.loads((ROOT/'score'/'BWV578_17b3_21b2_v2.json').read_text(encoding='utf-8-sig'))
R={0:0,2:2,4:1,6:2,8:3,9:4,10:3,11:2,12:1,13:0,14:2,15:1,16:2,20:4,24:0,30:2}
left=[0,1,2,0,1,2,3,1, 1,1,4,4,2,2,1,1, 2,1,2,1,1,1,1,2, 0,1,1,0,1,2,3,4, 2,0,1,0,4,0,1,0, 3,0,1,0,4,0,1,0, 1,3,4,3,1,3,4,3, 0,3,4,3,1,3,4,3]
music=[]
notes={'R':[],'L':[]}
for t,d,n,part in rows:
    side=part[0]
    tr=(side=='L' and t==20) or (side=='R' and t==32)
    count=(6 if side=='L' else 48) if tr else 1
    for i in range(count):
        p=n
        if tr:
            p=(69 if side=='L' else 82) if i%2==0 else n
            digit=([0,1] if side=='L' else [3,2])[i%2]
        elif side=='R': digit=R[t]
        elif side=='L': digit=left[int(t)] if t!=23.5 else 1
        onset=.10+.15*(t+d*i/count)
        release=onset+.15*d/count-min(.022,.15*d/count*.112)
        manual=dict(R='Manual_II',L='Manual_I',P='Pedal')[side]
        music.append([round(onset,7),round(release,7),p,manual])
        if side!='P':
            notes[side].append((onset*30+1,release*30+1,p,digit))
if __name__=='__main__':
    (ROOT/'registration.json').write_text(json.dumps(sorted(music),indent=1))
    print(len(music))

