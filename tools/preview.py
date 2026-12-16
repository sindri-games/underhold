"""Export the game's actual sprite atlas as a portable animation review page."""

import base64
import json
from pathlib import Path
import sys


def export(destination):
    scene = json.loads(Path("mine.scene").read_text())
    rig = next(e for e in scene["entities"] if e["id"] == "rig")
    clips = rig["components"]["sindri.animation.sprite"]["clips"]
    atlas = base64.b64encode(Path("art/miner.png").read_bytes()).decode()
    page = Path("tools/preview.html").read_text()
    Path(destination).write_text(
        page.replace("ATLAS_DATA", atlas).replace("CLIP_DATA", json.dumps(clips))
    )


if __name__ == "__main__":
    export(sys.argv[1])
