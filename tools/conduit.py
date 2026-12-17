"""Copper supply trunks. Bits 1,2,4,8 connect north, east, south, west."""

from PIL import Image, ImageDraw
from pathlib import Path
import json

NAMES = [f"bus-{i}" for i in range(32)]


def bake():
    sheet = Image.new("RGBA", (512, 64))
    for i in range(32):
        tile = Image.new("RGBA", (32, 32))
        d = ImageDraw.Draw(tile)
        live = i >= 16
        color = "#4cffdc" if live else "#ff6641"
        for bit, end in enumerate([(16, -2), (33, 16), (16, 33), (-2, 16)]):
            if i & (1 << bit):
                for width, ink in [
                    (9, "#090d18"),
                    (7, "#97512f"),
                    (5, "#242235"),
                    (2, color if live else "#543a38"),
                ]:
                    d.line([(16, 16), end], ink, width)
        d.rounded_rectangle((10, 10, 22, 22), 3, "#141925", "#af7853")
        d.rectangle((12, 12, 20, 20), "#294456" if live else "#622e25")
        d.line((13, 16, 19, 16), color, 2)
        if live:
            d.line((16, 13, 16, 19), color, 2)
            d.point((16, 16), "white")
        sheet.paste(tile, (i % 16 * 32, i // 16 * 32))
    sheet.save("art/bus.png")
    Path("art/bus.sheet").write_text(
        json.dumps(
            dict(
                format_version=1,
                anchor="center",
                grid=dict(columns=16, rows=2, names=NAMES),
            )
        )
    )


LIGHTS = [f"spill-{i}" for i in range(9)] + ["standby"]


def lighting():
    """A radial glow over a 3x3 footprint. Corners mark the relay underfoot."""
    import math

    sheet = Image.new("RGBA", (96, 128))
    for i in range(10):
        tile = Image.new("RGBA", (32, 32))
        online = i != 9
        if online:
            for y in range(32):
                for x in range(32):
                    radius = math.hypot(
                        x + 32 * (i % 3) - 47.5, y + 32 * (i // 3) - 47.5
                    )
                    tile.putpixel(
                        (x, y),
                        (54, 251, 230, int(115 * max(0, 1 - radius / 48) ** 1.5)),
                    )
        if i in (4, 9):
            d = ImageDraw.Draw(tile)
            color = "#66fff6" if online else "#ff6138"
            for x, dx in [(1, 1), (30, -1)]:
                for y, dy in [(2, 1), (29, -1)]:
                    path = [(x + dx * 6, y), (x, y), (x, y + dy * 6)]
                    d.line(path, "#010917", 4)
                    d.line(path, color, 2)
                d.line((x, 13, x, 18), color, 2)
                if online:
                    d.line((x - 1, 15, x + 1, 15), "white", 2)
        sheet.paste(tile, (i % 3 * 32, i // 3 * 32))
    sheet.save("art/beacons.png")
    Path("art/beacons.sheet").write_text(
        json.dumps(
            dict(
                format_version=1,
                anchor="center",
                grid=dict(columns=3, rows=4, names=LIGHTS + ["pad-a", "pad-b"]),
            )
        )
    )
