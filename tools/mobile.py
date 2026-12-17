"""Add Underhold's mobile input adapter to the pinned Sindri web export."""

import sys
from pathlib import Path


def install(root):
    page = root / "index.html"
    html = page.read_text()
    marker = '<script id="underhold-input">'
    if marker in html:
        html = (
            html[: html.index(marker)]
            + html[html.index("</script>", html.index(marker)) + 9 :]
        )
    source = (Path(__file__).resolve().parents[1] / "web" / "controls.js").read_text()
    assert html.count("</body>") == 1
    page.write_text(html.replace("</body>", marker + source + "</script></body>"))


if __name__ == "__main__":
    install(Path(sys.argv[1]))
