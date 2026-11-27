"""Render orthographic review images from the reimported r2j STEP."""

from pathlib import Path

import build123d as cad
import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).parent
ASSEMBLY = ROOT / "Magnetide-v21r2j-review.step"
WINDOWS_FONTS = Path("C:/Windows/Fonts")
WIDTH, HEIGHT = 1400, 900


def unit(v):
    return v / np.linalg.norm(v)


def exploded_offset(name):
    offsets = {"Steel_Top": (0,0,48), "Steel_Bottom": (0,0,-48),
               "Tray_Top": (0,0,10), "Tray_Bottom": (0,0,-10),
               "Cap_Top": (0,0,33), "Cap_Bottom": (0,0,-33),
               "Bellmouth": (-23,0,0), "Rear_Block": (22,0,0),
               "Electrode_P": (0,12,0), "Electrode_N": (0,-12,0),
               "Insulation_Envelope_P": (0,21,0), "Insulation_Envelope_N": (0,-21,0)}
    if name.startswith("Tile_"):
        return (0, 0, 23 if name.startswith("Tile_T") else -23)
    return offsets[name]


def rgb(part):
    return np.array(list(part.color)[:3]) * 255


def paint(pixels, depth, vertices, color):
    x0, y0 = np.maximum(0, np.floor(np.min(vertices[:, :2], axis=0))).astype(int)
    x1, y1 = np.minimum((WIDTH-1, HEIGHT-1),
                        np.ceil(np.max(vertices[:, :2], axis=0))).astype(int)
    a, b, c = vertices
    u, v = b-a, c-a
    area = u[0]*v[1] - u[1]*v[0]
    if abs(area) < .0001 or x1 < x0 or y1 < y0:
        return
    xs, ys = np.meshgrid(np.arange(x0,x1+1)+.5, np.arange(y0,y1+1)+.5)
    px, py = xs-a[0], ys-a[1]
    wb = (v[1]*px-v[0]*py)/area
    wc = (u[0]*py-u[1]*px)/area
    z = a[2] + wb*u[2] + wc*v[2]
    cell = depth[y0:y1+1, x0:x1+1]
    mask = (wb >= 0) & (wc >= 0) & ((wb+wc) <= 1) & (z > cell)
    cell[mask] = z[mask]
    pixels[y0:y1+1,x0:x1+1][mask] = color


def render(assembly, filename, title, subtitle, detail, exploded=False):
    parts = []
    camera = unit(np.array((-1.14, -1.6, 1.05) if not exploded else (-1.1, -2.0, .95)))
    right = unit(np.cross((0, 0, 1), camera))
    up = unit(np.cross(camera, right))
    light = unit(np.array((-1.3, -1.5, 2.6)))
    project = np.stack((right, -up, camera))
    for part in assembly.children:
        v, f = part.tessellate(.045, .15)
        vertices = np.array(list(map(tuple, v)))
        if exploded:
            vertices += exploded_offset(part.label)
        parts.append((part.label, vertices, vertices @ project.T, np.array(f), rgb(part)))
    limits = np.concatenate([x[2] for x in parts])[:, :2]
    lo, hi = limits.min(axis=0), limits.max(axis=0)
    scale = min((WIDTH-185)/(hi[0]-lo[0]), (HEIGHT-270)/(hi[1]-lo[1]))
    depth = np.full((HEIGHT, WIDTH), -np.inf)
    pixels = np.empty((HEIGHT, WIDTH, 3), dtype=np.uint8)
    pixels[:] = (239, 244, 247)
    for name, vertices, projected, facets, color in parts:
        projected[:, :2] = (projected[:, :2] - (lo+hi)/2)*scale + (WIDTH/2, HEIGHT/2+20)
        for face in facets:
            tri = vertices[face]
            normal = np.cross(tri[1]-tri[0], tri[2]-tri[0])
            if np.linalg.norm(normal)<.00001:
                continue
            n = unit(normal)
            if n @ camera < 0:
                continue
            lighting = .56+.39*max(0., float(n @ light))
            paint(pixels, depth, projected[face], np.clip(color*lighting+7,0,255))
    img = Image.fromarray(pixels)
    draw = ImageDraw.Draw(img)
    serif = ImageFont.truetype(str(WINDOWS_FONTS/"georgiab.ttf"), 44)
    small = ImageFont.truetype(str(WINDOWS_FONTS/"segoeui.ttf"), 23)
    draw.rectangle((0,0,WIDTH,145), fill="#163146")
    draw.text((54,27), title, font=serif, fill="white")
    draw.text((56,89), subtitle, font=small, fill="#d0e6f0")
    draw.line((54,HEIGHT-79,WIDTH-54,HEIGHT-79), fill="#9cafb7", width=2)
    draw.text((54,HEIGHT-55), detail, font=small, fill="#243b49")
    img.save(ROOT / filename, optimize=True)


def main():
    assembly = cad.import_step(ASSEMBLY)
    render(assembly, "assembled-review.png", "Magnetide v21-r2j | Assembly",
           "Nominal CAD review candidate · inlet at front · 150 × 81 × 45 mm",
           "40 × 14 mm bore · 120 mm active magnet span · 17 mm face-to-face pole gap")
    render(assembly, "exploded-review.png", "Magnetide v21-r2j | Exploded",
           "Steel yokes, printed inserts, graphite plates and 96 modeled N52 tiles",
           "Teal pieces reserve insulation space. Final terminals, seals and fasteners require validation.",
           exploded=True)


if __name__ == "__main__":
    main()
