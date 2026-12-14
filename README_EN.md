# City Arc Film

[简体中文](README.md) · [Watch the Huludao film](examples/huludao/huludao.mp4) · [Explore the timeline](examples/huludao/film.json)

Match a coastline to a flower petal, then cut to a hill at the same height. This Codex skill builds a city portrait around a single curve. It plans the shots, assembles a review gallery, and renders bilingual captions to the beat of your music.

[![Between Mountains and Sea · Huludao](examples/huludao/cover.jpg)](examples/huludao/huludao.mp4)

**Huludao** · 20 seconds · 34 shots · 30 fps · 16:9

## Use it in Codex

Open [the skill folder](skills/city-arc-film) on GitHub. Copy its URL and ask Codex to install it with `$skill-installer`. For a manual install, copy the folder containing SKILL.md to `~/.agents/skills/city-arc-film`. Back up any previous version first. Restart Codex, then try this prompt.

> Use $city-arc-film to plan a 20-second film about Qingdao. Show me the complete shot list in English, with Chinese and English captions, before generating any images.

- Review the landmarks, sources, arc shapes, transitions, colors and captions. Pick two test shots or approve the full batch.
- Open the offline review page and use the arrow keys to move through it. Mark shots and copy the feedback into Codex.
- Approve the cut to export a 1080p MP4, a contact sheet and SRT subtitles. Add `--clean` to also export a copy without captions.

The host provides image generation. You can supply your own 16:9 stills. The renderer animates stills with camera moves and optional effects. The sample requires no model account or API key.

## Run the sample

Download the complete repository. From its root, run these commands with Python 3.9 or newer (3.12 recommended). Use python3 on macOS or Linux and py -3 on Windows if needed. First-time setup downloads dependencies into the skill’s own .venv.

```sh
python skills/city-arc-film/scripts/setup.py
python skills/city-arc-film/scripts/arc.py doctor
python skills/city-arc-film/scripts/arc.py review examples/huludao/film.json --out build/review
python skills/city-arc-film/scripts/arc.py render examples/huludao/film.json --out build/film --clean
```

Open `build/review/审图.html` and `build/film/正片.mp4`. Pick a fresh output directory each time. The standalone skill package includes the reference sheet and score. The 34 sample stills and video are in the full repository.

![Six matched compositions from the Huludao film](examples/huludao/gallery.jpg)

## Rendering options

Use `--engine portable` for camera motion, fades and bilingual titles on Windows, macOS and Linux. Native particle and lighting effects require a C++17 compiler (clang++ or g++). Windows defaults to portable mode. On macOS and Linux the default engine uses a compiler when available. Fonts and motion effects can differ from the original.

Setup installs Pillow and imageio-ffmpeg. If no supported Chinese font is available, it downloads and verifies Noto Serif CJK SC. Use `--no-download-font` to disable font downloads. Set `ARC_FONT_CN` and `ARC_FONT_EN` to local font files or `ARC_FFMPEG` to an FFmpeg executable with H.264 and AAC encoders. Leave about 15 MB of temporary space per shot.

To use your own track, run `python skills/city-arc-film/scripts/arc.py retime examples/huludao/film.json --audio music.wav --out examples/huludao/custom.json` with a track at least 20 seconds long. Render the new JSON. The script adjusts the cuts to detected onsets. Check the timing by ear. Use `--silent` for a silent render.

## License

The [MIT license](LICENSE) covers project code, instructions and documentation. Music and sample media are separate. Check the [asset notices](skills/city-arc-film/NOTICE.md) before publishing or redistributing.
