# 四十个镜头

[主工程和成片](README.md) · [还原全部素材](ARCHIVE.md) · [原始分镜数据](BWV578/脚本/教堂运镜版/shots.json)

每个编号对应一次真实的三维运镜。时间列按成片切点计算，叠化取中点。源序列首尾均计入，保留重叠区。ZIP 按镜头分开打包，可直接下载对应行的所有分卷，解压到仓库根目录。也可以让脚本只提取你要的镜头。

```powershell
python restore.py --shots 5,10,40
```

该命令会一并还原主工程、底模和无损混音。只恢复部分镜头时，场景 02 里缺少外部素材的区间暂时无法播放。


## S01–S20

![S01–S20 分镜预览](previews/S01-S20.jpg)

| 镜号 | 切点 | 内容 | 源帧区间 | PNG 数 | 各卷下载 |
| --- | --- | --- | ---: | ---: | --- |
| S01 | 00:00.00 | 上层独奏 · 初句 | 1–229 | 229 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S01-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S01-002.zip>) |
| S02 | 00:07.63 | 上层 · 沿黑键滑行 | 230–391 | 162 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S02-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S02-002.zip>) |
| S03 | 00:12.70 | 管口 · 锡管上行 | 372–538 | 167 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S03-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S03-002.zip>) |
| S04 | 00:17.93 | 下层答句 · 两层手键 | 539–742 | 204 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S04-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S04-002.zip>) · [3](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S04-003.zip>) |
| S05 | 00:24.73 | 风柜内部 · 拉杆与风阀 | 743–909 | 167 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S05-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S05-002.zip>) |
| S06 | 00:29.97 | 西廊 · 初见全管风琴 | 890–1102 | 213 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S06-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S06-002.zip>) · [3](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S06-003.zip>) |
| S07 | 00:36.73 | 男高音 · 左移到低音区 | 1103–1362 | 260 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S07-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S07-002.zip>) · [3](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S07-003.zip>) |
| S08 | 00:45.40 | 左侧键列 · 交织 | 1363–1526 | 164 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S08-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S08-002.zip>) |
| S09 | 00:50.43 | 暮色 · 钟楼 | 1501–1715 | 215 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S09-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S09-002.zip>) · [3](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S09-003.zip>) |
| S10 | 00:57.17 | 脚键主题 · 第一次应答 | 1716–1876 | 161 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S10-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S10-002.zip>) |
| S11 | 01:02.53 | 琴台右侧 · 三层应答 | 1877–2027 | 151 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S11-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S11-002.zip>) |
| S12 | 01:07.57 | 脚键 · 八分与十六分 | 2028–2193 | 166 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S12-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S12-002.zip>) |
| S13 | 01:12.80 | 穿过长椅 · 中殿 | 2176–2388 | 213 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S13-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S13-002.zip>) |
| S14 | 01:19.60 | 下层走句 · 横移 | 2389–2596 | 208 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S14-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S14-002.zip>) |
| S15 | 01:26.53 | 琴台左侧 · 低音回归 | 2597–2813 | 217 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S15-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S15-002.zip>) · [3](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S15-003.zip>) |
| S16 | 01:33.37 | 两侧高窗 · 琥珀玻璃 | 2790–2955 | 166 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S16-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S16-002.zip>) |
| S17 | 01:38.50 | 乐谱与复调 · 降至琴键 | 2956–3108 | 153 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S17-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S17-002.zip>) |
| S18 | 01:43.60 | 脚键 · 逐级下行 | 3109–3328 | 220 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S18-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S18-002.zip>) |
| S19 | 01:50.53 | 沿侧廊 · 石拱与铜屋顶 | 3305–3521 | 217 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S19-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S19-002.zip>) · [3](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S19-003.zip>) |
| S20 | 01:57.37 | 上声部 · 波纹 | 3522–3683 | 162 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S20-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S20-002.zip>) |

## S21–S40

![S21–S40 分镜预览](previews/S21-S40.jpg)

| 镜号 | 切点 | 内容 | 源帧区间 | PNG 数 | 各卷下载 |
| --- | --- | --- | ---: | ---: | --- |
| S21 | 02:02.47 | 烛光与木雕 · 移焦 | 3666–3830 | 165 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S21-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S21-002.zip>) |
| S22 | 02:07.67 | 圣所 · 东端与穹顶 | 3831–4034 | 204 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S22-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S22-002.zip>) |
| S23 | 02:14.47 | 下层 · 迎入脚键 | 4035–4135 | 101 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S23-001.zip>) |
| S24 | 02:17.83 | 三层同奏 · 沿琴台升起 | 4136–4293 | 158 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S24-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S24-002.zip>) |
| S25 | 02:23.10 | 脚键 · 两侧跳进 | 4294–4444 | 151 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S25-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S25-002.zip>) |
| S26 | 02:28.13 | 高音颤音 · 键侧 | 4445–4610 | 166 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S26-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S26-002.zip>) |
| S27 | 02:33.37 | 雕花与管冠 · 掠向穹顶 | 4593–4754 | 162 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S27-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S27-002.zip>) |
| S28 | 02:38.47 | 回廊灯与柱列 · 景深交接 | 4755–4910 | 156 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S28-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S28-002.zip>) |
| S29 | 02:43.67 | 两层手键 · 回到琴台 | 4911–5062 | 152 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S29-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S29-002.zip>) |
| S30 | 02:48.73 | 琴台斜侧 · 低声部接力 | 5063–5268 | 206 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S30-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S30-002.zip>) · [3](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S30-003.zip>) |
| S31 | 02:55.60 | 脚键快奏 · 低机位跟进 | 5269–5422 | 154 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S31-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S31-002.zip>) |
| S32 | 03:00.73 | 脚键快奏 · 斜俯视 | 5423–5592 | 170 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S32-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S32-002.zip>) |
| S33 | 03:05.93 | 圆窗与立柱 · 余晖 | 5565–5782 | 218 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S33-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S33-002.zip>) · [3](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S33-003.zip>) |
| S34 | 03:12.73 | 声部交会 · 向低音跨越 | 5783–6000 | 218 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S34-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S34-002.zip>) · [3](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S34-003.zip>) |
| S35 | 03:19.67 | 中殿 · 由高处向管列推进 | 5981–6195 | 215 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S35-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S35-002.zip>) · [3](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S35-003.zip>) |
| S36 | 03:26.50 | 密接 · 低角度抬升 | 6196–6447 | 252 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S36-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S36-002.zip>) · [3](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S36-003.zip>) |
| S37 | 03:34.90 | 主题再现 · 全台绕行 | 6448–6605 | 158 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S37-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S37-002.zip>) |
| S38 | 03:40.17 | 脚键尾句 · 右区 | 6606–6762 | 157 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S38-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S38-002.zip>) |
| S39 | 03:45.40 | 终止和弦 · 三层收束 | 6763–6969 | 207 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S39-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S39-002.zip>) |
| S40 | 03:51.80 | 尾声 · 升越双塔 | 6940–7266 | 327 | [1](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S40-001.zip>) · [2](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S40-002.zip>) · [3](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S40-003.zip>) · [4](<https://github.com/WongK-INK/bwv578-blender/releases/download/v1.0.0/Frames-S40-004.zip>) |
