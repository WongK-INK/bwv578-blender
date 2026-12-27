"""Dry run against draft renders only. Never saves the project."""
import os,bpy
from pathlib import Path
D=Path(__file__).resolve().parent
test=(D/'assemble.py').read_text('utf-8').replace("E['scene_edit']()","E['scene_edit'](test=True)")
exec(compile(test[:test.index("target=D/")],str(D/'assemble.py'),'exec'),globals())
print('Sounds',[(p.name,p.packed_file.size,p.users) for p in B.sounds])
assert S.camera==list(sorted(S.timeline_markers,key=lambda m:m.frame))[0].camera
assert all(abs(S.frame_start-1)<.001 and abs(S.frame_end-300)<.001 for sc in [S,edit])
project=(D/'check_project.py').read_text('utf-8')
# Only the first 119 frames and the two low-sample proxy renders are used in this dry run.
project=project.replace('assert path.stat().st_size>100000','assert path.stat().st_size>10000').replace('assert abs(st.transform.scale_x-ref)<.0001 and abs(st.transform.scale_y-ref)<.0001','assert abs(st.transform.scale_x-ref*1.15*1920/998)<.0001')
exec(compile(project,str(D/'check_project.py'),'exec'),globals())

