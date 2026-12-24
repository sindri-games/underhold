import re
import tomllib
import unittest
from pathlib import Path

from tools.cast import FACES, LOST
from tools.claims import CLAIMS
from tools.scene import LOTS, POSTS

STORY = Path("scripts/story.decay").read_text()
ELSEWHERE = Path("scripts/elsewhere.decay").read_text()
LINES = re.findall(r'"([a-z]+)\|([^"]*)"', STORY + ELSEWHERE)
BEATS = "ARRIVE HAUL DINER FOUNDRY GARDEN RIFT LIFTED STRUCK RESCUED SIGNAL ANSWER"
BEATS += " FOLLOW DARK LIT"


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
        # The recorder only speaks from the tapes, and the lost take turns.
        self.assertEqual(set(FACES) - set(POSTS) - set(LOST), {"tape"})

    def test_each_claim_has_someone_to_find(self):
        self.assertEqual(len(LOST), len(CLAIMS))
        for who, number in zip(LOST[1:], list(CLAIMS)[1:]):
            name = who.capitalize()
            self.assertIn(f'number == {number} {{ return "{name}"; }}', ELSEWHERE)
            # They speak for themselves only once they are up.
            spoken = [line for line in ELSEWHERE.splitlines() if f'"{who}|' in line]
            self.assertGreaterEqual(len(spoken), 6)
        notes = re.search(r"let notes: List<String> = \[(.*?)\];", ELSEWHERE, re.S)
        self.assertEqual(len(re.findall(r'"[^"]+"', notes[1])), 3 * len(CLAIMS))

    def test_every_beat_has_words_elsewhere(self):
        # HOME is what remains when no other beat matches.
        for beat in BEATS.split():
            self.assertIn(f"if beat == {beat} {{", ELSEWHERE)
        for i in ("TAPE", "TAPE + 1", "TAPE + 2"):
            self.assertIn(f"if beat == {i} {{", ELSEWHERE)

    def test_directions_come_from_the_claim(self):
        steps = STORY[STORY.index("shared fn goal") : STORY.index("fn beat_lines")]
        for i in (-1, 0, 1, 2):
            self.assertIn(f'place({i},", ")', steps)
        for lot in LOTS.values():
            self.assertIn(f"X {lot - 20:+}\"", steps)

    def test_nobody_stands_on_a_restoration_prompt(self):
        for x in POSTS.values():
            for lot in LOTS.values():
                self.assertGreater(abs(int(x) - lot), 2)
