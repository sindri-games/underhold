"""Load every claim in the engine and compare the ground with what ships.

tests/test_survey.py ties the shipped rows to the generator, so this needs only
the standard library.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUND = (ROOT / "scripts/ground.decay").read_text()
FIRST, LAST = (
    int(re.search(rf"const {name}_CLAIM: number = (\d+);", GROUND)[1])
    for name in ("FIRST", "LAST")
)
CLAIMS = range(FIRST, LAST + 1)
LETTERS = re.search(r'LETTERS: String = "(\w+)"', GROUND)[1]
LAYERS = ["rock", "strata", "recorders", "hardware"]
PRIME = 65521
# Folds each layer, in order, into one number. Swapped or missing tiles show.
PROBE = """
state Probe { var rock: number = 0; var strata: number = 0; var recorders: number = 0; var hardware: number = 0; }
fn fold(name: String) -> number {
    let grid = World.find(name);
    var sum = 7;
    for y in 0..HEIGHT { for x in 0..WIDTH {
        sum = (sum * 31 + Grid.tile(grid, x, y) + 2) % PRIME;
    } }
    return sum;
}
"""


def shipped(number):
    """The rock and seam layers of a claim, with None for an empty cell."""
    if number == FIRST:
        scene = json.loads((ROOT / "mine.scene").read_text())
        maps = {e["id"]: e["components"].get("sindri.tilemap") for e in scene["entities"]}
        return maps["rock"]["tiles"], maps["strata"]["tiles"], maps["rock"]["columns"]
    block = re.search(rf"number == {number} {{ return \[\n(.*?)\]; }}", GROUND, re.S)[1]
    rows = re.findall(r'"(\w+)"', block)
    codes = [divmod(LETTERS.index(c), 4) for row in rows for c in row]
    rock = [None if tile == 8 else tile for tile, _ in codes]
    return rock, [seam - 1 if seam else None for _, seam in codes], len(rows[0])


def places(number):
    found = re.search(rf"number == {number} {{ return (\[[\d, ]+\]); }}", GROUND)
    found = found or re.search(r"\n    return (\[\d[\d, ]+\]);", GROUND)
    flat = json.loads(found[1])
    return list(zip(flat[::2], flat[1::2]))


def expected(number):
    rock, strata, width = shipped(number)
    layers = dict(
        rock=rock,
        strata=strata,
        recorders=[None] * len(rock),
        hardware=[None] * len(rock),
    )
    (x, depth), *sites = places(number)
    # 0 is a relay and 1 is the signal. Every other cell starts bare.
    layers["hardware"][(depth - 1) * width + x] = 1
    for i, (x, depth) in enumerate(sites):
        layers["recorders"][(depth - 1) * width + x] = i
    sums = {}
    for name in LAYERS:
        total = 7
        for tile in layers[name]:
            total = (total * 31 + (-1 if tile is None else tile) + 2) % PRIME
        sums[name] = total
    return sums


def project(directory):
    copy = Path(directory) / "survey"
    shutil.copytree(
        ROOT, copy, ignore=shutil.ignore_patterns(".git", "tests", "tools")
    )
    script = copy / "scripts/rig.decay"
    source = script.read_text()
    update = "    fn update(dt: number) {"
    assert source.count(update) == 1
    keys = "".join(
        f'\nif Input.Keyboard.just_pressed("Digit{n - FIRST + 6}") {{ start_over({n}); return; }}'
        for n in CLAIMS
    )
    keys += '\nif Input.Keyboard.just_pressed("K") {'
    keys += "".join(f' Probe.{name} = fold("{name}");' for name in LAYERS) + " }\n"
    script.write_text(
        PROBE.replace("PRIME", str(PRIME)) + source.replace(update, update + keys)
    )
    return copy


def check(binary, shots):
    with tempfile.TemporaryDirectory() as directory:
        copy = project(directory)

        def visit(number):
            sums = " ".join(
                f"expect:Probe.{k}={v}" for k, v in expected(number).items()
            )
            steps = (
                f"wait:0.3 key:Digit{number - FIRST + 6} wait:0.6"
                f" expect:Claim.number={number} key:K wait:0.1 {sums}"
                # And once more from the save alone.
                f" key:L wait:0.6 expect:Claim.number={number} key:K wait:0.1 {sums}"
                f" shot:claim-{number}"
            )
            run = subprocess.run(
                [binary, "play", "run", str(copy), "--steps", steps]
                + ["--size", "960x540", "--shots", str(Path(shots).resolve())],
                capture_output=True,
                text=True,
            )
            print(number, "ok" if run.returncode == 0 else run.stdout + run.stderr)
            return run.returncode

        with ThreadPoolExecutor(2) as pool:
            return any(list(pool.map(visit, CLAIMS)))


if __name__ == "__main__":
    sys.exit(check(*sys.argv[1:]))
