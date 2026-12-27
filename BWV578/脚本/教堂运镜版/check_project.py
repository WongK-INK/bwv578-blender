"""Verify a saved 01–06 assembly, including the linked scenes and the 40 source strips.
Run in Blender 5.3 on the actual .blend. Set BWV_MEDIA to its media root.
The development-only BWV_MODE=prefit checks the edit before the render ends.
"""
import os,bpy,sys,json,wave,collections,math
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from cameras import B,S,get_keys,curves,read,write
from timeline import *
from organ_midi import verify
from music import parse,render
import music
M=Path(os.getenv('BWV_MEDIA',str(D))).resolve()
mode=os.getenv('BWV_MODE','final')
assert mode in ('prefit','final')
def path(p):return Path(bpy.path.abspath(p)).resolve()
def assets():
    music.score=M/'score'
    ev=read('registration.json')
    assert [[x[p] for p in ('start','end','pitch','group')] for x in render(parse())]==ev
    verify(M/'BWV578_Principale.mid',ev)
    assert len(B.scenes)==6 and len(B.sounds)==1
    snd=B.sounds[0]
    assert snd.filepath.startswith('//') and path(snd.filepath)==M/TRACK,(snd.filepath,path(snd.filepath),M/TRACK)
    assert snd.packed_file and snd.packed_file.data==(M/TRACK).read_bytes()
    with wave.open(str(M/TRACK)) as r:
        assert (r.getsampwidth(),r.getframerate(),r.getnchannels(),r.getnframes())==(2,48000,2,1600*TOTAL)
    imgs=[i for i in B.images if i.filepath];assert len(imgs)==5
    assert sorted(path(i.filepath).name for i in imgs)==['page-%d.png'%q for q in range(1,6)]
    for i in imgs:
        p=path(i.filepath)
        assert p.parent==M/'score' and i.filepath.startswith('//') and i.packed_file and i.packed_file.data==p.read_bytes()
    counts=[40,40,26,9,1,4]
    for index,sc in enumerate(sorted(B.scenes,key=lambda q:q.name)):
        assert sc.name.startswith('%02d'%(index+1)) and sc.sync_mode=='FRAME_DROP'
        assert len(sc.timeline_markers)==counts[index],sc.name
        assert sc.frame_start==1 and sc.frame_end==TOTAL and sc.frame_step==1 and not sc.use_preview_range
        r=sc.render
        assert not r.use_overwrite and r.filepath.replace('\\','/').startswith('//../渲染/'),(sc.name,r.filepath)
        assert (r.resolution_x,r.resolution_y,r.resolution_percentage)==(1920,1080,100)
        assert r.fps==FPS and r.fps_base==1. and r.use_sequencer==(index==1)
        if index==3:assert sc.eevee.shadow_pool_size=='2048',sc.eevee.shadow_pool_size
        sound=[st for st in sc.sequence_editor.strips if st.type=='SOUND']
        assert len(sound)==1 and sc.use_audio
        st=sound[0]
        assert st.sound==snd and st.channel==1 and st.volume==1. and not st.mute
        assert st.left_handle==1 and st.right_handle==TOTAL+1
        if index==1:continue
        assert r.use_compositing
        rr=[n for n in sc.compositing_node_group.nodes if n.type=='R_LAYERS']
        assert len(rr)==1 and rr[0].scene==sc
        items=[s for s in shots if index==0 or area(s)==sc['制作区域']]
        marks=sorted(sc.timeline_markers,key=lambda m:m.frame)
        for s,m in zip(items,marks,strict=True):
            assert s['start']==m.frame and m.camera.name.startswith('%02d'%s['i'])
            assert m.camera==B.collections['Cameras'].objects.get(m.name)
        print('SAVED SCENE',sc.name,len(sc.objects),'objects',len(marks),'marks',flush=True)
    assert S.name.startswith('01') and bpy.context.scene==S and S.frame_current==1
    return dict(scenes=len(B.scenes),separate_render_stages=4,samples=1600*TOTAL,score_pages=len(imgs),score_onsets=len(ev))
def edit():
    sc=next(q for q in B.scenes if q.name.startswith('02'))
    bpy.context.window.scene=sc
    clips=sorted((s for s in sc.sequence_editor.strips if s.type=='IMAGE'),key=lambda s:s.left_handle)
    assert len(clips)==len(shots)
    markers=sorted(sc.timeline_markers,key=lambda m:m.frame)
    assert all(m.frame==s['start'] for m,s in zip(markers,shots))
    base=[s for s in sc.sequence_editor.strips if s.type=='COLOR']
    assert len(base)==1 and base[0].left_handle==1 and base[0].right_handle==TOTAL+1
    assert base[0].channel==2 and sum(base[0].color)==0.
    paths=set();checked=0;tick=0;maxerr=0.
    for s,st in zip(shots,clips,strict=True):
        assert st.left_handle==s['first'] and st.right_handle==s['last']+1
        assert st.channel==track(s) and not st.mute and st.directory.startswith('//')
        assert st.blend_type==('ALPHA_OVER' if s['blend'] else 'REPLACE')
        assert st.name.startswith('%02d'%s['i']) and len(st.elements)==s['last']-s['first']+1
        folder=path(st.directory)
        for i,el in enumerate(st.elements):
            f=s['first']+i;p=folder/el.filename
            assert p==M/relative(s,f),(f,p,M/relative(s,f))
            paths.add(p)
            if mode=='final' or p.is_file():
                assert dimensions(p)==(1920,1080,8,2),p
                checked+=1
            sc.frame_set(f)
            t=st.transform
            assert (t.scale_x,t.scale_y,t.offset_x,t.offset_y,t.rotation)==(1.,1.,0.,0.,0.)
            assert not st.use_flip_x and not st.use_flip_y
            err=abs(st.blend_alpha-opacity(s,f));maxerr=max(maxerr,err)
            assert err<.00001,(s['i'],f,st.blend_alpha,opacity(s,f))
            tick+=1
        if s['i']%10==0:print('VSE',s['i'],'shots',tick,'source frames verified',flush=True)
    assert len(paths)==tick==7512
    if mode=='final':assert checked==7512
    sc.frame_set(1);bpy.context.window.scene=S;S.frame_set(1)
    return dict(unique_frame_paths=len(paths),source_pngs_checked=checked,native_scale=True,dissolves=11,direct_cuts=28,opacity_error=maxerr)
def main():
    check_timeline()
    result=dict(mode=mode,assets=assets(),edit=edit())
    if os.getenv('MODEL','yes')=='yes':
        from movement import check
        result['motion']=check()
    S.frame_set(1)
    print('PROJECT OK',mode,len(result),flush=True)
    write(os.getenv('REPORT','qa/check_'+mode+'.json'),result)
if __name__=='__main__':main()
