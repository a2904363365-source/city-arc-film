# City Arc Film · 城市同弧宣传片

[English](README_EN.md)　／　[观看葫芦岛样片](examples/huludao/huludao.mp4)　／　[查看 34 镜脚本](examples/huludao/film.json)

**用一道圆弧打开一座城。** 让城墙、花瓣、山脊和海岸的轮廓在同一位置相接。这个 Codex Skill 从城市选景开始，带你完成分镜、试图、审图、双语字幕和音乐快切。

[![山海之间，葫芦岛。点击打开 20 秒样片](examples/huludao/cover.jpg)](examples/huludao/huludao.mp4)

《山海之间，葫芦岛》｜20 秒 · 34 镜 · 30 fps · 16:9 · 内置原曲或自选音乐

## 在 Codex 里使用

在 GitHub 上打开 [skills/city-arc-film](skills/city-arc-film)，复制页面地址，替换下方的「目录链接」后发给 Codex。

> 请用 $skill-installer 安装这个 GitHub 目录里的技能。「目录链接」

也可以解压发布包，将包含 SKILL.md 的整个 city-arc-film 文件夹放进用户主目录下的 `.agents/skills/`。已有同名技能时先备份，避免覆盖。重新打开 Codex 后试试这句。

> 用 $city-arc-film 为我做一条青岛宣传片，突出海边的老城与夏天，先给我完整分镜。

1. **选方案。** 查看逐镜选材、弧线、配色、中英字幕及实景来源。
2. **试两张。** 先选一处地标和一张反差明显的特写。也可直接同意整批出图。
3. **审图。** 打开离线网页，按方向键切换画面，标记要保留、调整或重做的镜头，汇总批注后发回 Codex。
4. **合成。** 确认后导出 1080p 正片、双语 SRT 和带字总览。可另存无字版。

分镜不需要本地依赖。生成新图需要宿主的生图能力，也可以使用自己的 16:9 底图。合成使用静帧、推拉与可选特效。脚本不调用付费模型 API。

## 用葫芦岛示例试跑

下载完整仓库并解压，在仓库根目录运行以下命令。推荐 Python 3.12。macOS / Linux 可以把 python 换成 python3，Windows 可用 py -3。首次安装需要网络，依赖装在技能自己的 .venv 内。

```sh
python skills/city-arc-film/scripts/setup.py
python skills/city-arc-film/scripts/arc.py doctor
python skills/city-arc-film/scripts/arc.py review examples/huludao/film.json --out build/review
python skills/city-arc-film/scripts/arc.py render examples/huludao/film.json --out build/film --clean
```

打开 `build/review/审图.html` 查看 34 张图，打开 `build/film/正片.mp4` 看合成效果。二次运行请换一个输出目录。只安装 Skill 的用户可以直接创作新项目，示例工程单独放在仓库的 examples 下。

![塔山、梨花、灵山、龙回头、白梨与龙湾的弧线](examples/huludao/gallery.jpg)

## 系统与配乐

| 功能 | 所需环境 |
| --- | --- |
| 普通合成 | Windows、macOS、Linux。Python 3.9+，安装脚本自动准备 Pillow、FFmpeg 和缺少的中文字体 |
| 光粒、雾气、水面等附加效果 | 另需 clang++ 或 g++ 支持 C++17。Windows 默认使用免编译模式 |
| 选图和生图 | 由宿主提供。运行随附示例无需模型、账号或 API 密钥 |

若没有编译器，指定 `--engine portable` 即可保留字幕、镜头推拉与淡入淡出。不同平台字体与渲染效果会有细微差异。[安装排错、镜头字段与换曲流程](skills/city-arc-film/references/production.md)

默认配乐从零秒开始。给新项目加 `--audio music.wav` 可自动寻找起音并调整切点。也可以用 `--silent` 静音。样片中的部分地貌、光线与镜头为艺术创作。

## 许可

[MIT](LICENSE) 适用于代码、技能指令和文档。原曲和示例媒体另计，公开使用前请核实授权。[素材说明与第三方声明](skills/city-arc-film/NOTICE.md)
