"""Prepare the project documentation, asset manifest and D-drive launcher, locally.
This script only creates files in the staging directory. It never edits the previous versions.
"""
from pathlib import Path
import hashlib,json,os,sys
from timeline import shots,TRACK,check_timeline,relative,TOTAL,FPS,CLOSE,dimensions,width
D=Path(__file__).resolve().parent
root=Path(os.environ['BWV_ROOT']).resolve()
def read(path):
    return json.loads(path.read_text(encoding='utf8'))
def stamp(f):
    m,s=divmod((f-1)//30,60)
    return f'{m:02d}:{s:02d}.{round(((f-1)%30)*100/30):02d}'
def write(p,s):
    (D/p).write_text(s,encoding='utf8',newline='\r\n')
def report():
    script=(root/'打开教堂版_v2.cmd').read_text(encoding='utf-8-sig')
    assert script.count('BWV578_教堂版_v2.blend')==3
    script=script.replace('BWV578_教堂版_v2.blend','BWV578_教堂完整版.blend')
    assert 'set "TEMP=%~dp0临时文件"' in script and 'D:\\Blender\\blender.exe' in script
    assert '%~dp0脚本\\session.py' in script
    write('打开教堂完整版.cmd',script)
    table=[]
    for s in shots:
        text='开场' if s['i']==1 else '直接切换' if not s['blend'] else f"叠化 {2*s['blend']/FPS:.2f} 秒"
        table.append(f"{s['i']:02d}   {stamp(s['start'])}     {s['start']:4d}–{s['end']:4d}    {s['title']}    {text}")
    shotlist='\n'.join(table)
    docs=f"""约翰·塞巴斯蒂安·巴赫
g 小调小赋格  BWV 578  |  教堂完整版

观看
双击「渲染\\BWV578_教堂完整版.mp4」即可播放。全长 4 分 02.20 秒。
画面为 1920 × 1080、30 帧/秒、H.264、BT.709，共 7,266 帧。
音轨为 48 kHz 双声道 AAC。成片内已写入曲名、谱源及采样署名。

音乐
「素材\\教堂完整版\\BWV578_Principale.wav」保存成片用的 48 kHz、16 位立体声 PCM 混音。Maestoso 是早期试听稿。
「素材\\教堂完整版\\BWV578_Principale.mid」为可编辑的演奏数据。通道 1 是下层手键，2 是上层，3 是脚键。
MIDI 还原的是演奏时序。音色、声场与混响以 WAV 为准。

全曲 68 小节。主速度为每分钟 70 个四分音符，乐句之间有小幅速度变化，终止式逐渐放慢。
第 0.80 秒上层独奏起音，约第 57.37 秒脚键加入。第 231.37 秒奏出最后一个和弦，第 236.80 秒抬键，余响持续 5.40 秒。
4 个声部根据原谱的连线及共用符头分配给两个手键盘和一个脚键盘。颤音按本版演奏展开。上层起音 910 次，下层 709 次，脚键 179 次。
采用 GrandOrgue 官方 Demo V1 的单管录音离线演奏与混音。上层保留明亮清晰的原有管音及笛管，随颤音乐句稍作收放。
脚键基于 16′ 与 8′ 的 Bourdon、Montre，辅以少量 4′。去掉模拟 32′ 和脚键簧管，控制低频共振，减小低频混响量。
早期反射与分频段混响模拟中殿空间。没有使用网络视频的演奏录音。

Blender
双击「打开教堂完整版.cmd」使用 D 盘 Blender 5.3。此启动器将当次会话的临时文件和缓存定向到 D 盘。
工程在「工程\\BWV578_教堂完整版.blend」。打开后默认为立体模型的实体视图。按空格试听，使用顶部场景选择器切换。

01  |  BWV 578 · 三维演奏
可编辑木质琴台、键盘、音管、雕饰、拱顶、柱廊、灯光与摄影机。人物不入画，脚键只出现在完整琴台镜头。
每层手键 61 键，脚键 30 键。选中琴键后，物体自定义属性 press 控制下压，0 表示静止，1 表示按到底。
手键前端行程 8 毫米，脚键 13 毫米。琴键与混音来自同一份事件表，乐谱在两次教堂镜头中换页。
三维场景的时间线标记负责切换相机。默认用 EEVEE 检查模型。教堂正式底图由 Cycles 渲染。

02  |  成片剪辑
切换至本场景后，在视频序列编辑器里查看成片分镜、叠化与声音。教堂使用 9 个独立机位的 16 位高分辨率渲染图。
每个教堂机位的相机位置和方向固定，按三维镜头逐帧计算的焦距取景。手键、脚键动作由 EEVEE 在三维场景中逐帧渲染。
全片 23 个镜头，10 次叠化，12 次直接切换，末尾 3.20 秒淡出。全曲使用一条连续音轨。
大幅修改场景 01 的模型或动作后，请重新渲染对应素材。场景 02 保留的是上一次渲染的画面。
工程已内嵌音轨与 5 页谱面。剪辑使用「素材\\教堂完整版」中的帧和教堂底图，移动工程时请把「工程」和「素材」两目录一起保留。
只播放视频时，仅需 MP4。

分镜时间表
时间按相机切换帧计，叠化以该帧为中点。帧号从 1 起。
{shotlist}

乐谱与制作资料
依据 Bach-Gesellschaft Ausgabe，第 38 卷，第 XVIII 首，印刷页码 116–120。
Ernst Naumann 编订，Breitkopf & Härtel，Leipzig，1891 年。公版谱扫描件见「素材\\教堂完整版\\score\\BWV578_BGA38_1891.pdf」。
https://archive.org/download/bach-gesellschaft-ausgabe/BGA%20Band%2038.pdf
https://imslp.org/wiki/Fugue_in_G_minor,_BWV_578_(Bach,_Johann_Sebastian)
分谱、逐键起止时间、混音、建模分镜、输出与验证脚本保存在「脚本\\教堂完整版」。
最终混音由 restoration.py --whole 生成。voicing.py 提供采样处理和声场函数，单独执行它会生成早期试听版。

采样署名与公开分享
音管采样来自 GrandOrgue demo sampleset V1，Lars Palo 录制。
© 2006 Milan Digital Audio LLC
© 2009–2015 GrandOrgue contributors
采样经过解码、移调、重组音栓、混响、淡出，并与动画同步。
https://github.com/GrandOrgue/grandorgue/releases/tag/3.17.3-1
CC BY-SA 2.5 SE   https://creativecommons.org/licenses/by-sa/2.5/se/
按该许可公开分享含这些采样的改编成果时，请保留署名、改动说明和许可链接，并遵循相同方式共享条件。
详细说明与可用署名见「音源\\GrandOrgue\\音源说明.txt」。
"""
    write('教堂完整版说明.txt',docs)
def digest(p):
    with p.open('rb') as fd:return hashlib.file_digest(fd,'sha256').hexdigest()
def manifest():
    media=Path('素材/教堂完整版')
    tools=Path('脚本/教堂完整版')
    entries={}
    def add(src,dest):
        src=Path(src);dest=Path(dest)
        assert not src.is_absolute() and '..' not in src.parts
        assert not dest.is_absolute() and '..' not in dest.parts
        if str(dest) in entries:assert entries[str(dest)]['src']==str(src);return
        p=D/src
        assert p.is_file() and not p.is_symlink(),p
        entries[str(dest)]=dict(src=str(src),bytes=p.stat().st_size,sha256=digest(p))
    assert read(D/'audit.json')['video']['frames']==TOTAL
    assert read(D/'checked_final.json')['edit']['distinct_sources_checked']==4786
    assert read(D/'audio_match.json')['file']==TRACK
    assert read(D/'checked_motion.json')['count']==1024
    add('BWV578_教堂完整版.mp4','渲染/BWV578_教堂完整版.mp4')
    add('BWV578_教堂完整版.blend','工程/BWV578_教堂完整版.blend')
    for name in [TRACK,'BWV578_Principale.mid','BWV578_Principale.json','BWV578_正常高音_低音修订_10秒.wav']:
        add(name,media/name)
    for name in ['score/BWV578_BGA38_1891.pdf']+[f'score/page-{n}.png' for n in range(1,6)]:
        add(name,media/name)
    for s in shots:
        for f in (range(s['first'],s['last']+1) if s['keys'] else [s['first']]):
            p=Path(relative(s,f))
            assert dimensions(D/p)==(width(s),width(s)*9//16,8 if s['keys'] else 16,2)
            add(p,media/p)
        print('MANIFEST',s['i'],s['short'],len(entries),flush=True)
    assert len([e for e in entries.values() if Path(e['src']).parts[0]=='manuals'])==4777
    for name in ('music.py voicing.py restoration.py organ_midi.py meter.py shots.py stage.py plates.py manuals.py timeline.py '
                 'assemble.py conform.py encode.py audit.py action_audit.py validate_model.py check_project.py '
                 'registration.json lens.json framing.json shots.json validation_model.json checked_final.json audit.json audio_match.json checked_motion.json').split():
        add(name,tools/name)
    for p in sorted((D/'score').iterdir()):
        if p.is_file() and p.suffix in ('.png','.txt','.json'):add(p.relative_to(D),tools/p.relative_to(D))
    for name in ['打开教堂完整版.cmd','教堂完整版说明.txt']:add(name,name)
    (D/'delivery.json').write_text(json.dumps(entries,ensure_ascii=False,indent=1),encoding='utf8')
    print('MANIFEST READY',len(entries),'files',sum(item['bytes'] for item in entries.values()),'bytes',flush=True)
if __name__=='__main__':
    check_timeline()
    report()
    print('Notes and launcher ready',flush=True)
    if '--manifest' in sys.argv:manifest()
