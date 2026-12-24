import re
import tomllib
import unittest
from pathlib import Path

from tools.cast import FACES
from tools.recorders import SITES
from tools.scene import LOTS, POSTS

STORY = Path("scripts/story.decay").read_text()
LINES = re.findall(r'"([a-z]+)\|([^"]*)"', STORY)


class Story(unittest.TestCase):
    def test_every_line_fits_its_panel(self):
        # Four lines of the narrowest panel, with room for uneven breaks.
        self.assertGreater(len(LINES), 60)
        for who, words in LINES:
            self.assertIn(who, FACES)
            self.assertLessEqual(len(words), 132, words)
            # The speech is set as rich text in a Latin face.
            self.assertTrue(words.isascii() and "[" not in words, words)

    def test_every_speaker_has_a_face_and_a_voice(self):
        shipped = tomllib.loads(Path("sindri.toml").read_text())["assets"]["include"]
        for who in FACES:
            self.assertIn(f"voice-{who}.wav", shipped)
            self.assertTrue(Path(f"voice-{who}.wav").exists())
        # The recorder only speaks from the tapes.
        self.assertEqual(set(FACES) - set(POSTS), {"tape"})

    def test_directions_match_the_ground(self):
        steps = STORY[STORY.index("shared fn goal") : STORY.index("fn beat_lines")]
        for x, depth in SITES:
            self.assertIn(f"X {x - 20:+}, {depth} m", steps)
        for lot in LOTS.values():
            self.assertIn(f"X {lot - 20:+}\"", steps)

    def test_nobody_stands_on_a_restoration_prompt(self):
        for x in POSTS.values():
            for lot in LOTS.values():
                self.assertGreater(abs(int(x) - lot), 2)
