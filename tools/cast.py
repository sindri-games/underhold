"""The people of Station 01. Street figures and radio portraits, 64 px each."""

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

INK = "#0a0e1b"
STEEL, SILVER, WHITE = "#424e65", "#a7b4c2", "#fff3cf"
GOLD, ORANGE, RUST = "#ffa338", "#e5651e", "#8d351d"
FRAMES = 6

# skin, skin shade, hair, hair light, coat, coat light, accent
CAST = {
    "odell": ("#c98f6c", "#94593f", "#b9bcc4", "#eceae2", "#27395a", "#3f5a86", GOLD),
    "dot": ("#9a5a3a", "#6b3826", "#24161f", "#4b2c3a", "#d9d2c0", "#fff6e0", "#d43b3b"),
    "bram": ("#d79a75", "#a4603f", "#a8431c", "#e2722e", "#5b3a2a", "#8a5a3c", "#ffcb5c"),
    "ilse": ("#e0b08c", "#ab7355", "#7c8794", "#c3ccd2", "#2f6b52", "#4f9c74", "#c8f06a"),
    "sabine": ("#94573a", "#663526", "#565160", "#96909c", "#8f9db0", "#dfe7ee", "#c99bff"),
    # One from each later claim. They all come up in the same grey suit.
    "tomas": ("#e3b896", "#b07d5c", "#6b4a2c", "#a0733f", "#8f9db0", "#dfe7ee", "#ff8f5c"),
    "juno": ("#c98d62", "#93603c", "#17161f", "#3d3a55", "#8f9db0", "#dfe7ee", "#5ce0c8"),
    "edda": ("#f0cdb2", "#bd8f75", "#e4e2dc", "#ffffff", "#8f9db0", "#dfe7ee", "#ffd75c"),
}
# Everyone who was lost wears a survey suit and keeps the violet a while.
LOST = ["sabine", "tomas", "juno", "edda"]
FACES = ["odell", "dot", "bram", "ilse", "tape", *LOST]


def pen(im):
    d = ImageDraw.Draw(im)

    def box(x, y, w, h, c, edge=None, r=0):
        d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, c, edge)

    return d, box


def figure(name, i):
    """A standing idle. Soles end on pixel 55, like the miner's."""
    skin, shade, hair, shine, coat, light, accent = CAST[name]
    im = Image.new("RGBA", (64, 64))
    d, box = pen(im)
    breath = round(math.sin(math.tau * i / FRAMES))
    lift = 1 if breath > 0 else 0
    wide = {"bram": 4, "dot": -1}.get(name, 0)
    top = {"dot": 3, "ilse": 1}.get(name, 0)
    # Legs and boots stay planted. Everything above the belt breathes.
    legs = {"odell": "#1a2338", "dot": "#32405c", "bram": "#33303c"}.get(name, "#3a4152")
    for x in (25, 34):
        box(x - wide // 2, 42, 7, 12, legs, INK)
        box(x - 1 - wide // 2, 50, 10, 6, "#1b2133", INK, 2)
        box(x + 1 - wide // 2, 51, 5, 1, STEEL)
    y = 27 + top - lift
    hang = 21 if name == "odell" else 17
    box(22 - wide, y, 21 + 2 * wide, hang, coat, INK, 4)
    box(24 - wide, y + 1, 5, hang - 4, light, None, 2)
    if name == "odell":
        d.line((33, y + 3, 33, y + hang - 3), INK)
        for k in range(3):
            box(35, y + 5 + 5 * k, 2, 2, accent)
        box(27, y - 1, 12, 5, "#7d2f2a", INK, 2)
    elif name == "dot":
        # Diner stripes under a bib apron.
        for k in range(4):
            box(23, y + 2 + 4 * k, 19, 2, accent)
        box(26, y + 4, 14, 18, light, INK, 2)
        box(29, y + 13, 8, 4, coat, "#a79f8d")
    elif name == "bram":
        box(24, y + 3, 17, 20, "#3d2a22", INK, 2)
        box(26, y + 5, 3, 14, light)
        box(22, y + 13, 22, 3, "#231a1a")
        box(31, y + 13, 4, 3, accent)
    elif name == "ilse":
        d.polygon([(23, y + 2), (42, y + 2), (33, y + 11)], light, INK)
        box(27, y + 13, 5, 4, coat, INK)
        box(35, y + 13, 5, 4, coat, INK)
        box(36, y + 11, 1, 3, accent)
        box(38, y + 10, 1, 4, accent)
    else:
        box(26, y + 3, 14, 8, "#5d6a7e", INK, 2)
        box(28, y + 5, 3, 3, accent)
        box(33, y + 5, 5, 1, WHITE)
        box(22, y + 13, 21, 2, STEEL)
    # Arms.
    box(18 - wide, y + 2, 7, 14, coat, INK, 3)
    box(19 - wide, y + 14, 5, 5, skin if name != "bram" else "#c9a063", INK, 2)
    box(40 + wide, y + 2, 7, 12, coat, INK, 3)
    box(41 + wide, y + 12, 6, 5, skin if name != "bram" else "#c9a063", INK, 2)
    if name == "dot":
        box(19, y + 3, 5, 2, accent)
        box(41, y + 3, 5, 2, accent)
        # Coffee, always.
        box(45, y + 7, 9, 10, "#7fb7c9", INK, 2)
        box(46, y + 11, 7, 5, "#43201a")
        box(46, y + 5, 7, 3, STEEL, INK)
        d.arc((51, y + 8, 58, y + 15), 270, 90, INK, 2)
        for k in range(2):
            d.point((48 + 3 * k + (i + k) % 2, y + 1 - (i + 3 * k) % 4), "#dfe7ee")
    if name == "odell":
        d.line((45, y + 14, 48, y + 18), SILVER)
        box(44, y + 18, 9, 11, "#3a2c20", INK, 2)
        box(46, y + 20, 5, 7, "#ffdf8a" if i % 3 else "#ffc65a")
    if name == "bram":
        d.line((49, y + 14, 49, 53), INK, 4)
        d.line((49, y + 14, 49, 52), "#8f6238", 2)
        box(43, y + 9, 13, 7, SILVER, INK, 1)
        box(44, y + 10, 11, 2, WHITE)
    if name == "ilse":
        box(42, y + 13, 13, 6, "#7b4a31", INK, 1)
        for k, h in enumerate((5, 8, 6)):
            d.line((44 + 4 * k, y + 12, 44 + 4 * k, y + 13 - h), "#6fce62", 2)
            d.point((44 + 4 * k, y + 12 - h), "#ff6a4a")
    # Heads. A three-quarter view to the right, as the miner faces.
    hy = 9 + top - lift
    if name == "ilse":
        box(20, hy - 2, 25, 22, coat, INK, 9)
        box(22, hy, 6, 16, light, None, 4)
    if name == "dot":
        box(19, hy - 8, 17, 15, hair, INK, 7)
        box(22, hy - 6, 7, 4, shine, None, 2)
    box(23, hy, 20, 18, skin, INK, 7)
    box(24, hy + 9, 5, 7, shade, None, 2)
    for x in (33, 39):
        box(x, hy + 8, 2, 3 if i != 4 else 1, INK)
    d.line((36, hy + 12, 38, hy + 12), shade)
    if name == "odell":
        box(27, hy + 11, 17, 9, hair, INK, 4)
        box(29, hy + 12, 11, 4, shine, None, 2)
        box(34, hy + 13, 6, 1, INK)
        for x in (31, 37):
            box(x, hy + 7, 6, 5, None, SILVER, 1)
        box(21, hy - 3, 22, 8, coat, INK, 3)
        box(23, hy - 2, 12, 2, light)
        box(34, hy + 3, 14, 3, "#141c30", INK, 1)
        box(37, hy - 1, 4, 3, accent)
    elif name == "dot":
        box(22, hy - 2, 21, 7, accent, INK, 3)
        box(24, hy - 1, 13, 2, "#ff7a6b")
        for k in range(3):
            box(26 + 5 * k, hy + 2, 2, 1, WHITE)
        box(18, hy + 2, 6, 5, accent, INK, 2)
        box(35, hy + 14, 5, 1, WHITE)
    elif name == "bram":
        box(23, hy + 8, 21, 13, hair, INK, 5)
        box(26, hy + 11, 12, 7, shine, None, 3)
        box(33, hy + 13, 7, 1, INK)
        box(28, hy + 7, 13, 2, skin)
        for x in (33, 39):
            box(x, hy + 6, 2, 3 if i != 4 else 1, INK)
        box(20, hy - 7, 24, 11, STEEL, INK, 4)
        box(28, hy - 5, 13, 5, "#0d1a2a", INK, 1)
        box(30, hy - 4, 5, 1, accent)
    elif name == "ilse":
        d.arc((21, hy - 2, 44, hy + 20), 180, 350, INK, 2)
        box(25, hy, 16, 4, hair, None, 2)
        box(27, hy, 8, 2, shine)
        for x in (28, 36):
            box(x, hy - 3, 8, 7, STEEL, INK, 3)
            box(x + 2, hy - 1, 4, 3, accent)
    else:
        if name == "juno":
            box(17, hy + 1, 8, 17, hair, INK, 4)
        if name == "edda":
            box(17, hy - 7, 13, 11, hair, INK, 5)
        box(22, hy - 3, 21, 8, hair, INK, 4)
        box(22, hy + 2, 6, 9, hair, None, 2)
        box(26, hy - 2, 10, 2, shine)
        if name == "tomas":
            d.arc((20, hy - 6, 44, hy + 16), 180, 330, STEEL, 2)
            box(21, hy + 5, 6, 8, "#1b2133", INK, 2)
            box(23, hy + 7, 2, 3, accent)
            box(35, hy + 11, 8, 2, hair)
        if name in ("juno", "edda"):
            for x in (31, 37):
                box(x, hy + 7, 6, 5, None, accent, 1)
        box(20, hy + 15, 25, 5, SILVER, INK, 2)
        box(22, hy + 16, 14, 1, WHITE)
    return im


def portrait(name, talking):
    im = Image.new("RGBA", (64, 64), "#0b1526")
    d, box = pen(im)
    who = "sabine" if name == "tape" else name
    skin, shade, hair, shine, coat, light, accent = CAST[who]
    # Each speaker has a room of their own behind them.
    if name == "odell":
        for k in range(4):
            box(3 + 16 * k, 6, 11, 14, "#13233c")
            box(5 + 16 * k, 9 + k % 2 * 3, 3, 2, "#ff9f3f" if k % 2 else "#59e0d0")
    elif name == "dot":
        for k in range(8):
            box(8 * k, 0, 4, 10, "#7a2426")
            box(8 * k + 4, 0, 4, 10, "#a79b86")
        box(0, 10, 64, 2, "#4a1a20")
    elif name == "bram":
        for r, c in ((30, "#2a1420"), (22, "#4d1d1c"), (13, "#8a3518"), (6, "#e0752a")):
            d.ellipse((52 - r, 12 - r, 52 + r, 12 + r), c)
    elif name == "ilse":
        for k in range(7):
            x = 4 + 9 * k
            d.line((x, 0, x + (k % 3 - 1) * 3, 24), "#1f5a43", 2)
            for y in range(4, 24, 6):
                d.ellipse((x - 3, y - 2, x + 3, y + 2), "#2c7a55" if (k + y) % 2 else "#235f48")
    else:
        for y in range(0, 64, 4):
            d.line((0, y, 63, y), "#1b1440")
        for k in range(5):
            x = 5 + 13 * k
            d.polygon([(x - 5, 22), (x, 3 + 5 * (k % 2)), (x + 5, 22)], "#33206e")

    # Shoulders.
    box(6, 49, 52, 20, coat, INK, 9)
    box(9, 51, 14, 12, light, None, 6)
    if name == "odell":
        d.polygon([(20, 50), (32, 62), (44, 50)], "#7d2f2a", INK)
        for x in (15, 48):
            box(x, 57, 3, 3, accent)
    elif name == "dot":
        for k in range(3):
            box(8, 53 + 5 * k, 48, 2, accent)
        box(20, 52, 24, 14, light, INK, 2)
    elif name == "bram":
        box(17, 50, 6, 14, "#2c1d19", INK)
        box(41, 50, 6, 14, "#2c1d19", INK)
    elif name == "ilse":
        d.polygon([(16, 49), (48, 49), (32, 63)], light, INK)
    else:
        box(16, 47, 32, 7, SILVER, INK, 3)
        box(19, 48, 20, 2, WHITE)
        box(12, 57, 5, 4, accent)

    if name == "tape":
        # Only the suit is on the recording. The visor keeps the violet.
        box(13, 9, 40, 40, STEEL, INK, 14)
        box(15, 11, 34, 28, light, None, 11)
        box(18, 13, 20, 4, WHITE, None, 2)
        box(12, 27, 7, 12, "#6b788c", INK, 3)
        box(20, 20, 32, 24, "#fff3cf", INK, 9)
        box(22, 22, 29, 20, "#1a0f3d", INK, 7)
        box(30, 24, 19, 15, "#4a26a0", None, 5)
        box(37, 26, 10, 9, "#8e59ea", None, 3)
        box(24, 25, 9, 2, "#c99bff")
        for k in range(7):
            h = (2 + (k * 5) % 7) if talking else 1
            d.line((28 + 3 * k, 33 - h, 28 + 3 * k, 33 + h), "#f0dcff")
        for y in (17, 30, 46):
            d.line((0, y, 63, y), "#e9d4ff50")
        return im

    if name == "dot":
        box(13, 0, 28, 22, hair, INK, 10)
        box(18, 2, 12, 5, shine, None, 3)
    if name == "juno":
        box(6, 14, 20, 34, hair, INK, 8)
        box(8, 18, 5, 22, shine, None, 2)
    if name == "edda":
        box(5, 1, 25, 22, hair, INK, 10)
        box(9, 4, 13, 5, shine, None, 2)
        d.arc((8, 5, 26, 20), 20, 170, "#b9b6ae", 2)
    if name == "ilse":
        box(11, 7, 42, 44, coat, INK, 16)
        box(14, 10, 9, 32, light, None, 6)
    box(26, 40, 13, 12, shade, INK, 3)
    box(16, 12, 33, 35, skin, INK, 11)
    box(18, 28, 8, 15, shade, None, 5)
    warm = {"dot": "#b06a48", "sabine": "#a96647", "juno": "#d99a72", "tomas": "#f0a58c"}
    box(33, 30, 14, 5, warm.get(who, "#e2a987"), None, 2)
    # Eyes, brow, nose, mouth.
    for x in (29, 40):
        box(x, 25, 6, 5, WHITE, INK)
        box(x + 3, 26, 2, 3, "#23364e")
    brow = {"odell": shine, "bram": hair}.get(who, hair)
    tilt = {"odell": 1, "dot": -1}.get(who, 0)
    d.line((28, 23 + tilt, 34, 22), brow, 2)
    d.line((40, 22, 46, 23 + tilt), brow, 2)
    d.line((38, 29, 40, 34), shade, 2)
    mouth = (32, 38, 11, 5) if talking else (33, 39, 9, 2)

    def lips(c="#5a2226"):
        box(*mouth, c, INK if talking else None, 2 if talking else 0)
        if talking:
            box(mouth[0] + 2, mouth[1] + 1, 6, 1, WHITE)

    if who == "odell":
        d.polygon(
            [(18, 34), (30, 35), (38, 33), (48, 35), (47, 47), (39, 54), (28, 54), (19, 46)],
            hair,
            INK,
        )
        for k in range(5):
            d.line((23 + 5 * k, 42 + k % 2 * 3, 24 + 5 * k, 49), shine, 2)
        box(29, 34, 17, 4, shine, None, 2)
        lips()
        for x in (27, 38):
            d.ellipse((x, 22, x + 10, 32), None, GOLD)
        d.line((37, 26, 38, 26), GOLD)
        box(12, 5, 40, 13, coat, INK, 6)
        box(15, 7, 22, 4, light, None, 2)
        box(14, 15, 42, 5, "#141c30", INK, 2)
        box(32, 6, 9, 7, accent, INK, 2)
        box(35, 8, 3, 3, WHITE)
    elif who == "dot":
        box(13, 9, 39, 12, accent, INK, 5)
        box(17, 11, 22, 3, "#ff7a6b", None, 1)
        for k in range(5):
            box(17 + 7 * k, 16, 3, 2, WHITE)
        box(6, 14, 11, 8, accent, INK, 3)
        lips()
        for x in (30, 45):
            d.point((x, 34), "#6b3826")
        d.ellipse((15, 33, 18, 37), GOLD)
    elif who == "bram":
        d.polygon(
            [(16, 30), (24, 34), (47, 33), (50, 30), (49, 49), (40, 58), (25, 58), (15, 47)],
            hair,
            INK,
        )
        for k in range(6):
            d.line((20 + 5 * k, 42 + k % 2 * 3, 22 + 5 * k, 53), shine, 2)
        box(28, 34, 19, 4, shine, None, 2)
        lips()
        box(11, 0, 43, 20, STEEL, INK, 7)
        box(14, 2, 20, 3, SILVER, None, 1)
        box(22, 6, 27, 9, "#0d1a2a", INK, 2)
        box(25, 8, 10, 2, accent)
        box(9, 14, 8, 10, "#2c1d19", INK, 3)
    elif who == "ilse":
        d.arc((13, 9, 51, 49), 170, 350, INK, 2)
        box(18, 11, 29, 9, hair, None, 5)
        box(22, 12, 14, 3, shine, None, 1)
        lips("#7c3a34")
        d.line((29, 32, 33, 32), shade)
        for x in (20, 35):
            box(x, 6, 14, 12, STEEL, INK, 5)
            box(x + 3, 8, 8, 7, accent, None, 3)
            box(x + 4, 9, 3, 2, WHITE)
    else:
        box(14, 6, 37, 14, hair, INK, 7)
        box(14, 14, 9, 18, hair, INK, 4)
        box(16, 15, 5, 14, hair)
        box(20, 8, 20, 3, shine, None, 1)
        d.line((42, 12, 46, 18), shine, 2)
        lips()
        if who == "tomas":
            d.arc((11, 3, 54, 44), 180, 345, STEEL, 3)
            box(10, 23, 11, 15, "#1b2133", INK, 4)
            box(13, 27, 5, 7, accent, None, 2)
            # A moustache that has had six years to itself.
            box(29, 34, 18, 4, hair, INK, 1)
            box(31, 35, 9, 1, shine)
        if who in ("juno", "edda"):
            for x in (27, 38):
                d.rounded_rectangle((x, 22, x + 10, 32), 2, None, accent)
            d.line((37, 26, 38, 26), accent)
        # Years of one crease, and the visor's violet still on the cheek.
        d.line((30, 32, 34, 32), shade)
        d.line((42, 32, 46, 32), shade)
        d.line((48, 24, 48, 38), "#c99bff")
        d.line((49, 27, 49, 35), "#e6ccff")
    return im


def bake():
    """Returns the idle clips by name, and the portrait animation component."""

    def sheet(path, columns, rows, cells):
        image = Image.new("RGBA", (columns * 64, rows * 64))
        for n, (_, picture) in enumerate(cells):
            image.paste(picture, (n % columns * 64, n // columns * 64))
        image.save(f"art/{path}.png")
        Path(f"art/{path}.sheet").write_text(
            json.dumps(
                dict(
                    format_version=1,
                    anchor="center",
                    grid=dict(columns=columns, rows=rows, names=[k for k, _ in cells]),
                )
            )
        )

    sheet(
        "cast",
        FRAMES,
        len(CAST),
        [(f"{who}-{i}", figure(who, i)) for who in CAST for i in range(FRAMES)],
    )
    sheet(
        "faces",
        2,
        len(FACES),
        [(f"{who}-{s}", portrait(who, s)) for who in FACES for s in (0, 1)],
    )
    # Each post can wear anyone, since later claims change who stands where.
    figures = {
        who: dict(
            frames=[f"{who}-{i}" for i in range(FRAMES)],
            seconds_per_frame=round(0.2 + 0.02 * (n % 5), 2),
            looping=True,
        )
        for n, who in enumerate(CAST)
    }
    clips = {}
    for who in FACES:
        clips[who] = dict(frames=[f"{who}-0"], seconds_per_frame=1, looping=True)
        clips[who + "-talk"] = dict(
            frames=[f"{who}-1", f"{who}-0", f"{who}-1", f"{who}-1", f"{who}-0"],
            seconds_per_frame=0.09,
            looping=True,
        )
    return figures, dict(playing="odell", speed=1, clips=clips)
