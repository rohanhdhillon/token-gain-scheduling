"""Order-swapped manifests (experiments.swap) and the position-or-identity comparison (experiments.order)."""
import unittest

from experiments.order import summarize, wilson
from experiments.swap import swap

INDEX = {"A": 0, "B": 1}


def faces_row(case, subjects, present):
    """A two-subject image in which only the subjects in `present` are drawn, each recognizably."""
    faces = [dict(box=[0, 0, 1, 1], prob=0.99, area=0.1, sims=[0.8 if s == p else 0.1 for s in INDEX])
             for p in present]
    return dict(config="x", case_id=case, seed=42, subjects=list(subjects), safety_flag=False, faces=faces)


def runs(lost):
    """Original ("A-B-pNN") and swapped ("B-A-pNN") runs; lost(subjects) names who is not drawn."""
    original, swapped = {}, {}
    for n in range(4):
        for run, subjects in ((original, ("A", "B")), (swapped, ("B", "A"))):
            case = f"{subjects[0]}-{subjects[1]}-p{n:02d}"
            run[(case, 42)] = faces_row(case, subjects, [s for s in subjects if s != lost(subjects)])
    return original, swapped


class Swap(unittest.TestCase):
    def test_swaps_words_subjects_and_references(self):
        item = dict(id="000001-000612-p08", subjects=["000001", "000612"],
                    prompt="a photo of a man <|image|> and a woman <|image|> at the beach",
                    references=["refs/000001.jpg", "refs/000612.jpg"])
        self.assertEqual(swap(item), dict(
            id="000612-000001-p08", subjects=["000612", "000001"],
            prompt="a photo of a woman <|image|> and a man <|image|> at the beach",
            references=["refs/000612.jpg", "refs/000001.jpg"]))
        self.assertEqual(swap(swap(item)), item)

    def test_rejects_single_and_mislabeled_cases(self):
        with self.assertRaises(ValueError):
            swap(dict(id="000001-p00", subjects=["000001"], prompt="a man <|image|>", references=["r.jpg"]))
        with self.assertRaises(ValueError):
            swap(dict(id="000612-000001-p08", subjects=["000001", "000612"],
                      prompt="a man <|image|> and a woman <|image|>", references=["a.jpg", "b.jpg"]))


class Order(unittest.TestCase):
    def test_position_effect_loses_the_same_slot(self):
        orders, consistency = summarize(*runs(lambda subjects: subjects[1]), INDEX, tau=0.5)
        self.assertEqual([o["second_lost"] for o in orders], [1.0, 1.0])
        self.assertEqual(consistency, dict(cases=4, both_orders_lose_one=4, same_slot=4, same_person=0))

    def test_wilson_interval(self):
        lo, hi = wilson(68, 100)
        self.assertAlmostEqual(lo, 0.5834, places=4)  # textbook value for 68/100
        self.assertAlmostEqual(hi, 0.7633, places=4)
        self.assertEqual(wilson(0, 10)[0], 0.0)

    def test_identity_effect_loses_the_same_person(self):
        orders, consistency = summarize(*runs(lambda subjects: "B"), INDEX, tau=0.5)
        self.assertEqual([(o["second_lost"], o["first_lost"]) for o in orders], [(1.0, 0.0), (0.0, 1.0)])
        self.assertEqual(consistency, dict(cases=4, both_orders_lose_one=4, same_slot=0, same_person=4))


if __name__ == "__main__":
    unittest.main()
