"""Exact zero-tunnelling ground state of the cells that switch together.

Each clock zone is minimized jointly over all 4^n combinations of the states A, B, C
and D, in the field of the fixed inputs and of the cells of the preceding zone, which
hold their states. Cells that have not switched yet are neutral. Cells released
earlier are neutral (`released=False`, the default) or keep their states
(`released=True`), which bounds the influence of the release phase. The charges are
those of the ICHA Hamiltonian of QCASim (background +e/4 per dot, eps_r = 12.9)."""
import itertools, math
import numpy as np

V = 1.602176634e-19 / (4 * math.pi * 8.8541878128e-12 * 12.9) * 1e12  # meV nm
STATES = 'ABCD'
DOT = {'C': 0, 'B': 1, 'D': 2, 'A': 3}           # one of the two occupied dots
OPPOSITE = dict(zip('ABCD', 'BADC'))
CHARGE = np.array([[(1.0 if k % 4 == DOT[s] else 0.0) - 0.25 for k in range(8)] for s in STATES])


def dots(p, r):
    return np.array([[p[0] + r * math.cos(k * math.pi / 4), p[1] + r * math.sin(k * math.pi / 4)] for k in range(8)])


def coupling(a, b, r):
    """4 x 4 energies (meV): state of the cell at a, state of the cell at b."""
    d = np.linalg.norm(dots(a, r)[:, None] - dots(b, r)[None], axis=2)
    return CHARGE @ (V / d) @ CHARGE.T


class Layout:
    def __init__(self, inputs, cells, r=14.0):
        self.ni, self.n = len(inputs), len(cells)
        p = list(inputs) + list(cells)
        self.J = {(i, j): coupling(p[i], p[j], r) for i in range(len(p)) for j in range(len(p)) if i != j}

    def solve(self, zones, vector, released=False):
        """States of all cells and the smallest margin (ueV): the energy, above the ground
        state, of the best configuration of a group in which one of its cells has another
        state, minimized over cells and groups."""
        fixed = {i: STATES.index(s) for i, s in enumerate(vector)}
        state, margin = {}, float('inf')
        for z in sorted(set(zones)):
            group = [self.ni + k for k in range(self.n) if zones[k] == z]
            source = {**fixed, **{c: s for c, s in state.items() if released or zones[c - self.ni] == z - 1}}
            m = len(group)
            E = np.zeros((4,) * m)
            for a, c in enumerate(group):
                shape = [1] * m
                shape[a] = 4
                E = E + sum(self.J[c, o][:, s] for o, s in source.items()).reshape(shape)
                for b in range(a):
                    shape = [1] * m
                    shape[a] = shape[b] = 4
                    E = E + self.J[group[b], c].reshape(shape)
            k = np.unravel_index(np.argmin(E), E.shape)
            for a, c in enumerate(group):
                state[c] = int(k[a])
                best = E.min(axis=tuple(x for x in range(m) if x != a)) if m > 1 else E
                margin = min(margin, 1000 * (min(best[s] for s in range(4) if s != k[a]) - E[k]))
        return ''.join(STATES[state[self.ni + k]] for k in range(self.n)), margin


def majority(v):
    for s in v:
        if v.count(s) >= 2:
            return s
    return next(s for s in v if OPPOSITE[s] not in v)


# QCASim's random displacement (defects.displacement, defects.seed)
def _uniform(seed, layer, cell, stream):
    m = (1 << 64) - 1
    z = (seed * 0x9E3779B97F4A7C15 & m) + (layer << 40) + (cell << 8) + stream & m
    for _ in range(2):
        z = z + 0x9E3779B97F4A7C15 & m
        z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9 & m
        z = (z ^ (z >> 27)) * 0x94D049BB133111EB & m
        z ^= z >> 31
    return ((z >> 11) + 0.5) / 2 ** 53


def normal(seed, layer, cell, stream):
    return math.sqrt(-2 * math.log(_uniform(seed, layer, cell, 2 * stream))) * math.cos(
        2 * math.pi * _uniform(seed, layer, cell, 2 * stream + 1))
