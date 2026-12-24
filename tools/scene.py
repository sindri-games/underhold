"""Bake the finite survey, art and sound. Changes to geology require a save migration."""

import json
import math
import random
import struct
import wave
from pathlib import Path

if __package__:
    from . import shadows, instruments, miner, conduit, geology, recorders, cast, claims
else:
    import shadows, instruments, miner, conduit, geology, recorders, cast, claims
from PIL import Image

SEED = 731
LOTS = {"foundry": 5, "diner": 24, "oxygen": 35}
# Where everyone stands, clear of the columns that offer a restoration.
POSTS = {"odell": 17.6, "dot": 27.5, "bram": 8.4, "ilse": 32.5, "sabine": 19}
WIDTH, DEPTH = 41, 48
NAMES = "shale fault basalt seam copper quartz bloom gas".split()


def survey(seed):
    rng = random.Random(seed)
    cells = []
    for y in range(DEPTH):
        for x in range(WIDTH):
            rock = rng.randrange(2) + 2 * (y >= 18)
            roll = rng.random()
            if y > 4 and roll < 0.035:
                rock = 7
            elif roll < 0.16:
                rock = rng.randint(4, 5 + (y >= 18))
            cells.append(rock)
    for _ in range(32):
        x, y = rng.randrange(3, WIDTH - 3), rng.randrange(4, DEPTH - 2)
        for dx in range(-2, 3):
            for dy in range(-1, 2):
                if dx * dx + 3 * dy * dy <= 5:
                    cells[(y + dy) * WIDTH + x + dx] = None
    for y, tile in enumerate([0, 4, 0, 5, None, None, 4, 0, 0, 7]):
        cells[y * WIDTH + 20] = tile
    cells[39 * WIDTH + 20] = None
    return cells


def art():
    instruments.bake()
    for asset, columns, rows, names in [
        (
            "town",
            3,
            2,
            [f"{lot}-{state}" for state in ("open", "ruin") for lot in LOTS],
        ),
        ("equipment", 3, 1, ["pilot", "relay", "signal"]),
        (
            "lode",
            4,
            2,
            ["shale", "fault", "copper", "quartz", "basalt", "seam", "bloom", "gas"],
        ),
    ]:
        Path(f"art/{asset}.sheet").write_text(
            json.dumps(
                dict(
                    format_version=1,
                    anchor="center",
                    grid=dict(columns=columns, rows=rows, names=names),
                )
            )
        )
    Image.new("RGBA", (2, 2), "white").save("art/grit.png")
    Image.new("RGB", (2, 2), "#050812").save("art/bedrock.png")
    glow = Image.new("RGBA", (96, 96))
    for y in range(96):
        for x in range(96):
            glow.putpixel(
                (x, y),
                (
                    255,
                    182,
                    79,
                    int(90 * max(0, 1 - math.hypot(x - 48, y - 48) / 48) ** 2),
                ),
            )
    glow.save("art/glow.png")


def sounds():
    # Damped partials give the auger, scanner, dock and pressure warning
    # distinct attacks. Seed the grit as well as the survey.
    tones = {
        "cut": [(0, 94, 0.09), (0.025, 145, 0.08), (0.078, 61, 0.13)],
        "ore": [(0, 659, 0.13), (0.055, 988, 0.14), (0.11, 1318, 0.22)],
        "dock": [(0, 220, 0.32), (0.09, 330, 0.31), (0.18, 440, 0.48)],
        "alarm": [(0, 311, 0.18), (0.19, 233, 0.26)],
        "knocks": [
            (t + delay, hz, length)
            for t in (0, 0.29, 0.76)
            for delay, hz, length in [(0, 137, 0.17), (0, 453, 0.05), (0.05, 83, 0.32)]
        ],
    }
    # The same three strikes, but inside the helmet: close, pitched down, and
    # with the decay in front of the hit.
    tones["echo"] = [(0, 61, 0.5), (0.06, 92, 0.42), (0.31, 466, 0.09), (0.33, 49, 0.4)]
    for name, notes in tones.items():
        rng = random.Random(3)
        samples = bytearray()
        for n in range(int(22050 * max(t + d for t, _, d in notes))):
            v = 0
            for start, freq, duration in notes:
                t = n / 22050 - start
                if 0 <= t < duration:
                    phase = math.tau * t * freq
                    attack = min(1, t * 550)
                    tone = math.sin(phase) + 0.23 * math.sin(2.01 * phase)
                    if name == "cut":
                        tone += rng.uniform(-1, 1) * 0.88
                    v += tone * attack * (1 - t / duration) ** 2
            samples.extend(struct.pack("<h", int(8800 * v)))
        with wave.open(name + ".wav", "wb") as w:
            w.setparams((1, 2, 22050, 0, "NONE", ""))
            w.writeframes(samples)
    voices()
    loops()


def voices():
    """One syllable each. The register does the acting."""
    # Fundamental, second partial, breath. The tape is Sabine through a wire.
    people = {
        "odell": (118, 0.5, 0.05),
        "dot": (236, 0.35, 0.03),
        "bram": (92, 0.7, 0.1),
        "ilse": (292, 0.2, 0.06),
        "sabine": (205, 0.4, 0.03),
        "tape": (205, 1.3, 0.4),
        "tomas": (140, 0.45, 0.08),
        "juno": (262, 0.6, 0.02),
        "edda": (182, 0.8, 0.12),
    }
    for name, (hz, body, breath) in people.items():
        rng = random.Random(name)
        samples = bytearray()
        for n in range(1100):
            t = n / 22050
            # A slight fall makes it speech and not a key click.
            phase = math.tau * hz * t * (1 - 1.6 * t)
            v = math.sin(phase) + body * math.sin(2 * phase + 0.4)
            v += 0.3 * math.sin(3 * phase) + breath * rng.uniform(-1, 1)
            shape = math.sin(math.pi * n / 1100) ** 0.7
            samples.extend(struct.pack("<h", int(7000 * v * shape / (1.3 + body))))
        with wave.open(f"voice-{name}.wav", "wb") as w:
            w.setparams((1, 2, 22050, 0, "NONE", ""))
            w.writeframes(samples)


def loops():
    """Beds that repeat without a seam. Every partial completes whole cycles."""

    def write(name, rate, seconds, partials, gain):
        n = rate * seconds
        samples = [
            sum(a * math.sin(math.tau * k * i / n + p) for k, a, p in partials)
            for i in range(n)
        ]
        peak = max(map(abs, samples))
        with wave.open(name + ".wav", "wb") as w:
            w.setparams((1, 2, rate, 0, "NONE", ""))
            w.writeframes(
                b"".join(struct.pack("<h", int(gain * v / peak)) for v in samples)
            )

    rng = random.Random(731)
    # Band-limited hiss for the jets. Lower bands carry the most energy.
    hiss = [
        (k, (360 / (k + 360)) ** 0.8, rng.uniform(0, math.tau))
        for k in rng.sample(range(120, 5200), 420)
    ]
    write("jet", 11025, 2, hiss, 15000)
    # Slow beats between neighbouring partials keep the cave from droning.
    cave = [
        (round(hz * 6) + beat, a, rng.uniform(0, math.tau))
        for hz, a in [(41, 1), (55, 0.7), (82.5, 0.34), (110, 0.14), (164, 0.05)]
        for beat in (0, 1, 3)
    ]
    write("deep", 8000, 6, cave, 13000)


def ink(code):
    """Emitter colours are linear. Author them as the hex the art uses."""
    rgba = [int(code[i : i + 2], 16) / 255 for i in range(1, len(code), 2)]
    return [round(c**2.2, 4) for c in rgba[:3]] + [round((rgba + [1])[3], 3)]


def emitter(colors, **fields):
    return dict(
        dict(
            texture="art/grit.png",
            playing=False,
            rate=0,
            speed_spread=0.5,
            lifetime_spread=0.3,
            space="world",
            glow=True,
        ),
        colors=[ink(c) for c in colors],
        **fields,
    )


def scene():
    entities = []

    def add(name, x, y, w, h, components):
        entities.append(
            dict(
                id=name,
                name=name,
                transform_3d=dict(
                    position=[x, y, 10 if name == "camera" else 0],
                    rotation=[0, 0, 0, 1],
                    scale=[w, h, 1],
                ),
                components=components,
            )
        )

    add(
        "camera",
        20.5,
        0.5,
        1,
        1,
        {
            "sindri.script": dict(
                source="scripts/workshop.decay", script="Workshop", properties={}
            ),
            "sindri.camera": dict(
                projection="orthographic",
                vertical_size=12,
                near=0.1,
                far=100,
                fit="height",
            ),
        },
    )
    add(
        "rock",
        0,
        0,
        1,
        1,
        {
            "sindri.tilemap": dict(
                texture="art/lode.png",
                palette=NAMES,
                columns=WIDTH,
                rows=DEPTH,
                tiles=survey(SEED),
                layer=0,
            )
        },
    )
    entities[-1]["components"]["sindri.physics2d.tilemap_collider"] = {}

    def collider(w, h, offset=0):
        return {
            "sindri.physics2d.collider": dict(
                pieces=[
                    dict(
                        shape=dict(shape="box", half_extents=[w, h]),
                        offset=[0, offset],
                        friction=0,
                        rotation=0,
                        sensor=False,
                        layers=dict(memberships=1, filter=4294967295),
                        restitution=0,
                    )
                ]
            )
        }

    # The station apron catches a returning miner above an open shaft.
    deck = collider(WIDTH / 2, 0.05)
    deck["sindri.physics2d.one_way"] = dict(normal=[0, 1], angle=0.7853982)
    # A two-centimetre lip clears the character skin at exposed rock corners.
    add("apron", WIDTH / 2, -0.03, 1, 1, deck)
    add("bottom", WIDTH / 2, -DEPTH - 0.5, 1, 1, collider(WIDTH / 2, 0.5))
    for name, x in [("west", -0.5), ("east", WIDTH + 0.5)]:
        add(name, x, -20, 1, 1, collider(0.5, 32))
    geology.bake()
    add(
        "heat",
        0,
        0,
        3.56,
        2,
        {
            "sindri.ui.image": dict(
                texture="art/heat.png", anchor="center", layer=70, tint=[1, 1, 1, 0]
            )
        },
    )
    add(
        "strata",
        0,
        0,
        1,
        1,
        {
            "sindri.tilemap": dict(
                texture="art/strata.png",
                palette=geology.NAMES,
                columns=WIDTH,
                rows=DEPTH,
                tiles=geology.deposits(survey(SEED), WIDTH, SEED),
                layer=1,
            )
        },
    )
    recorders.bake()
    sites = [None] * (WIDTH * DEPTH)
    for i, (x, depth) in enumerate(recorders.SITES):
        sites[(depth - 1) * WIDTH + x] = i
    add(
        "recorders",
        0,
        0,
        1,
        1,
        {
            "sindri.tilemap": dict(
                texture="art/recorders.png",
                palette=recorders.NAMES,
                columns=WIDTH,
                rows=DEPTH,
                tiles=sites,
                layer=-1,
            ),
            "sindri.script": dict(
                source="scripts/archive.decay", script="Recorder", properties={}
            ),
        },
    )
    conduit.bake()
    add(
        "bus",
        0,
        0,
        1,
        1,
        {
            "sindri.tilemap": dict(
                texture="art/bus.png",
                palette=conduit.NAMES,
                columns=WIDTH,
                rows=DEPTH,
                tiles=[None] * (WIDTH * DEPTH),
                layer=-2,
            ),
            "sindri.script": dict(
                source="scripts/power.decay", script="Cable", properties={}
            ),
        },
    )
    equipment = [None] * (WIDTH * DEPTH)
    equipment[39 * WIDTH + 20] = 1
    add(
        "hardware",
        0,
        0,
        1,
        1,
        {
            "sindri.tilemap": dict(
                texture="art/equipment.png",
                palette=["relay", "signal"],
                columns=WIDTH,
                rows=DEPTH,
                tiles=equipment,
                layer=1,
            )
        },
    )
    conduit.lighting()
    add(
        "beacons",
        0,
        0,
        1,
        1,
        {
            "sindri.tilemap": dict(
                texture="art/beacons.png",
                palette=conduit.LIGHTS,
                columns=WIDTH,
                rows=DEPTH,
                tiles=[None] * (WIDTH * DEPTH),
                layer=2,
            )
        },
    )
    shadows.bake()
    add(
        "shade",
        0,
        0,
        1,
        1,
        {
            "sindri.tilemap": dict(
                texture="art/shade.png",
                palette=shadows.MASKS,
                columns=WIDTH,
                rows=DEPTH,
                tiles=[1] * WIDTH + [17] * WIDTH + [0] * (WIDTH * (DEPTH - 2)),
                layer=3,
            )
        },
    )
    # Keep the station at its authored scale. Extend the horizon beyond
    # both ends of the panorama using the unoccupied valley in its centre.
    centre = WIDTH / 2
    station_y, span, height = 2.56, 22.5, 8.05
    for side, direction in [("west", -1), ("east", 1)]:
        add(
            "horizon-" + side,
            centre + direction * span,
            station_y,
            span,
            height,
            {
                "sindri.sprite": dict(
                    texture="art/station.png",
                    layer=-7,
                    shader="art/horizon.wgsl",
                    shader_params=[direction, 0, 0, 0],
                )
            },
        )
    # Align the two rows by the bottom of their steel foundations. Both
    # versions occupy the same non-blocking lot behind the player.
    for lot, column in LOTS.items():
        size = 5.5
        for state, base in [("open", 469), ("ruin", 477)]:
            name = f"{lot}-{state}"
            sprite = dict(
                tint=[1, 1, 1, 1], texture="art/town.png#" + name, layer=-4
            )
            if state == "open":
                sprite.update(
                    shader="art/town.wgsl",
                    shader_params=[int(lot == "foundry"), int(lot == "diner"), 0, 0],
                )
            add(
                name,
                column + 0.5,
                (base / 512 - 0.5) * size,
                size,
                size,
                {"sindri.sprite": sprite},
            )
    for name, x, y, w, h, layer in [
        ("station", centre, station_y, span, height, -6),
        # The backdrop outsizes the view, so its parallax never shows an edge.
        ("rift", 20.5, -9.6, 36, 19.2, -5),
        ("bedrock", 20.5, -54, 80, 12, -1),
        ("glow", 20.5, 0.5, 5, 5, 4),
        ("rig", 20.5, 0.52, 1.333333, 1.333333, 5),
    ]:
        add(
            name,
            x,
            y,
            w,
            h,
            {
                "sindri.sprite": dict(
                    tint=[1, 1, 1, 1],
                    texture=(
                        "art/miner.png#idle-0"
                        if name == "rig"
                        else "art/" + name + ".png"
                    ),
                    layer=layer,
                )
            },
        )
    entities[-1]["components"]["sindri.animation.sprite"] = miner.bake()
    rig = entities[-1]
    rig["transform_3d"]["scale"] = [1, 1, 1]
    rig["components"]["sindri.sprite"]["size"] = [4 / 3, 4 / 3]
    rig["components"].update(collider(0.30, 0.44, -0.05))
    rig["components"]["sindri.physics2d.character"] = dict(
        skin=0.01,
        max_iterations=8,
        up=[0, 1],
        max_slope_angle=0.7853982,
        snap_distance=0.03,
        step_height=0,
        carry_platforms=False,
    )
    entities[-1]["components"]["sindri.script"] = dict(
        source="scripts/rig.decay", script="Rig", properties={}
    )
    entities[-1]["components"]["sindri.particles"] = dict(
        texture="art/grit.png",
        playing=False,
        rate=0,
        max=64,
        lifetime=0.34,
        speed=4,
        speed_spread=1,
        direction=90,
        spread=280,
        gravity=[0, -16],
        size=0.11,
        size_end=0.02,
        colors=[[1, 0.82, 0.37, 1], [0.87, 0.33, 0.12, 0]],
        space="world",
        layer=6,
    )

    # Exhaust and boot dust belong to the pilot and stay where they are thrown.
    rig["components"]["sindri.particles#jet"] = emitter(
        ["#eaffff", "#52e6ee", "#1c5f9800"],
        rate=70,
        max=48,
        lifetime=0.3,
        speed=5,
        direction=270,
        spread=26,
        offset=[0, -0.3],
        size=0.13,
        size_end=0.03,
        layer=4,
    )
    rig["components"]["sindri.particles#dust"] = emitter(
        ["#8d7f92b0", "#5b506400"],
        max=32,
        lifetime=0.42,
        speed=1.6,
        spread=150,
        offset=[0, -0.42],
        gravity=[0, -2],
        size=0.1,
        size_end=0.2,
        layer=4,
    )
    # One set of chips, moved to whichever cell has just been cut.
    chips = {
        "rock": ["#a58aa2", "#4d3c5500"],
        "copper": ["#ffd08a", "#ff8a35", "#8a3a1500"],
        "quartz": ["#ffffff", "#5be9ff", "#1a7fae00"],
        "bloom": ["#ffffff", "#c58bff", "#6a2bd000"],
        "gas": ["#fff0b0", "#ff5a2c", "#7a120800"],
    }
    add(
        "debris",
        20.5,
        0,
        1,
        1,
        {
            "sindri.particles#"
            + name: emitter(
                tones,
                max=48,
                lifetime=0.34 if name == "rock" else 0.55,
                speed=3.2 if name == "rock" else 4.4,
                spread=360,
                shape="box",
                shape_size=[0.7, 0.7],
                gravity=[0, -14 if name != "gas" else 3],
                size=0.11,
                size_end=0.03,
                layer=6,
            )
            for name, tones in chips.items()
        },
    )
    echo = {
        "sindri.sprite": dict(
            tint=[1, 1, 1, 0],
            texture="art/miner.png#idle-0",
            size=[4 / 3, 4 / 3],
            shader="art/echo.wgsl",
            layer=4,
        ),
        "sindri.animation.sprite": rig["components"]["sindri.animation.sprite"],
        "sindri.script": dict(source="scripts/echo.decay", script="Echo", properties={}),
        "sindri.particles": emitter(
            ["#c9a0ff", "#6b2fd8a0", "#1c084400"],
            rate=34,
            max=64,
            lifetime=0.8,
            speed=0.5,
            spread=360,
            shape="box",
            shape_size=[0.5, 0.8],
            size=0.16,
            size_end=0.02,
            layer=4,
        ),
    }
    add("echo", 20.5, -39.5, 1, 1, echo)
    add(
        "carried",
        20.5,
        -39.5,
        0.7,
        0.7,
        {
            "sindri.sprite": dict(
                tint=[1, 1, 1, 0], texture="art/equipment.png#signal", layer=6
            )
        },
    )
    add(
        "feedback",
        0,
        0,
        1,
        1,
        {
            "sindri.script": dict(
                source="scripts/feedback.decay", script="Feedback", properties={}
            )
        },
    )
    for i in range(4):
        add(
            f"floater-{i}",
            0,
            0,
            1,
            1,
            {
                "sindri.text": dict(
                    text="",
                    anchor="center",
                    font="fonts/ChakraPetch-Bold.ttf",
                    font_size=0.46,
                    line_height=0.5,
                    color=[1, 1, 1, 0],
                    layer=8,
                    outline=dict(width=0.045, color=[0.01, 0.02, 0.06, 0.9]),
                )
            },
        )
    add(
        "dread",
        0,
        0,
        3.56,
        2,
        {
            "sindri.ui.image": dict(
                texture="art/dread.png", anchor="center", layer=71, tint=[1, 1, 1, 0]
            )
        },
    )

    def words(name, anchor, x, y, layer, **fields):
        add(
            name,
            x,
            y,
            1,
            1,
            {
                "sindri.ui.text": dict(
                    dict(
                        text="",
                        anchor=anchor,
                        font="fonts/ChakraPetch-Bold.ttf",
                        font_size=0.05,
                        line_height=0.062,
                        layer=layer,
                    ),
                    **fields,
                ),
                "weave.style": dict(classes=[name]),
            },
        )

    figures, faces = cast.bake()
    for i, (who, x) in enumerate(POSTS.items()):
        add(
            f"cast-{i}",
            x,
            0.52,
            1,
            1,
            {
                "sindri.sprite": dict(
                    tint=[1, 1, 1, 1],
                    texture=f"art/cast.png#{who}-0",
                    size=[4 / 3, 4 / 3],
                    layer=3,
                ),
                "sindri.animation.sprite": dict(playing=who, speed=1, clips=figures),
            },
        )
        # Something they have not said yet.
        add(
            f"mark-{i}",
            x,
            1.62,
            1,
            1,
            {
                "sindri.text": dict(
                    text="",
                    anchor="center",
                    font="fonts/ChakraPetch-Bold.ttf",
                    font_size=0.6,
                    line_height=0.6,
                    color=[1, 0.42, 0.08, 1],
                    layer=8,
                    outline=dict(width=0.05, color=[0.01, 0.02, 0.06, 0.9]),
                )
            },
        )
    # Placed by the narrator. ui.weave sizes it for the radio and small screens.
    slab = dict(kind="rect", anchor="center", fill=[0.003, 0.006, 0.018, 0.95])
    button = {
        "sindri.ui.image": dict(
            texture="art/grit.png", tint=[1, 1, 1, 0], layer=99, anchor="center"
        ),
        "sindri.ui.button": dict(label=""),
    }
    # Text pivots on the element it belongs to, so the slab is the parent.
    add("talk", 0, -0.375, 2.1, 0.52, {"sindri.ui.shape": dict(slab, layer=93)})
    entities[-1]["components"]["weave.style"] = dict(classes=["talk"])
    first = len(entities)
    for name, x, y, w, h, components in [
        (
            "talk-face",
            -0.79,
            0,
            0.474,
            0.474,
            {
                "sindri.ui.image": dict(
                    texture="art/faces.png#odell-0", layer=94, anchor="center"
                ),
                "sindri.animation.sprite": faces,
            },
        ),
        ("talk-hit", 0, 0, 2.1, 0.52, button),
    ]:
        components["weave.style"] = dict(classes=[name])
        add(name, x, y, w, h, components)
    words("talk-name", "top_left", -0.51, 0.22, 95)
    words("talk-words", "top_left", -0.51, 0.13, 95, rich=True, wrap="word")
    words("talk-more", "bottom_right", 1.02, -0.235, 95)
    for entity in entities[first:]:
        entity["parent"] = "talk"
    offer = {k: dict(v) for k, v in button.items()}
    offer["sindri.ui.shape"] = dict(slab, layer=93)
    offer["weave.style"] = dict(classes=["talk-offer"])
    add("talk-offer", 0, -0.375, 0.5, 0.2, offer)
    words("talk-label", "center", 0, 0, 95)
    entities[-1]["components"]["sindri.ui.text"]["text"] = "Talk"
    entities[-1]["parent"] = "talk-offer"
    words(
        "goal",
        "center",
        0,
        0.935,
        93,
        outline=dict(width=0.008, color=[0.004, 0.006, 0.02, 0.9]),
    )
    add(
        "narrator",
        0,
        0,
        1,
        1,
        {
            "sindri.script": dict(
                source="scripts/story.decay", script="Narrator", properties={}
            )
        },
    )

    for side, sign, label in [("bottom_left", 1, "air"), ("bottom_right", -1, "cargo")]:
        for part, y, w, h, layer in [
            ("panel", 0.187, 0.8, 0.296, 90),
            ("meter", 0.271, 0.667, 0.022, 91),
        ]:
            name = label + "-" + part
            add(
                name,
                sign * 0.44,
                y,
                w,
                h,
                {
                    "sindri.ui.image": dict(
                        texture="art/" + name + ".png", layer=layer, anchor=side
                    )
                },
            )
    # Air below this mark will not last a straight climb home.
    add(
        "air-mark",
        0.44,
        0.271,
        0.012,
        0.05,
        {
            "sindri.ui.image": dict(
                texture="art/grit.png",
                tint=[1, 0.42, 0.08, 0],
                layer=92,
                anchor="bottom_left",
            )
        },
    )
    add(
        "readout",
        0,
        0.184,
        1.83,
        0.31,
        {
            "sindri.ui.shape": dict(
                kind="rect", anchor="bottom", layer=89, fill=[0.002, 0.004, 0.012, 0.92]
            )
        },
    )
    for name, anchor, x, y in [
        ("telemetry", "bottom_left", 0.11, 0.154),
        ("charge", "bottom_left", 0.11, 0.079),
        ("hold", "bottom_right", -0.11, 0.154),
        ("bank", "bottom_right", -0.11, 0.079),
        ("supply", "bottom", 0, 0.245),
        ("guide", "bottom", 0, 0.156),
        ("hint", "bottom", 0, 0.06),
    ]:
        add(
            name,
            x,
            y,
            1,
            1,
            {
                "sindri.ui.text": dict(
                    text="",
                    anchor=anchor,
                    font="fonts/ChakraPetch-Bold.ttf",
                    font_size=0.036,
                    line_height=0.045,
                    layer=100,
                    shadow=dict(offset=[0, -0.003], color=[0, 0, 0, 1], softness=0.002),
                ),
                "weave.style": dict(classes=[name]),
            },
        )
    add(
        "workshop",
        0,
        0.07,
        2.22,
        1.52,
        {
            "sindri.ui.image": dict(
                texture="art/workbench.png",
                layer=120,
                anchor="center",
            )
        },
    )
    for name, y, label, style in [
        ("heading", 0.58, "STATION 01     /     EQUIPMENT", "heading"),
        ("balance", 0.425, "", "balance"),
        *[(f"item-{i}", 0.23 - 0.15 * i, "", "offer") for i in range(5)],
        *[(f"cost-{i}", 0.23 - 0.15 * i, "", "price") for i in range(5)],
        ("footer", -0.64, "", "balance"),
    ]:
        add(
            name,
            -0.965 if style == "offer" else 0.965 if style == "price" else 0,
            y,
            1,
            1,
            {
                "sindri.ui.text": dict(
                    text=label,
                    anchor=(
                        "left"
                        if style == "offer"
                        else "right" if style == "price" else "center"
                    ),
                    font="fonts/ChakraPetch-Bold.ttf",
                    font_size=0.05,
                    line_height=0.06,
                    layer=121,
                ),
                "weave.style": dict(classes=[style]),
            },
        )
        entities[-1]["parent"] = "workshop"
    # Hit targets follow the same panel coordinates as the visible rows.
    for i in range(6):
        close = i == 5
        add(
            "dismiss" if close else f"purchase-{i}",
            0,
            -0.64 if close else 0.23 - 0.15 * i,
            2.03,
            0.21 if close else 0.15,
            {
                "sindri.ui.image": dict(
                    texture="art/grit.png",
                    tint=[1, 1, 1, 0],
                    layer=122,
                    anchor="center",
                ),
                "sindri.ui.button": dict(label=""),
            },
        )
        entities[-1]["parent"] = "workshop"
    Path("mine.scene").write_text(
        json.dumps(
            dict(format_version=10, metadata=dict(name="Underhold"), entities=entities),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    art()
    sounds()
    claims.bake()
    scene()
