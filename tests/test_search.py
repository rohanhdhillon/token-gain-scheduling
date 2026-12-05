"""The schedule search keeps to its dev split, rule and budget."""
import unittest

import numpy as np
import torch

from experiments.search import (ANCHORS, DEV, HIGH, LOW, box_points, dev_cases, halton, identity_scores,
                                objective, search, summarize)


def rows(n_single=2, n_pair=2, identity=0.5, clip=0.2):
    return ([dict(n_subjects=1, identity=identity, clip=clip)] * n_single +
            [dict(n_subjects=2, identity=identity - 0.1, clip=clip + 0.01)] * n_pair)


class Search(unittest.TestCase):
    def test_dev_cases_keep_only_dev_subjects(self):
        cases = [({"subjects": [DEV[0]]}, None), ({"subjects": [DEV[0], DEV[1]]}, None),
                 ({"subjects": [DEV[0], "999999"]}, None), ({"subjects": ["999999"]}, None)]
        self.assertEqual(len(dev_cases(cases)), 2)

    def test_rule_needs_both_splits_within_tolerance(self):
        reference = summarize(rows(clip=0.2))
        self.assertEqual(objective(summarize(rows(identity=0.6, clip=0.196)), reference), (True, 0.55))
        feasible, _ = objective(summarize(rows(identity=0.9, clip=0.19)), reference)
        self.assertFalse(feasible)

    def test_box_points_stay_in_the_box_and_share_the_late_gain(self):
        self.assertTrue(np.all((halton(50, 3) >= 0) & (halton(50, 3) < 1)))
        points = np.array(box_points(30))
        self.assertTrue(np.all(points >= LOW) and np.all(points <= HIGH))
        np.testing.assert_array_equal(points[:, 2], points[:, 3])
        self.assertEqual(len({tuple(p) for p in points}), 30)

    def test_identity_is_the_weaker_matched_subject(self):
        ref = torch.eye(2, 4)
        faces = torch.tensor([[0.0, 0.9, 0, 0], [0.7, 0.0, 0, 0]])
        self.assertAlmostEqual(identity_scores([faces], [ref])[0], 0.7, places=6)
        self.assertEqual(identity_scores([None], [ref]), [0.0])
        self.assertAlmostEqual(identity_scores([faces[:1]], [ref[1:]])[0], 0.9, places=6)

    def test_search_runs_anchors_first_respects_budget_and_picks_best_feasible(self):
        calls = []

        def evaluate(gains):
            calls.append(gains)
            g = np.array(gains)
            # Identity peaks at a first-step gain of 0.6; alignment falls once the first gain passes 0.7.
            identity = 0.6 - (g[0] - 0.6) ** 2 - 0.1 * np.abs(g[1:] - 1).sum()
            clip = 0.2 - max(0.0, g[0] - 0.7) * 0.05
            return rows(identity=identity, clip=clip), 0

        logged = []
        ranked = search(evaluate, budget=20, n_box=6, log=logged.append)
        self.assertEqual(calls[0], ANCHORS["plain"])
        self.assertEqual([c for c in calls[:4]], list(ANCHORS.values()))
        self.assertLessEqual(len(calls), 20)
        self.assertEqual(len(logged), len(calls))
        best = ranked[0]
        self.assertTrue(best["feasible"])
        self.assertTrue(all(best["value"] >= e["value"] for e in ranked if e["feasible"]))
        self.assertAlmostEqual(best["gains"][0], 0.6, delta=0.15)


if __name__ == "__main__":
    unittest.main()
