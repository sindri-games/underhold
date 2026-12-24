import json
import unittest
from pathlib import Path

from tools.scene import DEPTH, NAMES, SEED, WIDTH, survey


class Survey(unittest.TestCase):
    def test_baked_map(self):
        scene = json.loads(Path("mine.scene").read_text())
        rock = next(e for e in scene["entities"] if e["id"] == "rock")
        grid = rock["components"]["sindri.tilemap"]
        self.assertEqual(grid["tiles"], survey(SEED))
        self.assertEqual(grid["palette"], NAMES)
        self.assertNotEqual(survey(SEED), survey(SEED + 1))

    def test_landing_and_signal(self):
        for seed in range(100):
            cells = survey(seed)
            self.assertEqual(len(cells), WIDTH * DEPTH)
            self.assertEqual(cells[20::WIDTH][:4], [0, 4, 0, 5])
            self.assertTrue(all(tile is None or tile < 8 for tile in cells))
            self.assertIsNone(cells[39 * WIDTH + 20])
            self.assertNotIn(9, cells)

    def test_geology_matches_rock(self):
        from tools.geology import deposits, THERMAL

        cells = survey(SEED)
        seams = deposits(cells, WIDTH, SEED)
        self.assertEqual(set(seams), {0, 1, 2, None})
        for i, seam in enumerate(seams):
            if seam == 0:
                self.assertIn(cells[i], (0, 1, 2, 3))
            if seam == 1:
                self.assertIn(cells[i], (4, 5, 6))
            if seam == 2:
                self.assertGreaterEqual(i // WIDTH + 1, THERMAL)
                self.assertIn(cells[i], (2, 3))
        self.assertEqual(seams[31 * WIDTH + 20], 1)

    def test_recorders_in_open_caves(self):
        from tools.recorders import SITES
        import re

        cells = survey(SEED)
        source = Path("scripts/archive.decay").read_text()
        menu = Path("scripts/workshop.decay").read_text()
        for key, axis in zip(("xs", "depths"), zip(*SITES)):
            self.assertEqual(
                json.loads(
                    re.search(r"var " + key + r": List<number> = (.*);", source)[1]
                ),
                list(axis),
            )
        for x, depth in SITES:
            self.assertIsNone(cells[(depth - 1) * WIDTH + x])
            self.assertIsNotNone(cells[depth * WIDTH + x])
            self.assertIn(f"X {x-20:+}    {depth} m", menu)

    def test_every_stage_is_affordable(self):
        """The mountain must hold what the workshop and the town ask for."""
        import re
        from tools.geology import deposits

        menu = Path("scripts/workshop.decay").read_text()

        def table(name):
            return json.loads(
                re.search(rf"var {name}: List<\w+> = (\[.*?\]);", menu, re.S)[1]
            )

        stages, labels = table("stages"), table("labels")
        self.assertEqual(len(labels), 3 * len(stages))
        cells = survey(SEED)
        seams = deposits(cells, WIDTH, SEED)
        held = {"alloy": 0, "quartz": 0, "crystal": 0}
        for rock, seam in zip(cells, seams):
            if rock in (4, 5, 6):
                grade = 1 + (seam == 1)
                held["alloy"] += (rock - 3) * 2 * grade
                held["quartz"] += grade * (rock == 5)
                held["crystal"] += grade * (rock == 6)
        for kind, town in [("alloy", 28), ("quartz", 1), ("crystal", 1)]:
            prices = table(kind)
            self.assertEqual(len(prices), len(labels))
            for i, label in enumerate(labels):
                # A stage has a name exactly when it can be reached and costs.
                sold = i % 3 < stages[i // 3]
                self.assertEqual(bool(label), sold)
                self.assertTrue(sold or prices[i] == 0)
            self.assertLess(sum(prices) + town, held[kind] / 2)
