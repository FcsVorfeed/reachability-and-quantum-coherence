"""Recover the four probabilities in Theorem 1 using integer multiplicities."""

from collections import Counter
from fractions import Fraction


def success(counts, dimension):
    """Compare a marginal spectrum with the uniform diagonal on its support."""
    size = sum(counts.values())
    # Total variation is the sum of positive eigenvalue differences.
    excess = sum(max(0, dimension * n - size) for n in counts.values())
    return (1 + Fraction(excess, size * dimension)) / 2


def rates(r):
    # Each column represents the cross-region CZ gates for one final branch.
    unit = [1 << i for i in range(r)]
    columns = [0, *unit, *(u ^ v for u, v in zip(unit, unit[1:]))]
    assert len(columns) == 2 * r and sum(x.bit_count() for x in columns) == 3 * r - 2
    reachable = Counter(columns)
    # Count each odd subset by its character label My without listing 2^(2r-1) subsets.
    even, odd = Counter({0: 1}), Counter()
    for x in columns:
        add_even = Counter({y ^ x: n for y, n in odd.items()})
        add_odd = Counter({y ^ x: n for y, n in even.items()})
        even.update(add_even)
        odd.update(add_odd)
    assert sum(odd.values()) == 2 ** (2 * r - 1)
    # For a pure state both marginals have the same nonzero eigenvalues.
    return tuple((success(c, 2**r), success(c, sum(c.values()))) for c in (reachable, odd))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions when running the example.")
    for r in (2, 3, 4, 5, 14):
        half = Fraction(1, 2)
        result = rates(r)
        assert result == ((1 - Fraction(r, 2**r), half), (half, 1 - Fraction(1, 2**r)))
    print("14 diamonds, 28 final branches, 40 CZ gates, 56 wires per region")
    for support, (a, b) in zip(("Reachable", "Static"), result):
        print(f"{support:10} A = {str(a):>11}    B = {str(b):>11}")
