"""Read-only inventory and throughput check for the current render job."""
import shutil,time,sys,datetime,os,statistics
from collections import defaultdict
from timeline import *
from pathlib import Path
pretty=lambda v:'%02dh%02dm'%(v/3600,v%3600/60)
def monitor(out=D/'frames'):
    missing=defaultdict(list)
    stats=[];all_bytes=0;now=time.time()
    for s in shots:
        kind=area(s);i=s['i']
        files={p.name:p.stat() for p in (out/('S%02d'%i)).glob('*.png')}
        if not files:missing[kind].append((i,s['last']-s['first']+1));continue
        gaps=[]
        for f in range(s['first'],s['last']+1):
            name='%04d.png'%f
            if name in files and files[name].st_size>21000:
                rec=files[name];stats.append((rec.st_mtime,i,f,kind))
                all_bytes+=rec.st_size
            else:gaps.append(f)
        if gaps:missing[kind].append((i,len(gaps)))
    n=sum(num for parts in missing.values() for i,num in parts)
    assert len(stats)+n==7512
    print('RENDER',len(stats),'/',7512,'(%.1f%%)'%(len(stats)/75.12),n,'remaining.',round(all_bytes/2**30,2),'GiB. Free D:',round(shutil.disk_usage(D).free/2**30,1),'GiB')
    stats.sort();est=0
    for kind in ('console','hall','square','chest'):
        pending=missing[kind]
        times=[r for r in stats if r[3]==kind]
        if not pending and not times:continue
        dt=[b[0]-a[0] for a,b in zip(times,times[1:]) if a[1]==b[1]]
        med=statistics.median(dt[-120:]) if dt else 0
        remain=sum(n for i,n in pending)
        rate=med or {'console':9.25,'hall':12.5,'square':9.5,'chest':5}[kind]
        est+=remain*rate
        print(kind,'done',len(times),'left',remain,'median %.2fs'%med, 'remaining',pretty(remain*rate),pending if len(pending)<10 else 'shots remaining: '+str(len(pending)))
    if stats:
        end,i,f,k=stats[-1];current=[t for t,q,_,_ in stats if q==i]
        print('S%02d f%04d'%(i,f),'age %.1fs'%(now-end),'recent seconds/frame',[round(b-a,1) for a,b in zip(current[-7:],current[-6:])] if len(current)>6 else [],'estimate',pretty(est),'after current time')
    for name in sys.argv[1:]:
        l=D/'logs'/(name+'.log')
        if l.exists():
            txt=l.read_text(encoding='utf8',errors='ignore').splitlines()
            print(name,txt[-1][:200])
            issues=[a[:214] for a in txt if any(t in a.lower() for t in ['exception','traceback','error:','shadow pool','shadow buffer full','out of memory','warning:'])]
            if issues:print('ISSUES',len(issues),issues[-3:])
if __name__=='__main__':monitor()
