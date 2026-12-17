"""Broken field chronographs. Each powered trace repeats the same pulse."""

import json
from pathlib import Path
from PIL import Image, ImageDraw

SITES = [(18, 10), (27, 19), (25, 34)]
NAMES = ["silent-" + str(i) for i in range(3)] + [
    "received-" + str(i) for i in range(3)
]


def bake():
    sheet = Image.new("RGBA", (192, 32))
    for i in range(6):
        tile = Image.new("RGBA", (32, 32))
        d = ImageDraw.Draw(tile)
        lamp = "#62ffe6" if i >= 3 else "#ffc46d"
        for x in (6, 21):
            d.rectangle((x, 24, x + 4, 31), "#080d19")
            d.line((x + 2, 25, x + 2, 30), "#76626b", 2)
        d.line((8, 13, 5, 2), "#ad8880", 2)
        d.line((10, 12, 12, 6), "#675971")
        d.line((27, 16, 30, 18, 28, 29, 20, 31), "#9d5838", 2)
        d.polygon(
            [(3, 12), (7, 8), (25, 8), (28, 11), (28, 26), (25, 28), (3, 28)],
            "#38374b",
            "#090b16",
        )
        d.line((5, 12, 8, 9, 24, 9, 26, 11), "#d89868")
        d.rectangle((5, 12, 25, 22), "#070d1a", "#58627c")
        d.line((7, 18, 10, 18, 12, 15, 15, 20, 18, 14, 20, 18, 23, 18), lamp)
        d.line((5, 24, 12, 24), "#895e41", 2)
        for j in range(1 + i % 3):
            d.line((23 - 3 * j, 24, 23 - 3 * j, 25), lamp)
        for r in range(4, 0, -1):
            d.ellipse((5 - r, 2 - r, 5 + r, 2 + r), lamp + f"{220//r**2:02x}")
        d.point((5, 2), "white")
        sheet.paste(tile, (i * 32, 0))
    sheet.save("art/recorders.png")
    Path("art/recorders.sheet").write_text(
        json.dumps(
            dict(
                format_version=1,
                anchor="center",
                grid=dict(columns=6, rows=1, names=NAMES),
            )
        )
    )
