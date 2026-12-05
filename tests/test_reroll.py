"""Drawing again on failure: the second draw replaces exactly the failed images and adds its passes."""
import unittest

import numpy as np

from experiments.reroll import simulate


def draw(both, two, identity, passes=4):
    n = len(both)
    return dict(both=np.array(both, float), two=np.array(two, float), identity=np.array(identity, float),
                clip_text=np.arange(n, dtype=float), passes=np.full(n, float(passes)))


class Reroll(unittest.TestCase):
    first = draw([100, 0, 0, 100], [1, 0, 1, 1], [0.5, 0.0, 0.1, 0.6])
    second = draw([0, 100, 100, 0], [0, 1, 1, 0], [0.2, 0.4, 0.5, 0.3])

    def test_one_draw_keeps_the_first_image(self):
        chosen, again = simulate(self.first, self.second, None)
        self.assertFalse(again.any())
        np.testing.assert_array_equal(chosen["identity"], self.first["identity"])
        self.assertEqual(chosen["passes"].mean(), 4)

    def test_face_count_redraws_only_images_under_two_faces(self):
        chosen, again = simulate(self.first, self.second, "faces")
        np.testing.assert_array_equal(again, [False, True, False, False])
        np.testing.assert_array_equal(chosen["both"], [100, 100, 0, 100])
        np.testing.assert_array_equal(chosen["passes"], [4, 8, 4, 4])

    def test_recognition_check_redraws_every_image_without_both_people(self):
        chosen, again = simulate(self.first, self.second, "both")
        np.testing.assert_array_equal(again, [False, True, True, False])
        np.testing.assert_allclose(chosen["identity"], [0.5, 0.4, 0.5, 0.6])


if __name__ == "__main__":
    unittest.main()
