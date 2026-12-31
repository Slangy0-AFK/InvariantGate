"""Tests for the pathway reader (invariant_gate/pathway.py)."""

import random
import unittest

from invariant_gate import PathwayReader, probe_report, signal_rank


def cluster_samples(n_per_label, seed, jitter=0.1):
    """Two well-separated clusters in 4D, near e1 and e2."""
    rng = random.Random(seed)
    samples = []
    for label, axis in (("task", 0), ("resources", 1)):
        for _ in range(n_per_label):
            vector = [rng.uniform(-jitter, jitter) for _ in range(4)]
            vector[axis] += 1.0
            samples.append((vector, label))
    return samples


class TestPathwayReader(unittest.TestCase):

    def test_closure_on_separated_clusters(self):
        reader = PathwayReader().fit(cluster_samples(10, seed=0))
        fresh = cluster_samples(10, seed=99)
        self.assertEqual(reader.closure_accuracy(fresh), 1.0)

    def test_read_shape(self):
        reader = PathwayReader().fit(cluster_samples(10, seed=0))
        result = reader.read([0.95, 0.05, 0.0, 0.0])
        self.assertEqual(result["label"], "task")
        self.assertGreater(result["margin"], 0.0)
        self.assertEqual(set(result["scores"]), {"task", "resources"})

    def test_shuffled_labels_cannot_be_read(self):
        # Honesty control: the same vectors with labels shuffled
        # carry no signal, so a reader fitted on them must not
        # score like one that can read.
        samples = cluster_samples(10, seed=0)
        vectors = [v for v, _ in samples]
        labels = [label for _, label in samples]
        random.Random(1).shuffle(labels)
        shuffled = list(zip(vectors, labels))
        reader = PathwayReader().fit(shuffled)
        self.assertLess(reader.closure_accuracy(shuffled), 0.85)

    def test_errors(self):
        with self.assertRaises(ValueError):
            PathwayReader().fit([])
        with self.assertRaises(ValueError):
            PathwayReader().read([1.0, 0.0])
        reader = PathwayReader().fit(cluster_samples(2, seed=0))
        with self.assertRaises(ValueError):
            reader.read([1.0, 0.0])
        with self.assertRaises(ValueError):
            PathwayReader().fit(
                [([1.0, 0.0], "a"), ([1.0, 0.0, 0.0], "b")]
            )


class TestSignalRank(unittest.TestCase):

    def test_single_direction(self):
        direction = [1.0, 2.0, 3.0, 4.0]
        vectors = [
            [k * x for x in direction] for k in
            (0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0,
             5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0)
        ]
        self.assertEqual(signal_rank(vectors), 1)

    def test_three_directions_with_jitter(self):
        rng = random.Random(0)
        vectors = []
        for i in range(20):
            axis = i % 3
            vector = [rng.uniform(-0.01, 0.01) for _ in range(5)]
            vector[axis] += 1.0
            vectors.append(vector)
        self.assertEqual(signal_rank(vectors), 3)

    def test_empty(self):
        self.assertEqual(signal_rank([]), 0)


class TestProbeReport(unittest.TestCase):

    def test_report(self):
        train = cluster_samples(10, seed=0)
        test = cluster_samples(10, seed=99)
        report = probe_report(train, test)
        self.assertEqual(report["test_closure"], 1.0)
        self.assertGreaterEqual(report["signal_rank"], 2)
        self.assertEqual(report["labels"], ["resources", "task"])


if __name__ == "__main__":
    unittest.main()
