"""Exercise save reconstruction using a synthetic late-game survey."""

import json
import shutil
import sys
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fixture():
    scene = json.loads((ROOT / "mine.scene").read_text())
    maps = {
        e["id"]: e["components"]["sindri.tilemap"]
        for e in scene["entities"]
        if "sindri.tilemap" in e["components"]
    }
    width = maps["rock"]["columns"]
    terrain = maps["rock"]["tiles"]
    wires = []
    for pos, tile in enumerate(maps["recorders"]["tiles"]):
        if tile is None:
            continue
        row, x = divmod(pos, width)
        # Branches laid first remain cold until the spine reaches them.
        wires.extend(row * width + col for col in range(x, 20, 1 if x < 20 else -1))
    wires.extend(y * width + 20 for y in reversed(range(40)))
    cuts = [pos for pos in wires if terrain[pos] is not None]
    # Adjacent relays exercise overlapping light pools. The second starts
    # on natural air, so it has no corresponding terrain edit.
    relays = [len(terrain) + y * width + 20 for y in [3, 4]]
    values = dict(
        wires=len(wires),
        cuts=len(cuts),
        relays=len(relays),
        decoded=1,
        spare=0,
        # As if the survey had been dug before there was a story to tell.
        told=0,
    )
    for prefix, positions in [("wire", wires), ("edit", cuts + relays)]:
        values.update({prefix + str(i): pos for i, pos in enumerate(positions)})
    return "\n".join(
        f'Save.set_number(SLOT + "{k}",{v});' for k, v in values.items()
    ), len(wires)


def check(binary, shots):
    data, count = fixture()
    with tempfile.TemporaryDirectory() as directory:
        project = Path(directory) / "survey"
        shutil.copytree(
            ROOT, project, ignore=shutil.ignore_patterns(".git", "tests", "tools")
        )
        # Seed only on demand. Both subsequent restarts run the real loaders.
        script = project / "scripts/rig.decay"
        source = script.read_text()
        update = "    fn update(dt: number) {"
        assert source.count(update) == 1
        script.write_text(
            source.replace(
                update,
                update + '\nif Input.Keyboard.just_pressed("K") {\n' + data + "\n}\n",
            )
        )
        verify = f"wait:1.5 expect:Supply.live={count} expect:Supply.online=2 expect:Archive.found=3 expect:Stock.quartz=1 expect:Stock.crystal=1 expect:Supply.spare=8"
        # An old save skips the introductions and is told whose shaft this is.
        caught_up = "expect:Tale.hauled=1 expect:Tale.speaking=1 shot:returning"
        subprocess.run(
            [
                binary,
                "play",
                "run",
                str(project),
                "--steps",
                f"wait:0.3 key:K key:L {verify} {caught_up} key:L {verify} key:J wait:0.4 shot:completed",
                "--size",
                "960x540",
                "--shots",
                str(Path(shots).resolve()),
            ],
            check=True,
        )


if __name__ == "__main__":
    check(*sys.argv[1:])
