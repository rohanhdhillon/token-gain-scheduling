"""Prompt marking and gain schedules for the demo (no Gradio needed)."""
import unittest
from demo.app import mark, schedule
from tgs.conditioning import MARKER


class Demo(unittest.TestCase):
    def test_markers_follow_subject_words_in_photo_order(self):
        self.assertEqual(mark("a man, smiling, wearing a red hat", 1), f"a man {MARKER}, smiling, wearing a red hat")
        self.assertEqual(mark("a photo of a man and a woman cooking", 2),
                         f"a photo of a man {MARKER} and a woman {MARKER} cooking")
        self.assertEqual(mark("a man and a woman with a man", 2), f"a man {MARKER} and a woman {MARKER} with a man")
        self.assertEqual(mark("A Woman reading", 1), f"A Woman {MARKER} reading")
        self.assertEqual(mark("a mango and a man", 1), f"a mango and a man {MARKER}")  # whole words only

    def test_missing_subject_words_are_reported(self):
        for prompt, n in (("a dog in the snow", 1), ("a man in the snow", 2)):
            with self.assertRaises(ValueError):
                mark(prompt, n)

    def test_gains_start_after_the_text_only_steps(self):
        config, gains = schedule(4, 1.5, 0.75)
        self.assertEqual(config.delay, 1)
        self.assertEqual(gains.tolist(), [[0, 0], [1.5, 0.75], [1.5, 0.75], [1.5, 0.75]])
        config, gains = schedule(8, 2, 1)
        self.assertEqual(gains[:2].tolist(), [[0, 0], [0, 0]])
        self.assertEqual(gains[2:].unique(dim=0).tolist(), [[2, 1]])


if __name__ == "__main__":
    unittest.main()
