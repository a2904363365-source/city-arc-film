# 本地制作流程

脚本和资源相对本技能文件夹定位。下列示例从技能目录运行，实际项目放在用户工作区，勿写入技能安装目录。把命令中的 python 换成当地可用的 python3 或 Windows 的 py -3。建议 Python 3.12，最低 3.9。只做分镜和提示词时无需安装。模型和联网选景由宿主提供，脚本不调用模型。

## 环境

先运行 `python scripts/arc.py doctor`。缺依赖时，按宿主权限执行 `python scripts/setup.py`。它在技能内创建独立的 .venv，安装 Pillow 和 imageio-ffmpeg，不需要系统 FFprobe。首次下载需要网络，若系统缺中文字体，将自动从 Noto 官方仓库获取 Noto Serif CJK SC 并校验 SHA-256。可加 --no-download-font 禁止字体下载，或 --with-noto 预装。之后运行 arc.py 会自动使用此环境。移动技能目录后重新创建虚拟环境。

可用环境变量 ARC_FONT_CN、ARC_FONT_EN 指定本地字体文件，ARC_FONT_INDEX 指定中文 TTC 序号，ARC_FFMPEG 指定带 libx264 和 AAC 的本机程序。doctor 会报告实际字体和编码器。若系统 Python 缺 venv，先安装发行版的 Python venv 组件。缺少网络且无依赖时，保留脚本、分镜和底图，明确尚未渲染。

## 创建与换曲

```sh
python scripts/arc.py new work/film.json --title "山海之间，葫芦岛" --count 34 --seconds 20
python scripts/arc.py retime work/film.json --audio music.wav --out work/new-music.json
python scripts/arc.py retime work/new-music.json --default-bgm --out work/original.json
```

按需求单独运行。new 默认复制内置 20 秒配乐并使用原版切点，34 镜共 600 帧。用户明确选好音乐时给 new 加 --audio 文件路径，静音用 --silent。非标准时长或镜数需复核节奏。超过 20 秒先提供足够长的配乐或明确静音。自选音乐从零点截取片长，先用 FFmpeg 把用户选中的起点裁成一个新文件，再交给 --audio。脚本在双频段按 10 毫秒窗口检测起音，在原节奏附近重排帧数。复听后修正快切和片尾。retime 输出与原项目同目录的新 JSON，保留原图和顺序。

## 填写项目

每条镜头需要 image、frames、cn、en。image 为项目文件夹内的相对路径，推荐 images/01.png。支持 JPG、PNG 等静帧，预先取景至横屏 16:9。audio 是项目内的相对路径，@default 选择内置配乐，空字符串代表静音。只处理可信的本地媒体。字幕不使用换行或竖线。按 shots 顺序播放，固定 30 fps，使用整数帧。

- key 是稳定素材号，默认用图片路径。复用同一张图要换 key。项目间使用不同 project 名称。revised=true 标出改稿。
- tone 可用 ivory、ink、inkGlow、inkEN、ivoryEN、shadow、shadowCN。role 为 scene、lead 或 title，后两种分别将整句淡入 5 帧和 7 帧。字在镜头运动后叠加。
- zoom 默认 0，0.02 轻推，-0.04 轻拉，绝对值上限 0.12。短镜锁定，末镜可轻拉远。
- effect 默认 none。可选 specks、dust、fog、dew、steam、lanterns 等，位置见 scripts/motion.cpp。seed 控制特效随机序列。仅在位置匹配时使用，别把原片特效照搬到新城市。

## 交付

```sh
python scripts/arc.py check work/film.json
python scripts/arc.py review work/film.json --out work/review1
python scripts/arc.py preview work/film.json --out work/preview1
python scripts/arc.py render work/film.json --out work/export1 --clean
```

使用新输出目录。check 核对清单、路径和总帧数。review 输出可放大和批注的离线无字审图页，意见保存在当前浏览器，记得汇总导出。preview 输出带字总览和 SRT。用户同意合成后再 render，输出正片、总览和双语 SRT。--clean 额外导出保留配乐的无字版。--silent 可临时静音。导出需预留每镜约 15 MB 临时磁盘空间。

默认自动选择引擎。Windows 默认使用 portable，macOS 和 Linux 检测到 clang++ 或 g++ 时使用 native。--engine portable 在三平台均无需编译器，保留推拉、淡入淡出和字幕，不渲染粒子等特效。--engine native 需要可编译 C++17 的 clang++ 或 g++。若编译失败，改用 portable 并告知简化内容。片尾、最短镜和中英文字形必须人工查看，核实音轨、时长与切点。跨平台字体差异会影响字宽。
