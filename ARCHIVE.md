# 还原与校验

[返回首页](README.md) · [下载此版源代码](https://github.com/WongK-INK/bwv578-blender/archive/refs/tags/v1.0.0.zip) · [全部附件](https://github.com/WongK-INK/bwv578-blender/releases/tag/v1.0.0) · [附件 SHA-256](SHA256SUMS)

## 先选要恢复的内容

下面的下载量只计算 Release 附件。每个选项都保留仓库内的项目源文件。最后一列按原目录里的文件路径计数，相同内容在网络传输时只取一次。

| 参数 | 范围 | 下载量 | 还原后 | 文件数 |
| --- | --- | ---: | ---: | ---: |
| `watch` | 最终运镜版 MP4 | 326.5 MiB | 337.1 MiB | 356 |
| `model` | 主工程、底模、无损混音与乐谱，可编辑三维场景 | 149.2 MiB | 159.8 MiB | 358 |
| `current` | 运镜版工程、成片与全部 40 镜原始序列 | 17.09 GiB | 17.10 GiB | 7,871 |
| `pipes` | GrandOrgue 单管采样与采样包 | 73.2 MiB | 216.1 MiB | 525 |
| `previous` | 早期模型、成片与上一版手键序列 | 11.61 GiB | 11.64 GiB | 5,320 |
| `delivery` | 正式交付各版及音管素材 | 28.73 GiB | 28.93 GiB | 13,006 |
| `all` | 正式交付、工作副本、早期实验、测试画面及全部逐帧素材 | 41.02 GiB | 59.49 GiB | 26,562 |

## 用法

解压源代码到空间充足的短路径。在含有 `restore.py` 的文件夹打开终端，使用 Python 3.10 或更新版本。恢复不需要 GitHub 账号、访问令牌、Git LFS 或第三方 Python 包。Windows 也可把命令开头的 `python` 换成 `py -3`。

```powershell
python restore.py --list
python restore.py --preset all --dry-run
python restore.py --preset all
python restore.py --preset all --verify-only
```

前三个命令分别列出可选范围、估算当前缺少的内容、还原文件。最后一条只核验已有文件。下载中断可以重新运行同一条恢复命令，已核验的文件会跳过。若你修改过文件，脚本会列出冲突并停止。可以指定一个空目录来保留你的修改。

```powershell
python restore.py --preset all --output D:\Projects\Restored
```

默认每次只保留一份正在解包的附件。除还原后的大小外，建议另留至少 1 GiB 周转空间。如果想保留下载的压缩包供多台电脑复用，加上 `--cache` 并为附件预留相应空间。已经从 Release 页面手动下载的附件也可放在同一目录，保留原文件名。

```powershell
python restore.py --preset all --cache D:\Downloads\Assets
python restore.py --preset all --offline --cache D:\Downloads\Assets
```

## 清单与重复文件

- [assets.json](assets.json) 记录各个选项所需的分组，以及附件的长度与 SHA-256。
- [files.jsonl](files.jsonl) 每行对应一个目标文件，列出路径、字节数、SHA-256、分组、来源。来源为 `git` 时读取仓库内已有文件。可选的 `member` 指向被复用的源文件或 ZIP 成员。
- 每个 ZIP 可单独打开，无需拼接。脚本先验证整份附件，再流式读取指定成员，核对大小和校验值，最后按路径写入。相同内容还原成可独立编辑的文件。
- 在 Windows 上也可以用 `Get-FileHash -Algorithm SHA256 文件名` 和 [SHA256SUMS](SHA256SUMS) 对照检查附件。

## Blender 编辑

运行 `python restore.py --preset model` 后，在 Blender 5.3 中打开 `BWV578/工程/BWV578_教堂运镜版.blend`。主文件中已打包 48 kHz 混音与五页乐谱，单独的 ZIP 还提供了构建用底模。只下载主文件可浏览模型和摄影机。场景 02 使用外部原始 PNG，完整播放需恢复 `current`。保留「工程」「脚本」「素材」的相对位置。

| 场景 | 可编辑内容 |
| --- | --- |
| 01 运镜总览 | 四十台摄影机、时间线切换与三维演奏 |
| 02 成片剪辑 | 四十段图像序列、叠化、片尾淡出、连续混音 |
| 03 琴台与脚键 | 两层手键、脚键、琴凳和琴柜 |
| 04 中殿与楼廊 | 琴管、石柱、长椅、祭坛和烛光 |
| 05 风柜内部 | 由上层手键联动的 61 组风阀与回位机构 |
| 06 暮色广场 | 立面、屋顶、钟楼、双塔、街巷与结尾的摄影机轨道 |

手键的 `press` 自定义属性在 0 和 1 之间变化。编辑模型和相机后，需重新渲染受影响的镜头并替换场景 02 对应区间的序列。可参阅 [制作手册](BWV578/脚本/教堂运镜版/使用脚本.txt)、[重拍脚本](BWV578/脚本/教堂运镜版/recast.py) 与 [现场景校验脚本](BWV578/脚本/教堂运镜版/check_project.py)。

只取局部时，使用 `python restore.py --shots 1,10,40`。这会自动带上主工程与混音。要用手动下载，请参照 [镜头索引](shots.md)，逐行提取该镜号的所有 ZIP。文件名中的 S01 到 S40 是镜号，后缀 001、002 等是分卷编号。

Windows 附带的历史启动器按 `D:\Blender\blender.exe` 的安装位置编写，其他位置可在 Blender 里直接打开工程。使用原始脚本重新制作时，请在副本里操作，先核对输入、输出和环境变量。外部编码工具的 Python 依赖见 [requirements.txt](requirements.txt)。Blender 内的脚本使用 Blender 自带的 Python。

## 版本与制作记录

- `BWV578/` 是交付目录。以「教堂运镜版」为最终版本。旧版工程、早期 10 秒样片与上一版完整成片可用 `previous` 恢复。旧版的「项目说明」仅描述初版琴台。
- `organ_motion/` 保存工作副本、建模试验、分镜草稿、检查画面和合成中间素材。部分早期工程依赖制作当时的临时布局。继续编辑建议从正式交付目录开始。
- 原制作日志中用于交付的 `delivery.json` 和质量检查数据是历史记录，采用当时的原始文件哈希。公开副本使用本仓库的 [文件清单](files.jsonl) 校验。旧版发布脚本仅供追溯流程，恢复时不需要执行。
- 含原始路径的图片仅去除 Blender 的来源路径备注，保留原有压缩图像数据。工程副本清理了路径和无用的文件名缓冲区，保留场景、网格、动画、图像序列与内嵌音轨。制作目录内的特定绝对路径调整为相对路径。
- 本版不含 GrandOrgue 应用程序和安装包、网页检索缓存、Python 字节码及常规运行日志。单管采样、原始 demo 采样包和音栓脚本均已收录。若需原应用，可在 [GrandOrgue 3.17.3-1](https://github.com/GrandOrgue/grandorgue/releases/tag/3.17.3-1) 获取。对应压缩文件的哈希见 [音源说明](BWV578/音源/GrandOrgue/音源说明.txt)。
- [谱面、单管录音和早期贴图的来源与授权](CREDITS.md)
