"""Portable side-by-side review of the actual Survey 731 building sprites."""

import base64
import sys
from pathlib import Path


def export(destination):
    template = Path("tools/town_preview.html").read_text()
    for name in ("town", "station", "station-ruin"):
        data = base64.b64encode(Path(f"art/{name}.png").read_bytes()).decode()
        template = template.replace(f"@{name}@", "data:image/png;base64," + data)
    Path(destination).write_text(template)


if __name__ == "__main__":
    export(sys.argv[1])
