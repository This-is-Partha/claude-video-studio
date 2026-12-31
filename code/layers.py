"""Layered scene math (v4.6): parallax depths + camera pan/zoom.

A scene is a stack of transparent sheets, back to front:
    sky -> far -> mid -> ground -> characters -> foreground
Each sheet has a depth 0..1 (0 = infinitely far, 1 = at the camera).
When the camera pans, near sheets move more than far sheets: that
difference is parallax, and it is what makes a flat cartoon feel deep.

Camera moves are eased (never linear) and expressed in frame fractions,
so the same scene list renders vertical and landscape unchanged.
"""

try:
    from easing import camera as _cam_ease, lerp
except ImportError:  # imported as a package module
    from .easing import camera as _cam_ease, lerp

# Standard sheet depths. Painters and the engine share these numbers.
DEPTHS = {
    "sky": 0.0,
    "far": 0.25,
    "mid": 0.55,
    "ground": 0.8,
    "character": 0.9,
    "foreground": 1.0,
}


def layer_offset(depth, cam_x, cam_y, width, height):
    """Pixel offset for a sheet at `depth` under a camera pan.

    cam_x/cam_y are camera travel in frame fractions (0.1 = camera moved
    right by 10% of frame width). Sheets shift opposite the camera,
    scaled by depth: sky barely moves, foreground moves fully.
    """
    return (-cam_x * depth * width, -cam_y * depth * height)


def camera_at(scene_cam, t01):
    """Camera state at scene progress t01 (0..1), eased.

    scene_cam keys (all optional):
        pan:  [x0, x1]  horizontal travel in frame fractions
        tilt: [y0, y1]  vertical travel in frame fractions
        zoom: [z0, z1]  scale, 1.0 = normal, 1.3 = 30% closer
    Returns (cam_x, cam_y, zoom).
    """
    scene_cam = scene_cam or {}
    p = _cam_ease(t01)
    pan = scene_cam.get("pan", [0.0, 0.0])
    tilt = scene_cam.get("tilt", [0.0, 0.0])
    zoom = scene_cam.get("zoom", [1.0, 1.0])
    return (lerp(pan[0], pan[1], p), lerp(tilt[0], tilt[1], p),
            lerp(zoom[0], zoom[1], p))


def apply_zoom(img, zoom, focus=(0.5, 0.55)):
    """Crop-zoom a finished frame. zoom<=1 returns img unchanged.

    Renderers draw slightly overscanned (see scene_engine.OVERSCAN) so a
    zoom up to that factor never shows empty edges.
    """
    if zoom <= 1.001:
        return img
    w, h = img.size
    cw, ch = int(w / zoom), int(h / zoom)
    cx, cy = focus[0] * w, focus[1] * h
    x0 = max(0, min(w - cw, int(cx - cw / 2)))
    y0 = max(0, min(h - ch, int(cy - ch / 2)))
    return img.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h))
