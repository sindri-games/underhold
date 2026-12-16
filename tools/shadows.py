"""Directional opacity masks for the two visible layers inside a rock face."""

import json
from pathlib import Path
from PIL import Image

MASKS = [f"shade-{i}" for i in range(32)]


def bake():
    atlas = Image.new("RGBA", (96 * 16, 192))
    for index in range(32):
        for py in range(96):
            y = py % 32
            for px in range(96):
                x = px % 32
                # N/E/S/W. Distance to the nearest illuminated edge.
                distance = min(
                    [32]
                    + [
                        d
                        for bit, d in enumerate((y, 31 - x, 31 - y, x))
                        if index & (1 << bit)
                    ]
                )
                depth = (index // 16) + distance / 32
                alpha = (
                    255 if index % 16 == 0 else round(255 * min(1, 0.04 + 0.48 * depth))
                )
                atlas.putpixel(
                    (index % 16 * 96 + px, index // 16 * 96 + py), (5, 8, 18, alpha)
                )
    # Surround every mask with copies to avoid leaking a neighbouring atlas
    # entry when a tile edge falls exactly on a sample centre.
    atlas.save("art/shade.png")
    names = []
    for row in range(6):
        for col in range(48):
            name = f"pad-{row}-{col}"
            if row % 3 == 1 and col % 3 == 1:
                name = MASKS[row // 3 * 16 + col // 3]
            names.append(name)
    Path("art/shade.sheet").write_text(
        json.dumps(
            dict(
                format_version=1,
                anchor="center",
                grid=dict(columns=48, rows=6, names=names),
            )
        )
    )
