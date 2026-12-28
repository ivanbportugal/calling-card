"""Rebuilds the logo as 3 same-size transparent PNG layers for the intro animation.

Usage (needs pillow + numpy):
    python3 tool/generate_logo_layers.py

Reads assets/icon/CallingCard.png (lettering is lifted from it), writes
assets/logo/{envelope_back,card,envelope_front}.png and
assets/icon/CallingCardSplash.png (card tucked in, first frame of the intro). Every layer is 1376x1285,
so stacking them at the same size lines them up with the original logo.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'assets/icon/CallingCard.png'
OUT = ROOT / 'assets/logo'
W, H = 1376, 1285
SS = 3  # supersampling for smooth edges

ENV_BACK = (89, 37, 44, 255)
ENV_FRONT = (120, 50, 60, 255)
SEAM = (89, 37, 44, 255)
CARD = (239, 234, 224, 255)

# Card geometry (measured off the original logo).
CARD_CENTER = (772, 548)
CARD_ANGLE = -39.0  # degrees, long axis
CARD_W, CARD_H = 990, 582  # outer size, scallops included
SCALLOP_R = 58
SCALLOP_INSET = 35  # core rect sits this far inside the outer edge


def canvas():
    return Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))


def finish(img):
    return img.resize((W, H), Image.LANCZOS)


def s(pts):
    return [(x * SS, y * SS) for x, y in pts]


def envelope_back():
    img = canvas()
    ImageDraw.Draw(img).rectangle(
        [28 * SS, 495 * SS, 1343 * SS, 1258 * SS], fill=ENV_BACK)
    return finish(img)


def envelope_front():
    img = canvas()
    d = ImageDraw.Draw(img)
    d.polygon(s([(28, 495), (683, 968), (1062, 1258), (28, 1258)]), fill=ENV_FRONT)
    d.polygon(s([(1343, 495), (683, 968), (1062, 1258), (1343, 1258)]), fill=ENV_FRONT)
    d.line(s([(683, 968), (1062, 1258)]), fill=SEAM, width=3 * SS)
    return finish(img)


def to_world(u, v):
    a = math.radians(CARD_ANGLE)
    c, sn = math.cos(a), math.sin(a)
    return (CARD_CENTER[0] + u * c - v * sn, CARD_CENTER[1] + u * sn + v * c)


def card():
    img = canvas()
    d = ImageDraw.Draw(img)
    hw, hh = CARD_W / 2 - SCALLOP_R, CARD_H / 2 - SCALLOP_R  # circle centres
    cw, ch = CARD_W / 2 - SCALLOP_INSET, CARD_H / 2 - SCALLOP_INSET
    d.polygon(s([to_world(-cw, -ch), to_world(cw, -ch),
                 to_world(cw, ch), to_world(-cw, ch)]), fill=CARD)
    nu = round(2 * hw / 94)
    nv = round(2 * hh / 94)
    centers = []
    for i in range(nu + 1):
        u = -hw + 2 * hw * i / nu
        centers += [(u, -hh), (u, hh)]
    for j in range(1, nv):
        v = -hh + 2 * hh * j / nv
        centers += [(-hw, v), (hw, v)]
    r = SCALLOP_R * SS
    for u, v in centers:
        x, y = to_world(u, v)
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=CARD)
    out = finish(img)

    # Lettering: pull the grey ink out of the original as an alpha mask.
    src = np.asarray(Image.open(SRC).convert('RGBA')).astype(float)
    r_, g_, b_, a_ = src[..., 0], src[..., 1], src[..., 2], src[..., 3]
    greyish = (np.abs(r_ - b_) < 18) & (a_ > 0)
    ink = np.clip((239 - r_) / (239 - 81), 0, 1) * greyish
    ink[: , :] *= (a_ / 255)
    ink = np.where(ink < 0.04, 0, ink)
    text = np.zeros((H, W, 4), dtype=np.uint8)
    text[..., 0:3] = 81
    text[..., 3] = (ink * 255).astype(np.uint8)
    return Image.alpha_composite(out, Image.fromarray(text, 'RGBA'))


# How far the card starts below its resting spot (px in the 1376x1285 frame).
# Keep in sync with `cardStartOffset` in lib/intro/logo_intro.dart.
CARD_START_OFFSET = 400


def splash_start(layers):
    """First animation frame (card tucked in), used as the native splash image."""
    card_shifted = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    card_shifted.paste(layers['card'], (0, CARD_START_OFFSET))
    # The card must not poke out of the bottom of the envelope.
    card_shifted.paste((0, 0, 0, 0), (0, 1258, W, H))
    comp = layers['envelope_back']
    for im in (card_shifted, layers['envelope_front']):
        comp = Image.alpha_composite(comp, im)
    return comp


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    layers = {'envelope_back': envelope_back(), 'card': card(),
              'envelope_front': envelope_front()}
    for name, im in layers.items():
        im.save(OUT / f'{name}.png', optimize=True)
    splash_start(layers).save(OUT.parent / 'icon/CallingCardSplash.png', optimize=True)
    comp = layers['envelope_back']
    for n in ('card', 'envelope_front'):
        comp = Image.alpha_composite(comp, layers[n])
    comp.save(Path(__file__).resolve().parent / '_logo_preview.png')


if __name__ == '__main__':
    main()
