#!/usr/bin/env python3
"""Exact ground state of three coupled cells at finite tunnelling energy (36^3 = 46 656 states).

  QCASIM_SRC=<QCASim repository> python3 tunnelling.py > tunnelling.tsv

Uses the Hamiltonian of QCASim's validation/exact. The basis holds the 36 states per cell that are
symmetric under exchange of its two electrons. Tunnelling and the Coulomb energy conserve this symmetry,
so the gap within the sector is the one that matters for a slow switch. Groups:
  gate      M, O1, O2 of the original diagonal gate, input arms held (diagonal link: A <-> B)
  junction  wire end and both branch entrances of the inverter with all three in one zone
Columns: group, input, tunnelling energy (meV), gap to the first excited state (ueV),
and the polarization (P_AB, P_CD) of every cell (A = -1, B = +1; C = +1, D = -1)."""
import os, sys
sys.path.insert(0, os.path.join(os.environ['QCASIM_SRC'], 'validation', 'exact'))
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
from exact import *
from offaxis import ARCH, charges, STATES

V = vq(12.9); diag, hops = cell_terms(ARCH, 12.9); occ = occupancy(8); BG = .25
i = [h[0] for h in hops]; j = [h[1] for h in hops]; I = sp.identity(36, format='csr')
T1 = sp.coo_matrix((np.ones(2 * len(hops)), (i + j, j + i)), shape=(64, 64)).toarray()
key = {}
for n in range(64):  # the two orders of an electron pair have the same occupation and energy
    key.setdefault(tuple(occ[n]), []).append(n)
assert len(key) == 36 and all(np.ptp(diag[q]) < 1e-9 for q in key.values())
P = np.zeros((64, 36))
for m, q in enumerate(key.values()):
    P[q, m] = 1 / np.sqrt(len(q))
assert np.abs(T1 @ P - P @ (P.T @ T1 @ P)).max() < 1e-12  # the sector is invariant
first = [q[0] for q in key.values()]; occ, diag = occ[first], diag[first]
T1 = sp.csr_matrix(P.T @ T1 @ P)
T = (sp.kron(sp.kron(T1, I), I) + sp.kron(sp.kron(I, T1), I) + sp.kron(sp.kron(I, I), T1)).tocsr()
DIAGONAL = {'A': 'B', 'B': 'A', 'C': 'C', 'D': 'D'}


def solve(cells, sources, energies):
    d = [dots(ARCH, p) for p in cells]; o = occ - BG
    f = [diag + occ @ sum(coupling(x, dots(ARCH, p), V) @ (charges(STATES[s]) - BG) for p, s in sources) for x in d]
    w = {(a, b): o @ coupling(d[a], d[b], V) @ o.T for a, b in ((0, 1), (1, 2), (0, 2))}
    E = (f[0][:, None, None] + f[1][None, :, None] + f[2][None, None, :]
         + w[0, 1][:, :, None] + w[1, 2][None, :, :] + w[0, 2][:, None, :]).reshape(-1)
    rng = np.random.default_rng(1)
    for t in energies:
        # random start vector, so that no state is missed
        e, v = sla.eigsh((T * t + sp.diags(E)).tocsr(), k=4, which='SA', v0=rng.standard_normal(36 ** 3), tol=1e-8, ncv=60)
        k = np.argsort(e); e, v0 = e[k], v[:, k[0]]
        p = (v0 ** 2).reshape(36, 36, 36)
        yield t, 1000 * (e[1] - e[0]), [polarization(occ.T @ p.sum(axis=a)) for a in ((1, 2), (0, 2), (0, 1))]


if __name__ == '__main__':
    energies = [1.0, .5, .2, .1, .07, .06, .05, .04, .03, .02, .01]
    jobs = []
    for y, x, z in ('BCA',):  # BAD is its mirror image (C <-> D)
        q = [((-120, -120), y), ((-120, 120), x), ((120, -120), z), ((-60, -60), DIAGONAL[y]), ((-60, 60), DIAGONAL[x]), ((60, -60), DIAGONAL[z])]
        jobs.append(('gate', y + x + z, [(0, 0), (60, 60), (120, 120)], q))
    jobs.append(('junction', 'A', [(-120, 0), (-120, 60), (-120, -60)], [((-180, 0), 'A')]))
    print('group\tinput\ttunnelling_meV\tgap_ueV\tcell1\tcell2\tcell3')
    for name, inp, cells, q in jobs:
        for t, gap, P in solve(cells, q, energies):
            print(name, inp, t, f'{gap:.2f}', *(f'{p[0]:+.3f},{p[1]:+.3f}' for p in P), sep='\t', flush=True)
