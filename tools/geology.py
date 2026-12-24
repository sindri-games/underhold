"""Survey overlays preserve all material IDs and cavities in the first release."""

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

NAMES = ["fracture", "rich", "hot"]
THERMAL = 31


def deposits(cells, width, seed):
    tiles = []
    for i, rock in enumerate(cells):
        x = i % width
        depth = i // width + 1
        # A meandering western fault and two parallel east-dipping ore belts.
        fault = width // 2 - 6 + round(math.sin((depth + seed % 7) * 0.43) * 3)
        belt = (x + depth // 3 + seed % 11) % 12
        tile = None
        if rock in (0, 1, 2, 3) and depth >= 6 and abs(x - fault) <= 1:
            tile = 0
        elif rock in (4, 5, 6) and depth >= 10 and (belt < 4 or depth >= THERMAL):
            tile = 1
        elif rock in (2, 3) and depth >= THERMAL:
            tile = 2
        tiles.append(tile)
    return tiles


def bake():
    atlas = Image.new("RGBA", (96, 32))
    d = ImageDraw.Draw(atlas)
    for line in [
        [(1, 30), (11, 19), (9, 14), (20, 11), (25, 1)],
        [(11, 18), (20, 21), (29, 18)],
        [(17, 12), (10, 7), (11, 2)],
    ]:
        d.line(line, "#0c1424", 4)
        d.line(line, "#7ac4b9", 1)
    for x, y in [(38, 8), (57, 22), (55, 6), (40, 26)]:
        d.line((x - 3, y, x + 3, y), "#ffab40", 2)
        d.line((x, y - 3, x, y + 3), "#fff1ac", 1)
    for i in range(3):
        x = 65 + i * 11
        y = 9 + i * 8
        path = [(x, y), (x + 5, y - 3), (x + 8, y - 1), (x + 9, y - 5)]
        d.line(path, (223, 41, 43, 70), 6)
        d.line(path, (255, 92, 49, 180), 1)
    atlas.save("art/strata.png")
    Path("art/strata.sheet").write_text(
        json.dumps(
            dict(
                format_version=1,
                anchor="center",
                grid=dict(columns=3, rows=1, names=NAMES),
            )
        )
    )
    # Heat and oxygen warnings fade through the corners without hiding ore.
    # The echo closes in from the same corners in violet.
    for name, color, strength in [
        ("heat", (255, 58, 14), 165),
        ("dread", (104, 34, 214), 205),
    ]:
        fog = Image.new("RGBA", (256, 144))
        for y in range(144):
            for x in range(256):
                radius = ((x - 127.5) / 128) ** 2 + ((y - 71.5) / 72) ** 2
                edge = max(0, min(1, (radius - 0.48) / 1.42))
                fog.putpixel((x, y), (*color, int(strength * edge**2)))
        fog.save(f"art/{name}.png")
