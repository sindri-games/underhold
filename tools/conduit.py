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
