"""Prepare a read-only delivery inventory and a D-drive launcher. No changes to the earlier editions."""
import os,json,hashlib,sys,ast
from pathlib import Path
from timeline import *
root=Path(os.environ['BWV_ROOT']).resolve()
folder='教堂运镜版'
mp4='BWV578_'+folder+'.mp4'
blend='BWV578_'+folder+'.blend'
readme=folder+'说明.txt'
launcher='打开'+folder+'.cmd'
def read(f):return json.loads((D/f).read_text('utf8'))
def put(f,s):return (D/f).write_text(s,encoding='utf8',newline='\r\n')
def stamp(f):return fmt((f-1)/FPS)
def prepare():
    check_timeline()
    command=(root/'打开教堂完整版.cmd').read_text(encoding='utf-8-sig')
    assert command.count('BWV578_教堂完整版.blend')==3
    command=command.replace('BWV578_教堂完整版.blend',blend)
    assert 'set "TEMP=%~dp0临时文件"' in command and 'D:\\Blender\\blender.exe' in command
    assert '%~dp0脚本\\session.py' in command
    command=command.replace('set "TMP=%TEMP%"','set "TMP=%TEMP%"\nset "TMPDIR=%TEMP%"')
    put(launcher,command)
    table=[]
    for s in shots:
        cut='开场' if s['i']==1 else '直接切换' if not s['blend'] else f"叠化 {2*s['blend']/FPS:.2f} 秒"
        table.append(f"{s['i']:02d}   {stamp(s['start'])}     {s['start']:4d}–{s['end']:4d}     {s['title']}    {cut}")
    plan='\n'.join(table)
    docs=rf"""约翰·塞巴斯蒂安·巴赫
g 小调小赋格  BWV 578  |  教堂运镜版

观看

双击「渲染\BWV578_教堂运镜版.mp4」播放完整影片。全长 4 分 02.20 秒。
1920 × 1080，30 帧/秒，H.264，BT.709，共 7,266 帧。音轨为 48 kHz 立体声 AAC。
双击「打开教堂运镜版.cmd」打开 Blender 工程。启动器将本次会话的临时目录和缓存留在 D 盘。
需要单独分享成片时，复制上面的 MP4 即可。旧版工程、素材和视频仍在原位置。

画面

管风琴装在楼廊的大琴柜里，木质长凳跨在脚键两侧。暖光照亮琴键、胡桃木边框、音栓与两边的锡管。
脚键自然键的前缘高约 5.9 厘米，伸出下层手键前沿约 33 厘米。手键前端下压约 8 毫米，脚键约 13 毫米。
13 段手键近景、7 段脚键特写及 6 段同时看到手键和脚键的琴台运镜穿插在乐句之间。人物已移除。
00:24.73 起能看到风柜内的木阀、拉杆和回位簧。模型用上层琴键的动作驱动机械部件，发声音管保持固定。
教堂内景包括中殿、楼廊、烛台、圣所和穹顶。外景为原创三维双塔教堂、街区、广场与远山。
03:51.37 左右最后一个和弦响起，画面从琴台叠化到玫瑰窗。摄像机后退、转向并升高，随余响收在双塔全景。
末段相机从离地约 10.6 米上升到 28.6 米，沿三维轨道移动约 74 米。最后 35 帧由明转暗。

声音与乐谱

全曲 68 小节。主速度每分钟 70 个四分音符，结尾渐慢。0.80 秒起音，约 57.37 秒脚键进入，236.80 秒抬键。
与前一版共用已确认的混音。保留正常高音，以及收紧低频共振的 16′ 和 8′ 脚键基础音色与教堂余响。
四个声部按谱面连线、共用符头和颤音分配给两层手键与脚键。上层起音 910 次、下层 709 次、脚键 179 次。
「素材\教堂运镜版\BWV578_Principale.wav」是无损混音。对应的 .mid 包含每个音符和速度变化，播放时音色取决于乐器。
MIDI 通道 1 为下层手键，2 为上层手键，3 为脚键。共享的演奏数据见「脚本\教堂运镜版\registration.json」。

Blender 5.3

工程位于「工程\BWV578_教堂运镜版.blend」。顶部可切换六个场景。打开后是实体视图，按小键盘 0 进入或退出相机视角。
按空格播放，沿时间线跳转到各段标记。编辑器的实时流畅度受硬件影响。观看光照和景深的最终效果请使用 MP4。
01   运镜总览。全曲 40 台摄影机随乐句切换，按空间调用另外三个场景的集合实例。可直接调整相机和琴键动作。
02   成片剪辑。在视频序列编辑器里检查 40 段逐帧序列、28 次直接切换、11 次叠化、结尾淡出及连续混音。
03   琴台与脚键。两层手键各 61 键，脚键 30 键。选中琴键后，物体属性 press 为 0 时静止，为 1 时按到底。
04   中殿与楼廊。与 03 共用琴体模型，另有管廊、烛光、长椅、柱列与祭坛。
05   风柜内部。剖开侧板的独立展示场景，61 个风阀和回位机构共用上层手键控制。
06   暮色广场。可编辑外立面、钟楼、钟体、屋顶、街巷、远山、晚霞和结尾的拉升轨道。

01 适合查看三维运镜。03 到 06 保留分景渲染的环境光遮蔽距离、阴影精度和曝光。所有场景共用同一份已打包的混音。
修改三维模型、照明或摄影机后，应重新渲染相关镜头并替换剪辑素材，02 中的原始序列不会自动更新。
全部 7,512 张原始画面均来自 Blender 的三维逐帧渲染，含 246 帧叠化重叠区。剪辑保持原尺寸和原始位置。
素材采用相对路径。搬动工程时一并保留「工程」「素材」「脚本」三个目录及相对位置。

镜头表

时间为分镜切换点，叠化镜头取过渡中点。帧号从 1 开始计数。各镜头完整渲染区间见工程内的「演奏说明 · BWV 578」。
{plan}

谱源与采样署名

J. S. Bach, Fugue in G minor, BWV 578. Bach-Gesellschaft Ausgabe, vol. XXXVIII, no. XVIII.
Ernst Naumann 编订，Leipzig, 1891，第 116–120 页。谱面及逐页录入见「素材\教堂运镜版\score」。
音乐使用 GrandOrgue demo sampleset V1 的单管样本离线演奏，原始音管由 Lars Palo 录制。
样本经解码、移调、音栓组合、混合、混响及画面同步处理。视频和本版混音保留采样来源和授权信息。
© 2006 Milan Digital Audio LLC   © 2009–2015 GrandOrgue contributors
https://github.com/GrandOrgue/grandorgue/releases/tag/3.17.3-1
CC BY-SA 2.5 SE   https://creativecommons.org/licenses/by-sa/2.5/se/
"""
    put(readme,docs)
    put('使用脚本.txt',rf"""BWV 578  |  教堂运镜版制作文件

观看成片或调整模型时，只需使用成片 MP4 或主工程 .blend。以下文件供重新制作分镜时使用。

在项目根目录「BWV578」下启动 PowerShell。下面的变量只作用于当前终端会话。

$work = (Get-Location).Path
$code = Join-Path $work '脚本\教堂运镜版'
$file = Join-Path $work '工程\BWV578_教堂运镜版.blend'
$env:BWV_MEDIA = Join-Path $work '素材\教堂运镜版'
$env:TEMP = Join-Path $work '临时文件'
$env:TMP = $env:TEMP
$env:TMPDIR = $env:TEMP
$env:BLENDER_USER_RESOURCES = Join-Path $work '缓存\Blender_5.3'
$env:BLENDER_USER_CONFIG = Join-Path $work '缓存\Blender_5.3\config'
$env:CUDA_CACHE_PATH = Join-Path $work '缓存\cuda'
$env:OPTIX_CACHE_PATH = Join-Path $work '缓存\optix'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$blender = 'D:\Blender\blender.exe'

重新渲染修改过的镜头

先在主工程中完成修改，另存为新的 .blend，并将上面的 $file 指向新路径。以下命令会把第 10、11、12 镜写到单独的子目录。

$env:IDS = '10,11,12'
$env:OUTPUT = Join-Path $work '渲染\重新拍摄_01'
& $blender -b $file --python-exit-code 1 -P (Join-Path $code 'recast.py')

recast.py 使用已保存的场景 03 至 06。原始逐帧素材在「素材\教堂运镜版\frames」。重新拍摄后在新工程 02 的视频序列编辑器中将相应图像序列指向新的文件夹。
各镜头在相邻叠化处会多渲染若干帧。shots.json 中 first、last 是带重叠的源画面区间，start、end 是剪辑切点区间，首尾都计入。
默认输出目录若已有同名帧，会停止写入，改用另一个工作目录即可。只想检查首帧、中帧和末帧时，运行命令前将 $env:PROOF 设为 '0,0.5,1'。

重做合成

改完剪辑后，要使新版序列的调整全部生效，在场景 02 直接渲染，或设置 $env:ONLY 为 'all'，$env:COMPOSED 为 D 盘新目录，再运行 conform.py。
外部 Python 3.12 配合 PyAV 19、NumPy、Pillow、SciPy，可用 encode.py 压制。全部画面都重做合成时须设 $env:FULL 为 '1'，并把 $env:MP4 设为新的 D 盘视频路径。
片长、帧率、声音文件以及切点与本版不一致时，需要相应地调整脚本。项目里的检测程序按照本版的片长和乐句检查。

文件索引

Stage.blend 保存在「素材\教堂运镜版」。这是构建脚本使用的底模，带原始琴键演奏、乐谱换页和教堂基础结构。主工程包含完整的新版场景。
cut.py 和 cameras.py 保存分镜时间、轨道、对焦和运动曲线。craft.py 是几何工具。
console.py 和 joinery.py 建立琴柜、脚键、长凳和照明。action.py 建立机械风柜。
hall.py、votives.py 和 tracery.py 负责教堂内景、烛台和玻璃窗。square.py、dusk.py、town.py 负责教堂外景和街区。
record.py 在底模上生成单组分镜。assemble.py 在底模上建立六个场景。transport.py 将素材目录写成发布工程的相对路径。
music.py 读取 1891 年谱面对应的文本。organ_midi.py 读写三通道演奏数据。registration.json 的每条记录依次为按下秒数、松开秒数、MIDI 键号、键盘名称。
check_project.py 核对保存后的路径和剪辑。movement.py 逐帧验证琴键与风阀。sight.py 检查琴凳，view_safety.py 检查琴台各部件对活动琴键的遮挡，exterior_view.py 检查外景遮挡。
audit.py、meter.py、pixel_action.py 和 transitions.py 分别检查声画、响度、键尖图像变化与过渡。检测结果保存在 audit.json 及 qa 子目录内。
""")
    print('Prepared',readme,launcher)
def inventory():
    a=read('audit.json');project=read('qa/check_final.json')
    assert a['file']==mp4 and a['video']['frames']==TOTAL and a['video']['luma_comparisons']==TOTAL
    assert a['aac_comparison']['matches_original'] and a['audio']['correlation']>.99
    assert project['mode']=='final' and project['edit']['source_pngs_checked']==7512
    assert project['motion']['onsets']==1798 and project['motion']['hinge_checks']==TOTAL*152
    assert read('qa/verified_tips.json')['sample_count']==project['motion']['tracking_pairs']
    views=read('qa/console_views.json')
    assert len(views)==26 and sum(r['frames'] for r in views.values())==4707
    for key,item in views.items():
        s=shots[int(key)-1]
        assert not item['obstructions'] and item['seen']+len(item['offscreen'])==item['total']
        assert not any(s['start']<=f<=s['end'] for f,k in item['offscreen'])
    assert len(read('qa/dissolves.json'))==281
    manifest={}
    def enter(rel,dest):
        src=D/rel
        assert src.is_file() and not src.is_symlink() and src.stat().st_size>0,src
        dst=str(Path(dest));assert dst not in manifest
        with src.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
        manifest[dst]=dict(src=str(Path(rel)),bytes=src.stat().st_size,sha256=h)
    for k,p in [('工程',blend),('渲染',mp4),('',launcher),('',readme)]:enter(p,Path(k)/p)
    src=Path('素材')/folder
    code=Path('脚本')/folder
    for p in [TRACK,'BWV578_Principale.mid','Stage.blend','score/BWV578_BGA38_1891.pdf',
           *['score/page-%d.png'%i for i in range(1,6)],*['score/p%d.txt'%i for i in range(116,121)],'score/preview.json']:
        enter(p,src/p)
    for item in ['music','organ_midi','cut','timeline','craft','console','joinery','action','dusk','town','tracery','square','votives',
                 'hall','cameras','record','recast','proof','assemble','transport','conform','encode','meter','audit','movement','sight',
                 'check_project','view_safety','exterior_view','pixel_action','transitions']:
        p=item+'.py';ast.parse((D/p).read_text('utf8'))
        enter(p,code/p)
    for p in ['registration.json','shots.json','audit.json','qa/check_final.json','qa/dissolves.json','qa/verified_tips.json','qa/tip_positions.json','qa/console_views.json','使用脚本.txt']:
        enter(p,code/p)
    n=0
    for s in shots:
        for f in range(s['first'],s['last']+1):
            p=relative(s,f)
            assert dimensions(D/p)==(1920,1080,8,2)
            enter(p,src/p);n+=1
        print('CHECKSUM',s['i'],s['name'],n,flush=True)
    assert n==7512
    put('delivery.json',json.dumps(manifest,indent=1,ensure_ascii=False))
    print('READY',len(manifest),sum(s['bytes'] for s in manifest.values()))
if __name__=='__main__':
    prepare()
    if '--draft' not in sys.argv:inventory()
