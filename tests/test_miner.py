import json
from pathlib import Path
import unittest

from PIL import Image

from tools.miner import CLIPS, frame


class Miner(unittest.TestCase):
    def test_animation_atlas(self):
        scene = json.loads(Path("mine.scene").read_text())
        rig = next(e for e in scene["entities"] if e["id"] == "rig")
        clips = rig["components"]["sindri.animation.sprite"]["clips"]
        self.assertEqual(set(clips), set(CLIPS))
        grid = json.loads(Path("art/miner.sheet").read_text())["grid"]
        with Image.open("art/miner.png") as image:
            self.assertEqual(image.size, (grid["columns"] * 64, grid["rows"] * 64))
            for row, (name, (count, fps, loop)) in enumerate(CLIPS.items()):
                with self.subTest(name=name):
                    clip = clips[name]
                    self.assertEqual(len(clip["frames"]), count)
                    self.assertAlmostEqual(clip["seconds_per_frame"], 1 / fps)
                    self.assertEqual(clip["looping"], loop)
                    poses = set()
                    for i, key in enumerate(clip["frames"]):
                        self.assertEqual(grid["names"][row * grid["columns"] + i], key)
                        sprite = image.crop(
                            (64 * i, 64 * row, 64 * i + 64, 64 * row + 64)
                        )
                        self.assertEqual(sprite.tobytes(), frame(name, i).tobytes())
                        left, top, right, bottom = sprite.getbbox()
                        self.assertGreater(min(left, top, 64 - right, 64 - bottom), 0)
                        poses.add(sprite.tobytes())
                    self.assertEqual(len(poses), count)
