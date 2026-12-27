from nails import *
degree=np.bincount(H.ravel());adj=defaultdict(set)
for face in H:
 for i,j in zip(face,np.roll(face,1)):
  adj[i].add(j);adj[j].add(i)
def hops(k):
 d={k:0};q=deque([k])
 while q:
  i=q.popleft()
  for j in adj[i]:
   if j not in d:q.append(j);d[j]=d[i]+1
 return np.array([d[i] for i in range(len(Q))])
data=[]
for i in range(5):
 pts,loc,R=distal(i)
 corners=[k for k in pts if degree[k]==3 and loc[k,1]>-18]
 a,b,c,d=[hops(j) for j in corners]
 m=(a+c<=a[corners[2]])&(b+d<=b[corners[3]])
 core=np.where(m[H].all(axis=1))[0]
 print(i,core,len(core))
 print('uv',UV[FU[core]].mean(axis=(0,1)), 'centroid',Q[H[core]].mean(axis=(0,1)))
 data.append(dict(faces=core.tolist(),corners=corners,center=Q[H[core]].mean(axis=(0,1)).tolist(),vertices=np.where(m)[0].tolist()))
open("nail_regions.json","w").write(json.dumps(data))
