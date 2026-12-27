from base import *
import json
D=json.load(open('right_hand.json'))
H=np.array(D['faces'])
from collections import defaultdict
UV=np.array(D['uv'])
FU=np.array(D['face_uv'])
def islands(F):
 g=defaultdict(list)
 for i,p in enumerate(F):
  for j in p:g[j].append(i)
 seen=set();groups=[]
 for v,p in enumerate(F):
  if v in seen: continue
  group=set(); q=[v]
  while q:
   i=q.pop()
   if i in seen:continue
   seen.add(i)
   group.add(i)
   q+=[j for k in F[i] for j in g[k] if j not in seen]
  groups.append(sorted(group))
 return sorted(groups,key=len, reverse=True)
groups=islands(FU)
print(len(groups))
for group in groups[:30]:
 ids=FU[group]
 print(len(group),group[:2],UV[ids].min(axis=(0,1)),UV[ids].max(axis=(0,1)),Q[H[group]].mean(axis=(0,1)))
group=json.load(open('groups.json'))
def distal(f):
 pts=[i for i,w in group['finger%d-3.R'%(f+1)] if w>=.3]
 center=B[f,3]
 y=unit(center-B[f,2])
 z=np.array([-1,.15,.2]) if f==0 else [0,0,1]
 x=unit(np.cross(y,z));z=unit(np.cross(x,y))
 R=np.stack([x,y,z]); loc=(Q-center)@R.T
 return pts,loc,R
if __name__=='__main__':
 pts,loc,R=distal(2)
 for i in sorted(pts,key=lambda i:loc[i,1]):
  a,b,c=loc[i]
  if c<-1:continue
  print('%4d  %6.2f %6.2f %6.2f  %s'%(i,a,b,c,str(np.where((H==i).any(axis=1))[0].tolist())))
