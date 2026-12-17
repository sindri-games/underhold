"""Bevelled steel bezels and segmented instrument strips."""

from PIL import Image, ImageDraw


def bake():
    for label, color, n in [("air", "#66f7ed", 12), ("cargo", "#ffb550", 6)]:
        bezel = Image.new("RGBA", (216, 80))
        d = ImageDraw.Draw(bezel)
        d.polygon(
            [
                (0, 8),
                (8, 0),
                (199, 0),
                (215, 16),
                (215, 73),
                (209, 79),
                (6, 79),
                (0, 73),
            ],
            "#192031",
            "#57657b",
        )
        d.polygon(
            [(5, 10), (10, 5), (196, 5), (210, 19), (210, 73), (5, 73)],
            "#080f1e",
            "#354354",
        )
        d.line((15, 2, 74, 2), color)
        for x in range(170, 194, 5):
            d.line((x, 2, x + 2, 4), "#e48d41", 2)
        for x in [3, 211]:
            d.point((x, 67), "#b1afb0")
        d.rectangle((15, 12, 200, 21), "#293248")
        bezel.save("art/" + label + "-panel.png")
        bar = Image.new("RGBA", (180, 6))
        d = ImageDraw.Draw(bar)
        for i in range(n):
            x = i * 180 // n
            end = x + 180 // n - 3
            d.rectangle((x, 0, end, 5), color)
            d.line((x, 0, end, 0), "#fff8df")
        bar.save("art/" + label + "-meter.png")
    panel = Image.new("RGBA", (600, 410))
    d = ImageDraw.Draw(panel)
    d.polygon(
        [
            (0, 14),
            (14, 0),
            (562, 0),
            (599, 37),
            (599, 397),
            (586, 409),
            (13, 409),
            (0, 396),
        ],
        "#1d2a40",
        "#526275",
    )
    d.polygon(
        [
            (6, 16),
            (16, 6),
            (558, 6),
            (593, 41),
            (593, 394),
            (584, 403),
            (14, 403),
            (6, 394),
        ],
        "#0a1324",
        "#34455b",
    )
    for x in range(38, 90, 8):
        d.line((x, 43, x + 6, 36), "#ffa846", 4)
    for y in (111, 352):
        d.line((30, y, 570, y), "#405470")
    for i in range(5):
        y = 143 + i * 40.5
        d.rectangle((27, y - 17, 573, y + 17), "#17273d" if i % 2 == 0 else "#0e1c30")
        d.line((27, y - 16, 27, y + 16), "#f6a750", 2)
    panel.save("art/workbench.png")
