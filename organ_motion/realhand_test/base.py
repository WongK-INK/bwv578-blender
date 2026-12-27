from collections import defaultdict
f=defaultdict(list)
v=[]
uv=[]
for line in open('makehuman-base.obj'):
 a=line.split()
 if not a: continue
 if a[0]=='v':v.append([float(z) for z in a[1:]])
 if a[0]=='vt':uv.append([float(z) for z in a[1:]])
 if a[0]=='g':g=a[1]
 if a[0]=='f':f[g].append([(int(z.split('/')[0])-1,int(z.split('/')[1])-1 if '/' in z else 0) for z in a[1:]])
def mean(g):
 pts=set(i for poly in f[g] for i,_ in poly)
 return tuple(sum(v[i][j] for i in pts)/len(pts) for j in range(3))
import numpy as np
V=np.array(v)
uv=np.array(uv)
def unit(a):return a/np.linalg.norm(a)
W=np.asarray(mean('joint-r-hand'))
J=np.array([[mean('joint-r-finger-%s-%s'%(i,j)) for j in range(1,5)] for i in range(1,6)])
Y=unit(J[1:,0,:].mean(axis=0)-W)
Z=unit(np.cross(J[-1,0]-J[1,0],Y))
X=unit(np.cross(Y,Z))
M=np.stack([X,Y,Z],axis=0)
P=np.round((V-W)@M.T*100,5)
B=np.round((J-W)@M.T*100,5)
faces=f['body']
from collections import deque
def extract():
 idx={i for face in faces for i,u in face if P[i,1]>=-40}
 adj=defaultdict(set)
 for face in faces:
  for i,u in face:
   for j,v in face:
    if i in idx and j in idx:adj[i].add(j)
 seen=set()
 q=deque([min(idx,key=lambda i: np.linalg.norm(P[i]-B[1,0]))])
 while q:
  i=q.popleft()
  if i in seen:continue
  seen.add(i)
  q.extend(j for j in adj[i] if j not in seen)
 return seen
seen=extract()
F=[face for face in faces if all(i in seen for i,u in face)]
idx=sorted(set(i for face in F for i,u in face))
Q=P[idx]
