import json
import unittest
from pathlib import Path

from tools import claims, geology
from tools.scene import DEPTH, NAMES, SEED, WIDTH, survey


def ground(number):
    return survey(SEED) if number == SEED else claims.ground(number)[0]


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

    def test_the_loader_ships_what_the_generator_made(self):
        # The engine side of this is tests/claims.py.
        source = Path("scripts/ground.decay").read_text()
        self.assertEqual(claims.CLAIMS[SEED]["signal"], (20, 40))
        for number in claims.CLAIMS:
            places = [*claims.CLAIMS[number]["signal"]]
            for site in claims.sites(number):
                places += site
            self.assertIn(f"return {places};", source)
            if number == SEED:
                continue
            cells, _ = claims.ground(number)
            rows = claims.encode(cells, geology.deposits(cells, WIDTH, number))
            self.assertEqual((len(rows), {len(r) for r in rows}), (DEPTH, {WIDTH}))
            for row in rows:
                self.assertIn(f'"{row}"', source)

    def test_every_claim_can_be_finished(self):
        seen = []
        for number, claim in claims.CLAIMS.items():
            with self.subTest(claim=number):
                cells = ground(number)
                self.assertNotIn(cells, seen)
                seen.append(cells)
                self.assertEqual(len(cells), WIDTH * DEPTH)
                self.assertEqual(cells[20::WIDTH][:4], [0, 4, 0, 5])
                # The first haul never opens onto a vent.
                near = [cells[y * WIDTH + x] for y in range(5) for x in range(18, 23)]
                self.assertNotIn(7, near)
                sites = claims.sites(number)
                self.assertEqual(sorted(d for _, d in sites), [d for _, d in sites])
                for x, depth in [*sites, claim["signal"]]:
                    self.assertTrue(2 < x < WIDTH - 2 and depth < DEPTH)
                    # Open air to stand in, and rock to stand on.
                    self.assertIsNone(cells[(depth - 1) * WIDTH + x])
                    self.assertIsNotNone(cells[depth * WIDTH + x])
                self.assertNotIn(claim["signal"], sites)
                # The ending waits below 31 m, so the signal must be deeper.
                self.assertGreater(claim["signal"][1], geology.THERMAL)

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
        for number in claims.CLAIMS:
            cells = ground(number)
            held = {"alloy": 0, "quartz": 0, "crystal": 0}
            for rock, seam in zip(cells, deposits(cells, WIDTH, number)):
                if rock in (4, 5, 6):
                    grade = 1 + (seam == 1)
                    held["alloy"] += (rock - 3) * 2 * grade
                    held["quartz"] += grade * (rock == 5)
                    held["crystal"] += grade * (rock == 6)
            for kind, town in [("alloy", 28), ("quartz", 1), ("crystal", 1)]:
                with self.subTest(claim=number, kind=kind):
                    self.assertLess(sum(table(kind)) + town, held[kind] / 2)
        for kind in ("alloy", "quartz", "crystal"):
            prices = table(kind)
            self.assertEqual(len(prices), len(labels))
            for i, label in enumerate(labels):
                # A stage has a name exactly when it can be reached and costs.
                sold = i % 3 < stages[i // 3]
                self.assertEqual(bool(label), sold)
                self.assertTrue(sold or prices[i] == 0)
