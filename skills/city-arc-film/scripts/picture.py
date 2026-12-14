"""Cross-platform typesetting and a frame renderer that needs no native compiler."""
import sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageFilter, ImageFont, ImageDraw

SIZE = (1920, 1080)


@lru_cache(maxsize=6)
def face(spec, size):
    return ImageFont.truetype(spec[0], size, index=spec[1])


def label(shot, fonts):
    cn, en = fonts
    tone = shot.get('tone', 'ivory')
    dark = tone.startswith('ink')
    ink = (17, 33, 40) if dark else (255, 252, 239)
    contrast = (255, 237, 195) if dark else (7, 8, 10)
    layer = Image.new('RGBA', SIZE)
    for lang, font, size, y in [('cn', cn, 80 if shot.get('role') == 'title' else 66, 306),
                                 ('en', en, 34, 405)]:
        text = shot[lang]
        f = face(font, size)
        x0, y0, x1, y1 = f.getbbox(text)
        mask = Image.new('L', (x1-x0, y1-y0))
        ImageDraw.Draw(mask).text((-x0, -y0), text, font=f, fill=255)
        if lang == 'en' and 'narrow' not in f.getname()[0].lower():
            mask = mask.resize((max(1, round(mask.width * .82)), mask.height), Image.Resampling.LANCZOS)
        if mask.width > 1640:
            raise ValueError('Shorten subtitle: ' + text)
        pad = 24
        region = Image.new('L', (mask.width+2*pad, mask.height+2*pad))
        region.paste(mask, (pad, pad))
        enhance = tone in ('shadow', 'inkGlow') or tone.endswith(lang.upper())
        shadow = region.filter(ImageFilter.MaxFilter(5 if enhance else 3)).filter(
            ImageFilter.GaussianBlur(3 if enhance else 2))
        block = Image.new('RGBA', region.size, contrast)
        block.putalpha(shadow)
        block.paste(ink + (255,), (0, 0, *region.size), region)
        layer.alpha_composite(block, (960 - region.width//2, y - region.height//2))
    return layer


def plate(path):
    with Image.open(path) as im:
        if abs(im.width/im.height - 16/9) >= .02:
            raise ValueError(f'{path.name}: expected 16:9')
        return im.convert('RGB').resize(SIZE, Image.Resampling.LANCZOS)


def render(mode):
    shots = [line.split() for line in sys.stdin if line.strip()]
    left = sum(int(s[0]) for s in shots)
    out = sys.stdout.buffer
    for i, (length, _, _, fade, zoom) in enumerate(shots, 1):
        length, fade, zoom = int(length), int(fade), float(zoom)
        base = Image.frombytes('RGB', SIZE, Path(f'rgb/{i}.rgb').read_bytes())
        if mode != 'clean':
            overlay = Image.frombytes('RGBA', SIZE, Path(f'labels/{i}.rgba').read_bytes())
            box = overlay.getbbox()
            overlay = overlay.crop(box)
        cached = None
        for frame in ([length//2] if mode == 'preview' else range(length)):
            remaining = left - frame
            stable = not zoom and (mode == 'clean' or frame + 1 >= fade) and remaining > 9
            if stable and cached is not None:
                out.write(cached)
                continue
            if zoom:
                u = frame/(length-1)
                z = 1 + (zoom*u if zoom > 0 else -zoom*(1-u)*(1-.26*u))
                x, y = 960/z, 540/z
                image = base.resize(SIZE, Image.Resampling.BICUBIC, box=(960-x, 540-y, 960+x, 540+y))
            else:
                image = base.copy()
            if mode != 'clean':
                alpha = overlay.getchannel('A')
                if frame+1 < fade:
                    t = (frame+1)/fade
                    alpha = alpha.point(lambda v: round(v*t*t*(3-2*t)))
                image.paste(overlay, box[:2], alpha)
            if remaining <= 9:
                u = (10-remaining)/9
                image = image.point(lambda v: round(v*(1-.3*u*u*(3-2*u))))
            pixels = image.tobytes()
            if stable:
                cached = pixels
            out.write(pixels)
        left -= length


if __name__ == '__main__':
    render(sys.argv[1])
