"""Play the actual scene in an isolated copy, observing Sindri's active frame."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def check(binary):
    root = Path(__file__).resolve().parents[1]
    scene = json.loads((root / "mine.scene").read_text())
    rig = next(e for e in scene["entities"] if e["id"] == "rig")
    clips = rig["components"]["sindri.animation.sprite"]["clips"]
    # The probe only exists in the disposable project. Changing the active
    # clip on the real Rig exercises the same sheet binding as gameplay.
    with tempfile.TemporaryDirectory() as directory:
        project = Path(directory) / "survey"
        shutil.copytree(
            root, project, ignore=shutil.ignore_patterns(".git", "tests", "tools")
        )
        script = project / "scripts/rig.decay"
        source = script.read_text()
        steps = []
        cases = []
        for i, (name, clip) in enumerate(clips.items()):
            cases.append(
                f'if tick == {i*90} {{ Animation.play(this.entity, "{name}"); Mine.picture = 0; }}'
            )
            steps.append(f"wait:1.5 expect:Mine.picture={len(clip['frames'])-1}")
        probe = """
    var tick: number = 0;
    fn update(dt: number) {
        CASES
        if tick % 90 > 0 { Mine.picture = max(Mine.picture, Animation.frame(this.entity)); }
        tick += 1;
    }
}
"""
        script.write_text(
            source.split("    fn update(dt:")[0].replace(
                "state Mine {", "state Mine { var picture: number = 0;"
            )
            + probe.replace("CASES", "\n".join(cases))
        )
        subprocess.run(
            [binary, "play", "run", str(project), "--steps", " ".join(steps)],
            check=True,
        )


if __name__ == "__main__":
    check(sys.argv[1])
