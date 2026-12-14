"""One-time setup, confined to the installed skill's .venv."""
import argparse
import hashlib
import os
import subprocess
import sys
import urllib.request
import venv

import runtime as rt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--no-download-font", action="store_true", help="Only use existing fonts")
    p.add_argument("--with-noto", action="store_true", help="Install Noto even if a system font exists")
    p.add_argument("--fonts-only", action="store_true", help=argparse.SUPPRESS)
    args = p.parse_args()
    if not args.fonts_only:
        if sys.version_info < (3, 9):
            raise SystemExit("Use Python 3.9+ (recommended 3.12)")
        if not rt.PYTHON.is_file():
            venv.create(rt.VENV, with_pip=True, symlinks=os.name != "nt")
        subprocess.run([str(rt.PYTHON), "-m", "pip", "install", "--only-binary=:all:",
                        "-r", str(rt.ROOT/"requirements.txt")], check=True)
        subprocess.run([str(rt.PYTHON), __file__, "--fonts-only", *sys.argv[1:]], check=True)
        return

    need = args.with_noto
    try:
        rt.fonts()
    except ValueError:
        need = True
    if need and not args.no_download_font and not os.getenv("ARC_FONT_CN"):
        if not rt.FONT.exists() or hashlib.sha256(rt.FONT.read_bytes()).hexdigest() != rt.FONT_SHA:
            print("Fetching Noto Serif CJK SC (SIL OFL 1.1)", flush=True)
            with urllib.request.urlopen(rt.FONT_URL, timeout=90) as response:
                data = response.read(32 * 1024 * 1024)
            if hashlib.sha256(data).hexdigest() != rt.FONT_SHA:
                raise ValueError("Font checksum mismatch. No font was installed.")
            rt.FONT.parent.mkdir(parents=True, exist_ok=True)
            rt.FONT.write_bytes(data)
    rt.doctor()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Setup failed: {exc}")
