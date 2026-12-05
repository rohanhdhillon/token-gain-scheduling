"""People-level intervals widen when prompts of the same person move together."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from experiments.cluster_ci import add_presence, case_interval, cluster_interval, paired


class ClusterIntervals(unittest.TestCase):
    def test_correlated_clusters_widen_the_interval(self):
        rng = np.random.default_rng(0)
        effects = rng.normal(0, 0.05, size=15)            # one shift per person
        clusters = np.repeat(np.arange(15), 30).astype(str)
        diff = effects[clusters.astype(int)] + rng.normal(0, 0.01, size=450)
        case = case_interval(diff, np.random.default_rng(1), b=2000)
        people = cluster_interval(diff, clusters, np.random.default_rng(1), b=2000)
        self.assertGreater(people[1] - people[0], 2 * (case[1] - case[0]))

    def test_singleton_clusters_match_the_case_bootstrap(self):
        diff = np.random.default_rng(2).normal(0.02, 0.1, size=400)
        clusters = np.arange(400).astype(str)
        case = case_interval(diff, np.random.default_rng(3), b=4000)
        people = cluster_interval(diff, clusters, np.random.default_rng(3), b=4000)
        np.testing.assert_allclose(case, people, atol=0.004)

    def test_paired_drops_flagged_cases_and_labels_pairs_by_subjects(self):
        row = lambda s, v, flag=False: dict(n_subjects=len(s), subjects=s, identity=v, safety_flag=flag)
        data = {"t": {("a", 42): row(["2", "1"], 0.5), ("b", 42): row(["1", "2"], 0.4, True)},
                "c": {("a", 42): row(["2", "1"], 0.3), ("b", 42): row(["1", "2"], 0.2)}}
        diff, clusters = paired(data, "t", "c", 2, "identity")
        np.testing.assert_allclose(diff, [0.2])
        self.assertEqual(clusters, ["1+2"])

    def test_presence_is_100_when_both_people_are_recognized(self):
        face = lambda case, sims: dict(case_id=case, seed=42, subjects=["1", "2"], safety_flag=False,
                                       faces=[dict(sims=s) for s in sims])
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "references.json").write_text(json.dumps({"subjects": ["1", "2"]}))
            rows = [face("a", [[0.6, 0.1], [0.1, 0.5]]), face("b", [[0.6, 0.1]])]
            (d / "t.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            row = lambda: dict(n_subjects=2, subjects=["1", "2"], identity=0.5, safety_flag=False)
            data = {"t": {("a", 42): row(), ("b", 42): row(), ("c", 42): row()}}
            add_presence(data, d)
        self.assertEqual(data["t"][("a", 42)]["both_present"], 100.0)
        self.assertEqual(data["t"][("b", 42)]["both_present"], 0.0)
        self.assertNotIn("both_present", data["t"][("c", 42)])


if __name__ == "__main__":
    unittest.main()
