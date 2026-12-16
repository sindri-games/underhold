"""Pixel-art animation source. Coordinates are pixels, Y down, planted sole at 55."""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

# frame count, frames per second, loop
CLIPS = {
    "idle": (6, 5, True),
    "walk": (8, 12, True),
    "run": (10, 18, True),
    "jump": (5, 16, False),
    "fall": (4, 9, True),
    "land": (4, 16, False),
    "drill": (8, 32, True),
    "drill_up": (8, 32, True),
    "drill_down": (8, 32, True),
    "wall_slide": (4, 10, True),
    "wall_jump": (6, 18, False),
    "climb": (8, 12, True),
    "hover": (8, 10, True),
    "jetpack": (6, 16, True),
    "build": (8, 14, False),
    "scan": (8, 10, False),
    "hurt": (4, 12, False),
    "down": (8, 13, False),
    "recover": (8, 13, False),
}
INK = "#0a0e1b"
BLACK = "#141b2b"
STEEL = "#424e65"
SILVER = "#a7b4c2"
RUST = "#8d351d"
ORANGE = "#e5651e"
GOLD = "#ffa338"
WHITE = "#fff3cf"
BLUE = "#138da8"
ICE = "#78fcff"


def frame(name, i):
    count = CLIPS[name][0]
    phase = math.tau * i / count
    swing = math.sin(phase)
    bob = round(swing)
    if name == "recover":
        name = "down"
        i = 7 - i
    im = Image.new("RGBA", (64, 64))
    d = ImageDraw.Draw(im)

    def box(x, y, w, h, c, edge=None, r=0):
        d.rounded_rectangle(
            (x, y, x + w - 1, y + h - 1), radius=r, fill=c, outline=edge
        )

    def joint(x, y, r, c):
        d.ellipse((x - r, y - r, x + r, y + r), c, INK)

    def link(a, b, c, light, size=7):
        d.line([a, b], INK, size + 2)
        d.line([a, b], c, size)
        d.line([(x - 1, y - 1) for x, y in (a, b)], light, max(1, size - 3))

    # Hips and shoulders move independently. Feet follow a stance and swing arc.
    x, y = 28, 39
    lean, aim = 0, 6
    feet = [(35, 55), (22, 55)]
    drilling = name.startswith("drill")
    flame = name in ("hover", "jetpack")
    if name in ("walk", "run"):
        run = name == "run"
        lean = 4 if run else 1
        y -= round((4 if run else 2) * swing**2)
        feet = []
        for step in (phase, phase + math.pi):
            reach = round((13 if run else 9) * math.cos(step))
            lift = round(max(0, -math.sin(step)) * (10 if run else 6))
            feet.append((x + reach, 55 - lift - (2 if run and abs(swing) < 0.4 else 0)))
        aim = -8 + 5 * bob
    elif name == "jump":
        y += [3, 6, 0, -4, -2][i]
        lean = [1, 3, 3, 1, 0][i]
        aim = [15, 22, -5, -25, -32][i]
        if i >= 2:
            feet = [(38, 51 - i), (21, 55 - 2 * i)]
    elif name == "fall":
        y += bob
        feet = [(37, 51 + bob), (23, 55)]
        aim = -32 + i * 4
    elif name == "land":
        y += [2, 7, 4, 1][i]
        lean = [1, 4, 3, 1][i]
        feet = [(38, 55), (19, 55)]
        aim = [10, 25, 17, 10][i]
    elif drilling:
        lean = [1, 3, 2, 1, 3, 2, 1, 2][i]
        aim = {"drill": 0, "drill_up": -77, "drill_down": 75}[name]
        y += i % 2
        feet = [(35, 55), (18, 55)]
        if name == "drill_down":
            y -= 3
            feet = [(31, 52), (18, 52)]
    elif name in ("wall_slide", "wall_jump", "climb"):
        x = 34
        lean = -3
        aim = 56
        feet = [(47, 46 + 3 * bob), (45, 52 - 3 * bob)]
        if name == "wall_jump":
            x -= [0, 1, 4, 9, 13, 16][i]
            lean = [0, 2, -2, -5, -5, -3][i]
            feet = [(min(48, x + 11), 47), (min(48, x + 17), 52 - i)]
            aim = 40 - 10 * i
        if name == "climb":
            y += round(math.cos(phase * 2) * 2)
            feet = [(46, 47 + round(6 * swing)), (46, 47 - round(6 * swing))]
    elif flame:
        lean = 3 if name == "jetpack" else 0
        y -= 3 + bob
        feet = [(36, 49 - bob), (21, 51 + bob)]
        aim = -14 if name == "jetpack" else 12
    elif name == "build":
        y += [1, 4, 7, 7, 6, 7, 4, 1][i]
        lean = 2
        aim = [12, 23, 33, 25, 36, 29, 19, 10][i]
        feet = [(36, 55), (19, 55)]
    elif name == "scan":
        aim = [6, -11, -18, -12, -4, 3, 10, 6][i]
        lean = bob
    elif name == "hurt":
        lean = [-4, -6, -3, -1][i]
        y += [-2, 0, 3, 1][i]
        aim = [-30, -40, -16, 0][i]
    elif name == "down":
        y += [0, 2, 5, 8, 9, 10, 10, 10][i]
        lean = [-3, -2, 2, 4, 7, 9, 10, 10][i]
        aim = [-9, 10, 20, 16, 12, 8, 6, 5][i]
        feet = [(35, 55), (18, 55)]
    else:
        y += bob
        aim += round(3 * swing)

    sx = x + lean
    sy = y - 10
    if name == "down":
        sy += max(0, i - 3) * 2
    # Knee is on the forward side of the hip-to-ankle line.
    for side, (fx, fy) in enumerate(feet):
        hip = (x + 3 - side * 6, y)
        ankle = (fx, fy - 4)
        knee = (
            round((hip[0] + fx) / 2) + max(1, round((16 - (fy - y)) * 0.55)),
            (y + fy - 4) // 2,
        )
        link(hip, knee, RUST, ORANGE if side else RUST)
        link(knee, ankle, BLACK, STEEL)
        joint(*knee, 4, STEEL if not side else GOLD)
        box(knee[0] - 2, knee[1] - 2, 5, 2, WHITE if side else SILVER)
        box(fx - 5, fy - 6, 13, 7, BLACK, INK, 2)
        box(fx - 3, fy - 5, 8, 3, STEEL)
        box(fx + 2, fy - 4, 4, 2, SILVER)
        box(fx - 4, fy - 1, 11, 1, "#647083")

    # Tank, twin exhausts, harness and belt.
    pack = sx - 14
    box(pack, sy - 6, 11, 20, STEEL, INK, 3)
    box(pack + 1, sy - 4, 6, 15, RUST, INK, 1)
    box(pack + 2, sy - 3, 4, 9, ORANGE)
    box(pack + 2, sy - 2, 3, 6, BLACK)
    box(pack + 3, sy - 1, 1, 4, ICE)
    for nozzle in (pack + 2, pack + 7):
        box(nozzle - 1, sy + 11, 5, 4, BLACK, INK)
        box(nozzle, sy + 13, 3, 1, ICE)
        if flame:
            extent = (12 if name == "jetpack" else 6) + (i * 3 + nozzle) % 5
            d.polygon(
                [
                    (nozzle - 1, sy + 14),
                    (nozzle + 3, sy + 14),
                    (nozzle + 1, sy + 14 + extent),
                ],
                BLUE,
            )
            box(nozzle, sy + 14, 3, extent // 2, ICE)
            box(nozzle + 1, sy + 14, 1, extent // 3, WHITE)
    link((x, y), (sx, sy), RUST, ORANGE, 14)
    box(x - 7, y - 3, 16, 5, STEEL, INK, 1)
    box(x + 2, y - 2, 5, 3, SILVER, INK)
    box(sx - 6, sy, 15, 4, WHITE, INK, 1)

    # Helmet shell and recessed wraparound glass.
    hx = sx + 1
    hy = sy - 10
    if name == "down":
        hy += max(0, i - 4)
    box(hx - 12, hy - 10, 24, 21, RUST, INK, 9)
    box(hx - 11, hy - 9, 21, 16, ORANGE, None, 7)
    box(hx - 8, hy - 8, 16, 6, GOLD, None, 3)
    box(hx - 5, hy - 8, 8, 1, WHITE)
    box(hx - 11, hy - 2, 6, 8, STEEL, INK, 2)
    box(hx - 10, hy, 3, 3, GOLD)
    box(hx - 5, hy - 6, 18, 15, WHITE, INK, 6)
    box(hx - 4, hy - 4, 17, 13, "#07344c", INK, 5)
    box(hx, hy - 3, 12, 10, BLUE, None, 4)
    box(hx + 6, hy - 2, 5, 8, ICE, None, 2)
    box(hx + 1, hy - 2, 6, 2, "#c2fbff")
    box(hx + 8, hy, 2, 4, WHITE)
    box(hx - 2, hy + 5, 7, 2, "#075973")
    box(hx - 5, hy + 8, 10, 2, STEEL)
    # Small specular glints track the visor, independent of chest motion.
    glint = round(3 * math.cos(phase)) if name == "idle" else 0
    d.line((hx + glint + 2, hy - 1, hx + glint, hy + 2), "#87edee")
    d.line((hx - 7, hy - 7, hx - 2, hy - 8), WHITE)
    d.line((hx - 10, hy - 4, hx - 9, hy - 6), "#ffbf64")
    box(hx - 9, hy + 1, 2, 1, ICE)
    box(hx - 7, hy + 5, 2, 2, RUST)
    box(hx + 2, hy + 7, 6, 1, BLACK)
    if name == "down" and i > 3:
        box(hx - 3, hy - 3, 15, 11, "#133344", INK, 4)
        box(hx + 4, hy, 6, 1, BLUE)

    # Rotate the tool's local coordinate system about the two-handed grip.
    gx, gy = sx + 9, sy + 6
    if name == "drill_up":
        gx, gy = sx + 15, sy - 1
    if name == "drill_down":
        gx, gy = sx + 10, sy + 5
    if name == "down":
        gx, gy = x + 8, min(51, gy)
    if name == "build":
        gy -= 3
    climbing = name in ("wall_slide", "climb") or (name == "wall_jump" and i < 3)
    if climbing:
        reach = round(3 * math.cos(phase)) if name == "climb" else 0
        gx, gy = 48 + reach, sy - 8 + round(swing * 6)
        if name == "wall_slide":
            for j in range(3):
                yy = 37 + (j * 9 + i * 4) % 19
                d.line((53, yy, 51 - j, yy - 3), GOLD if j else WHITE)
        link((sx + 3, sy), (49, sy + 4 - round(swing * 6)), RUST, GOLD)
    else:
        angle = math.radians(aim)

        def local(a, b):
            return (
                round(gx + a * math.cos(angle) - b * math.sin(angle)),
                round(gy + a * math.sin(angle) + b * math.cos(angle)),
            )

        length = 18 if name not in ("down", "build") else 14
        link(local(-3, 0), local(7, 0), STEEL, ORANGE, 8)
        d.polygon([local(6, -5), local(length, 0), local(6, 5)], SILVER, INK)
        for k in range(6 + i % 3 if drilling else 6, length, 3):
            w = round((length - k) * 0.32)
            d.line([local(k + 1, -w), local(k - 1, w)], BLACK, 2)
            d.point(local(k, -w), WHITE)
        if drilling or name == "build":
            for j in range(3):
                a = length + 1 + (i + j) % 3
                b = ((i * 3 + j * 4) % 11) - 5
                d.line([local(a, b), local(a + 1, b + 1)], GOLD if j else WHITE)
        if name == "scan" and 1 <= i <= 6:
            d.line([local(9, -3), local(19, -6)], ICE)
            d.line([local(19, -8), local(19, -3)], BLUE)

    elbow = (sx - 2, sy + 8)
    if climbing:
        elbow = (sx + 6, sy + 2)
    if name == "down":
        elbow = (x, sy + 4)
    link((sx - 5, sy), elbow, RUST, ORANGE)
    link(elbow, (gx, gy), STEEL, GOLD)
    joint(sx - 5, sy, 5, RUST)
    box(sx - 9, sy - 4, 9, 6, ORANGE, INK, 2)
    box(sx - 7, sy - 3, 5, 2, WHITE)
    box(sx - 8, sy - 2, 2, 2, WHITE)
    box(sx - 3, sy - 2, 2, 1, RUST)
    joint(gx, gy, 4, BLACK)
    box(gx - 2, gy - 2, 5, 3, STEEL, None, 1)
    box(gx - 2, gy - 2, 4, 1, SILVER)
    if name == "hurt":
        for k in range(4):
            xx = hx - 15 + k * 10
            yy = hy - 11 - (i + k) % 4
            d.line((xx, yy, xx + 2, yy + 2), "#ff6045", 2)
    return im


def bake():
    sheet = Image.new("RGBA", (640, 64 * len(CLIPS)))
    names = []
    clips = {}
    for row, (name, (count, fps, loop)) in enumerate(CLIPS.items()):
        frames = []
        for i in range(10):
            key = f"{name}-{i}"
            names.append(key)
            if i < count:
                frames.append(key)
                sheet.paste(frame(name, i), (64 * i, 64 * row))
        clips[name] = dict(frames=frames, seconds_per_frame=1 / fps, looping=loop)
    sheet.save("art/miner.png")
    Path("art/miner.sheet").write_text(
        json.dumps(
            dict(
                format_version=1,
                anchor="center",
                grid=dict(columns=10, rows=len(CLIPS), names=names),
            ),
            indent=2,
        )
        + "\n"
    )
    return dict(playing="idle", speed=1, clips=clips)
