# 巴赫《g 小调小赋格》BWV 578

**[下载成片](https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/BWV578-Cathedral-1080p30.mp4) · [主工程](https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/BWV578-Cathedral.blend) · [无损混音](https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/BWV578-Principale.wav) · [MIDI](BWV578/素材/教堂运镜版/BWV578_Principale.mid) · [逐镜头素材](shots.md)**

![管风琴正面，两层手键与脚键](BWV578/渲染/BWV578_管风琴正面封面.jpg)

四个声部在两层手键与脚键之间依次进入。镜头从琴键移入风柜，掠过中殿与楼廊。最后一个和弦响起，视点转向玫瑰窗，随余响逐渐升至双塔上空。

| 成片 | 音乐 | 三维工程 |
| --- | --- | --- |
| 4 分 02.20 秒 · 1080p30 | 68 小节 · 1,798 次起音 | Blender 5.3 · 6 个场景 |
| 40 个镜头 · 7,266 帧 | 48 kHz 立体声 · GrandOrgue 音管 | 双层各 61 键 · 30 个脚键 · 61 组风阀 |

## 选择下载内容

只想观看可直接取 [最终运镜版 MP4](https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/BWV578-Cathedral-1080p30.mp4)。编辑工程时，先 [下载源码 ZIP](https://github.com/WongK-INK/bwv578-blender/archive/refs/tags/v1.0.0.zip) 并解压，在根目录使用 Python 3.10 或更新版本按需恢复。

| 目标 | 命令 | 附件下载量 |
| --- | --- | ---: |
| 编辑模型、灯光和相机 | `python restore.py --preset model` | 149.2 MiB |
| 获取运镜版全部剪辑素材和成片 | `python restore.py --preset current` | 17.09 GiB |
| 取回所有公开版本、试作和逐帧素材 | `python restore.py --preset all` | 41.02 GiB |

打开 `BWV578/工程/BWV578_教堂运镜版.blend`。场景 01 可查看摄影机与琴键动画。场景 02 按相对路径读取 7,512 张 PNG，包含叠化重叠的 246 帧。要在时间线上看到完整剪辑，请恢复 `current` 或 `all`。单独打开主文件时缺失的外部图像序列会影响场景 02 的显示。

**[恢复和校验手册](ARCHIVE.md) · [按镜头浏览 40 段画面](shots.md) · [全部附件](https://github.com/WongK-INK/bwv578-blender/releases/tag/v1.0.0)**

完整公开档案按原目录还原 26,562 个文件路径，约占 59.49 GiB。其中包括 45 个 Blender 工程文件和 25,823 个 PNG 路径，工作副本与交付版重复的素材仅下载一次。还原脚本会检查 SHA-256，保留已有修改。

## 看一段机械联动

在 00:24.73 左右，镜头进入风柜。上层琴键驱动拉杆、木阀和回位簧，发声音管保持固定。约 00:57.37 脚键声部第一次进入。可用 `python restore.py --shots 5,10,40` 单独取回风柜、脚键进入和片尾拉升三个镜头。

[分镜与演奏说明](BWV578/教堂运镜版说明.txt) · [三维制作脚本](BWV578/脚本/教堂运镜版/) · [演奏事件](BWV578/脚本/教堂运镜版/registration.json) · [核验记录](BWV578/脚本/教堂运镜版/audit.json)

## 乐谱和录音

乐谱使用 Ernst Naumann 编订的 1891 年《巴赫全集》第 38 卷第 116–120 页。音管采样来自 GrandOrgue demo sampleset V1，Lars Palo 录制，© 2006 Milan Digital Audio LLC、© 2009–2015 GrandOrgue contributors。采样经解码、移调、音栓重组、混响和画面同步。含采样的混音与同步视听改编按 [CC BY-SA 2.5 SE](https://creativecommons.org/licenses/by-sa/2.5/se/) 分享。

[完整署名与许可](CREDITS.md) · [采样来源](https://github.com/GrandOrgue/grandorgue/releases/tag/3.17.3-1) · [五页乐谱](BWV578/素材/教堂运镜版/score/)
