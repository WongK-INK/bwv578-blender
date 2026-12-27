from base import *
import json
from pathlib import Path
old_to_new={i:k for k,i in enumerate(idx)}
uv_used=sorted({u for poly in F for i,u in poly})
uv_id={u:k for k,u in enumerate(uv_used)}
with open("right_hand.obj","w",encoding="utf8") as out:
 out.write("# MakeHuman hm08, CC0 2020 | right hand, origin wrist, millimetres, x pinky y fingertips z dorsum\no RightHand\n")
 for x,y,z in Q:out.write(f"v {x:.5f} {y:.5f} {z:.5f}\n")
 for u in uv_used:out.write("vt %.7f %.7f\n"%tuple(uv[u][:2]))
 for poly in F:out.write("f "+" ".join(f"{old_to_new[i]+1}/{uv_id[u]+1}" for i,u in poly)+"\n")
weights=json.load(open("default_weights.mhw"))["weights"]
groups={k:[[old_to_new[i],w] for i,w in values if i in old_to_new] for k,values in weights.items()}
groups={k:vs for k,vs in groups.items() if vs}
w_by_vid=[{} for v in idx]
for name,group in groups.items():
 for i,w in group:w_by_vid[i][name]=w
s=np.array([sum(v.values()) for v in w_by_vid]);print(groups.keys(),s.min(),s.max(),np.sum(s<.95),len(F))
meta=dict(vertices=Q.tolist(),faces=[[old_to_new[i] for i,u in p] for p in F],uv=uv[uv_used,:2].tolist(),face_uv=[[uv_id[u] for i,u in p] for p in F],joints=B.tolist(),wrist=[0,0,0],weights=w_by_vid,source_indices=idx)
meta['joint_names']=[['CMC','MCP','IP','tip']]+[['MCP','PIP','DIP','tip'] for _ in range(4)]
for key,p in [('wrist.R','joint-r-hand'),('palm2','joint-r-hand-2'),('palm3','joint-r-hand-3'),('elbow','joint-r-elbow')]:meta[key]=np.round((np.asarray(mean(p))-W)@M.T*100,5).tolist()
Path('right_hand.json').write_text(json.dumps(meta,separators=(',',':')))
Path('groups.json').write_text(json.dumps(groups,separators=(',',':')))
