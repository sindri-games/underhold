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
