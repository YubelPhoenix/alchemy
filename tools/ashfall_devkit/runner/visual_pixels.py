"""Shared decoded checkpoint identity. PNG metadata is not rendered artwork."""
import hashlib
from io import BytesIO
from PIL import Image


def decode_png(raw, kind):
    if kind not in ('native_frame', 'map_render', 'synthetic_frame'):
        raise ValueError('unknown image kind')
    with Image.open(BytesIO(raw)) as im:
        if im.format != 'PNG' or getattr(im, 'n_frames', 1) != 1:
            raise ValueError('single-frame PNG required')
        if kind in ('native_frame', 'synthetic_frame') and im.size != (240, 160):
            raise ValueError('visual checkpoint is not a native 240x160 frame')
        if im.width * im.height > 4_194_304:
            raise ValueError('image exceeds review pixel budget')
        # Alpha is significant for map renders. Native frames must be opaque.
        rgba = im.convert('RGBA')
        if kind != 'map_render':
            if rgba.getchannel('A').getextrema() != (255, 255):
                raise ValueError('native-size frame is not opaque')
            return rgba.convert('RGB')
        return rgba


def pixel_hash(im):
    return hashlib.sha256(im.tobytes()).hexdigest()
