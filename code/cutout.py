"""Background cutout (v4.0): character photo -> transparent PNG that can
sit inside any scene, or big text behind the head.

Uses rembg when available; otherwise a border flood-fill fallback that
works on plain backgrounds. Honest about which path ran.
"""
from collections import deque

from PIL import Image


def cutout(image_path, out_path):
    try:
        from rembg import remove
        with open(image_path, "rb") as f:
            result = remove(f.read())
        with open(out_path, "wb") as f:
            f.write(result)
        return out_path, "rembg"
    except ImportError:
        img = _flood_fill_cutout(Image.open(image_path).convert("RGB"))
        img.save(out_path)
        return out_path, "flood-fill fallback (plain backgrounds only)"


def _flood_fill_cutout(img, tolerance=32):
    w, h = img.size
    px = img.load()
    bg = px[0, 0]
    seen = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    while q:
        x, y = q.popleft()
        if seen[y][x]:
            continue
        r, g, b = px[x, y]
        if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) > tolerance * 3:
            continue
        seen[y][x] = True
        for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx]:
                q.append((nx, ny))
    out = Image.new("RGBA", (w, h))
    op = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            op[x, y] = (r, g, b, 0 if seen[y][x] else 255)
    return out
