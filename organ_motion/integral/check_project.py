"""Check the saved/reopened 3D and VSE scenes and their actual media, including portable links.
Set BWV_MODE to play, trial or prefit only when testing. Final release must use final mode.
"""
import bpy,json,math,os,sys,wave
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from timeline import shots,TRACK,TOTAL,FPS,DURATION,scale,opacity,dimensions,track,width,relative,check_timeline
from stage import B,S
from validate_model import check_model
from organ_midi import verify
M=Path(os.getenv('BWV_MEDIA',str(D))).resolve()
mode=os.getenv('BWV_MODE','final')
assert mode in ('play','trial','prefit','final')
def path(p):
    return Path(bpy.path.abspath(p)).resolve()
def verify_source():
    expected=(M/TRACK).read_bytes()
    assert len(B.sounds) in (1,2)
    for snd in B.sounds:
        assert snd.packed_file and snd.packed_file.data==expected
        assert path(snd.filepath)==M/TRACK,(snd.filepath,path(snd.filepath),M)
        assert snd.filepath.startswith('//') or mode=='trial'
    with wave.open(str(M/TRACK)) as f:
        assert f.getnchannels()==2 and f.getframerate()==48000
        assert f.getsampwidth()==2 and f.getnframes()==TOTAL*1600
    images=[im for im in B.images if im.filepath]
    assert len(images)==5,len(images)
    files=[]
    for im in images:
        p=path(im.filepath)
        assert p.parent==M/'score' and im.packed_file and im.packed_file.data==p.read_bytes()
        files.append(p.name)
        assert im.filepath.startswith('//') or mode=='trial'
    assert sorted(files)==['page-%d.png'%i for i in range(1,6)]
    assert len(B.scenes)==(1 if mode=='play' else 2)
    for sc in B.scenes:
        audio=[s for s in sc.sequence_editor.strips if s.type=='SOUND']
        assert len(audio)==1 and sc.use_audio and sc.render.fps==FPS and sc.render.fps_base==1
        st=audio[0]
        assert st.left_handle==1 and st.right_handle==TOTAL+1 and not st.mute and st.volume==1.
        assert st.sound.packed_file.data==expected
        assert st.channel==1
        assert sc.frame_start==1 and sc.frame_end==TOTAL
        assert len(sc.timeline_markers)==23
        assert not sc.use_preview_range
        assert (sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)==(1920,1080,100)
        assert sc.render.filepath.replace('\\','/').startswith('//../渲染/') and not sc.render.use_overwrite, (sc.render.filepath,sc.render.use_overwrite)
        assert sc.render.use_sequencer==(sc!=S)
        print('AUDIO OK',sc.name,round(len(expected)/1.e6,2),'MB packed',len(images),'score pages',flush=True)
    mid=M/'BWV578_Principale.mid'
    verify(mid,json.loads((D/'registration.json').read_text(encoding='utf8')))
    return dict(audio_samples=TOTAL*1600,audio_channels=2,sample_rate=48000,packed_pages=5)
def verify_edit():
    sc=next(s for s in B.scenes if s.name.startswith('02'))
    bpy.context.window.scene=sc
    clips=sorted((s for s in sc.sequence_editor.strips if s.type=='IMAGE'),key=lambda s:s.left_handle)
    assert len(clips)==len(shots)
    markers=sorted(sc.timeline_markers,key=lambda m:m.frame)
    assert all(m.frame==s['start'] for m,s in zip(markers,shots))
    base=[s for s in sc.sequence_editor.strips if s.type=='COLOR']
    assert len(base)==1 and base[0].left_handle==1 and base[0].right_handle==TOTAL+1
    assert base[0].channel==2 and sum(base[0].color)==0.
    links=0;found=set();timing=0
    max_zoom_err=max_blend_err=0.
    for s,st in zip(shots,clips):
        assert st.left_handle==s['first'] and st.right_handle==s['last']+1
        assert st.channel==track(s) and not st.mute
        assert st.blend_type==('ALPHA_OVER' if s['blend'] else 'REPLACE')
        assert st.name.startswith('%02d'%s['i'])
        assert len(st.elements)==(s['last']-s['first']+1 if s['keys'] else 1)
        if mode!='trial':
            assert st.directory.startswith('//'),st.directory
            for j,el in enumerate(st.elements):
                f=s['first']+j
                src=path(st.directory)/el.filename
                assert src==M/relative(s,f),(f,src,M/relative(s,f))
                if mode=='final' or not s['keys']:
                    w=width(s)
                    assert dimensions(src)==(w,w*9//16,8 if s['keys'] else 16,2),src
                    found.add(src)
                links+=1
        for f in range(s['first'],s['last']+1):
            sc.frame_set(f)
            z=scale(s,f)
            if mode=='trial' and not s['keys']:z*=width(s)/2208
            de=max(abs(st.transform.scale_x-z),abs(st.transform.scale_y-z))
            da=abs(st.blend_alpha-opacity(s,f))
            assert de<.00005 and da<.00005,(s['i'],f,de,da,z,st.transform.scale_x,st.blend_alpha)
            max_zoom_err=max(de,max_zoom_err);max_blend_err=max(da,max_blend_err)
            timing+=1
        print('EDIT OK',s['i'],s['short'],len(st.elements),'sources',flush=True)
    if mode=='final':assert links==4787 and len(found)==4786
    sc.frame_set(1);bpy.context.window.scene=S;S.frame_set(1)
    return dict(matched_sources=links,distinct_sources_checked=len(found),edit_frame_checks=timing,
                max_opacity_error=max_blend_err,max_scale_error=max_zoom_err,dissolves=10,cuts=12)
def run():
    check_timeline()
    assert bpy.context.scene==S and S.name.startswith('01')
    result=verify_source()
    if os.getenv('SHORT_TEST')!='1':result['model']=check_model()
    if mode!='play':result['edit']=verify_edit()
    if mode!='trial' and os.getenv('SHORT_TEST')!='1':
        target=D/os.getenv('QA_REPORT','checked_'+mode+'.json')
        target.write_text(json.dumps(result,indent=2),encoding='utf8')
    print('PROJECT OK',mode,result,flush=True)
if __name__=='__main__':run()
