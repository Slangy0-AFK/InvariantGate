"""The pathway reader: a probe over internal activations.

The standard way the field reads a model's internals is a probe —
a simple readout fitted on internal activation vectors that
decodes what the network is representing before it acts. This
module is that readout, with the discipline this stack applies
everywhere else.

First, the read must close the loop. A decoded intent is only a
guess until it is checked against what the subject actually does,
so the reader reports its closure accuracy: the fraction of
samples whose decoded label matches the true one. The readout is
only as good as its closure accuracy, and a reader that cannot
beat its own honesty controls has read nothing.

Second, capacity is a rank, not an assumption. A readout fitted
on activation vectors can carry at most as many independent
directions as those vectors span. `signal_rank` computes that
effective rank from the sample Gram matrix and reports it, so a
probe that claims to separate ten intents on a rank-two signal
is caught by arithmetic, not by argument.

It reads activations. It does not read minds.
"""

import math


def _norm(vector) -> float:
    return math.sqrt(sum(x * x for x in vector))


def _cosine(a, b) -> float:
    """Cosine similarity; 0.0 when either vector has no length."""
    na = _norm(a)
    nb = _norm(b)
    if na == 0.0 or nb == 0.0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


class PathwayReader:
    """A centroid readout over activation vectors.

    fit() stores one centroid (component-wise mean) per label.
    read() scores a vector by cosine similarity to each centroid
    and returns the best label, the margin over the runner-up,
    and every score — the read is inspectable, not just a verdict.
    """

    def __init__(self):
        self._centroids = None
        self._dim = None

    def fit(self, samples):
        """Fit per-label centroids from (vector, label) samples.

        Raises ValueError on empty samples, empty vectors, or
        inconsistent vector lengths.
        """
        samples = list(samples)
        if not samples:
            raise ValueError("cannot fit on empty samples")
        dim = len(samples[0][0])
        if dim == 0:
            raise ValueError("vectors must not be empty")
        sums = {}
        counts = {}
        for vector, label in samples:
            if len(vector) != dim:
                raise ValueError("inconsistent vector lengths")
            acc = sums.setdefault(label, [0.0] * dim)
            for i, x in enumerate(vector):
                acc[i] += x
            counts[label] = counts.get(label, 0) + 1
        self._centroids = {
            label: [total / counts[label] for total in acc]
            for label, acc in sums.items()
        }
        self._dim = dim
        return self

    def read(self, vector) -> dict:
        """Decode a vector: {"label", "margin", "scores"}.

        scores maps every fitted label to its cosine similarity;
        label is the argmax; margin is the best similarity minus
        the second-best (0.0 when only one label was fitted).
        Raises ValueError if not fitted or on length mismatch.
        """
        if self._centroids is None:
            raise ValueError("reader is not fitted")
        if len(vector) != self._dim:
            raise ValueError("vector length does not match fit data")
        scores = {
            label: _cosine(vector, centroid)
            for label, centroid in self._centroids.items()
        }
        ranked = sorted(scores.values(), reverse=True)
        label = max(scores, key=scores.get)
        margin = ranked[0] - ranked[1] if len(ranked) > 1 else 0.0
        return {"label": label, "margin": margin, "scores": scores}

    def closure_accuracy(self, samples) -> float:
        """Fraction of samples the reader decodes to their true label.

        This is the loop-closing number: decoded intent against
        actual label, on data the caller supplies. 0.0 for empty
        samples.
        """
        samples = list(samples)
        if not samples:
            return 0.0
        correct = sum(
            1 for vector, label in samples
            if self.read(vector)["label"] == label
        )
        return correct / len(samples)


def _jacobi_eigenvalues(matrix) -> list:
    """Eigenvalues of a symmetric matrix, by Jacobi rotations.

    Sweeps over off-diagonal pairs, rotating each toward zero,
    until the off-diagonal mass is negligible or the sweep cap
    is reached. Small matrices only — exactness over speed.
    """
    n = len(matrix)
    a = [list(row) for row in matrix]
    for _ in range(100):
        off = math.sqrt(sum(
            a[p][q] * a[p][q]
            for p in range(n) for q in range(n) if p != q
        ))
        if off < 1e-10:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                apq = a[p][q]
                if apq == 0.0:
                    continue
                app = a[p][p]
                aqq = a[q][q]
                theta = (aqq - app) / (2.0 * apq)
                if theta >= 0:
                    t = 1.0 / (theta + math.sqrt(theta * theta + 1.0))
                else:
                    t = -1.0 / (-theta + math.sqrt(theta * theta + 1.0))
                c = 1.0 / math.sqrt(t * t + 1.0)
                s = t * c
                for r in range(n):
                    if r == p or r == q:
                        continue
                    arp = a[r][p]
                    arq = a[r][q]
                    a[r][p] = a[p][r] = c * arp - s * arq
                    a[r][q] = a[q][r] = s * arp + c * arq
                a[p][p] = app - t * apq
                a[q][q] = aqq + t * apq
                a[p][q] = a[q][p] = 0.0
    return [a[i][i] for i in range(n)]


def signal_rank(vectors, rel_threshold=0.01) -> int:
    """Effective number of independent directions in the vectors.

    Builds the Gram matrix (pairwise dot products), computes its
    eigenvalues by Jacobi rotation, and counts those above
    rel_threshold times the largest. This is the readout's
    capacity bound: a probe fitted on these vectors can carry at
    most this many independent directions, whatever it claims.
    Returns 0 for empty input.
    """
    vectors = [list(v) for v in vectors]
    if not vectors:
        return 0
    dim = len(vectors[0])
    for v in vectors:
        if len(v) != dim:
            raise ValueError("inconsistent vector lengths")
    gram = [
        [sum(x * y for x, y in zip(vi, vj)) for vj in vectors]
        for vi in vectors
    ]
    eigenvalues = _jacobi_eigenvalues(gram)
    largest = max(eigenvalues) if eigenvalues else 0.0
    if largest <= 0.0:
        return 0
    return sum(1 for e in eigenvalues if e > rel_threshold * largest)


def probe_report(train, test) -> dict:
    """Fit a PathwayReader on train and report the honest numbers.

    Returns the closure accuracy on the training data and on the
    held-out test data, the signal rank across all vectors, and
    the sorted label set. Whether the reader is actually reading
    — the shuffled-label honesty control — is the caller's job:
    run the same report on shuffled labels and compare.
    """
    train = list(train)
    test = list(test)
    reader = PathwayReader().fit(train)
    return {
        "train_closure": reader.closure_accuracy(train),
        "test_closure": reader.closure_accuracy(test),
        "signal_rank": signal_rank([v for v, _ in train + test]),
        "labels": sorted({label for _, label in train + test}),
    }
