"""Runtime discovery is offline. Only setup.py installs software or downloads a font."""
import os
from functools import lru_cache
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
FONT = VENV / "fonts" / "NotoSerifCJKsc-Regular.otf"
FONT_URL = ("https://raw.githubusercontent.com/notofonts/noto-cjk/Serif2.003/"
            "Serif/OTF/SimplifiedChinese/NotoSerifCJKsc-Regular.otf")
FONT_SHA = "2a2eae2628df83556c54018c41e20fa532c1b862c5256ae8b3f23feb918d12ca"


@lru_cache(maxsize=1)
def ffmpeg():
    if os.environ.get("ARC_FFMPEG"):
        return os.environ["ARC_FFMPEG"]
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        if shutil.which("ffmpeg"):
            return shutil.which("ffmpeg")
        raise ValueError("FFmpeg missing. Run scripts/setup.py or set ARC_FFMPEG.")


def fonts():
    from PIL import ImageFont
    win = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    mac = Path("/System/Library/Fonts/Supplemental")
    linux = Path("/usr/share/fonts")
    choices = [(mac/"Songti.ttc", 6), (win/"simsun.ttc", 0), (FONT, 0),
               (linux/"opentype/noto/NotoSerifCJK-Regular.ttc", 2),
               (linux/"opentype/noto/NotoSansCJK-Regular.ttc", 2),
               (win/"msyh.ttc", 0)]
    if os.getenv("ARC_FONT_CN"):
        choices = [(Path(os.environ["ARC_FONT_CN"]), int(os.getenv("ARC_FONT_INDEX", 0)))]
    latin = [(mac/"Arial Narrow.ttf", 0), (win/"ARIALN.TTF", 0), (win/"arial.ttf", 0),
             (linux/"truetype/dejavu/DejaVuSans.ttf", 0)]
    if os.getenv("ARC_FONT_EN"):
        latin = [(Path(os.environ["ARC_FONT_EN"]), 0)]

    def find(options, sample):
        for path, index in options:
            if not path.is_file():
                continue
            try:
                face = ImageFont.truetype(str(path), 40, index=index)
                if len({bytes(face.getmask(c)) for c in sample}) == len(sample):
                    return str(path), index
            except OSError:
                continue
        raise ValueError("Font unavailable for " + sample + ". Run setup.py or set ARC_FONT_CN / ARC_FONT_EN.")
    cn = find(choices, "城市山海")
    return cn, find(latin + ([] if os.getenv("ARC_FONT_EN") else [cn]), "AZMJ")


def doctor():
    import PIL
    exe = ffmpeg()
    flags = subprocess.check_output([exe, "-hide_banner", "-encoders"])
    for name in (b"libx264 ", b" aac "):
        if name not in flags:
            raise ValueError("FFmpeg encoder missing: " + name.decode())
    print("Python", sys.version.split()[0], "Pillow", PIL.__version__)
    print("FFmpeg (H.264 + AAC)", exe)
    for face in fonts():
        print("Font", *face)
    print("Optional C++ effects:", shutil.which("clang++") or shutil.which("g++") or "not installed")
    print("Ready")
