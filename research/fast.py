"""Vectorised charge-space dynamics on the full cube [0,b)^m (symmetrised by sorting)."""
import numpy as np
def stepv(G, d, b):
    """G: (N,m) int array sorted descending"""
    m = d // 2; N = len(G)
    raw = np.zeros((N, d), np.int64); raw[:, :m] = G; raw[:, d - m:] = -G[:, ::-1]
    c = np.zeros(N, np.int64)
    for i in range(d - 1, -1, -1):
        v = raw[:, i] + c; neg = v < 0; raw[:, i] = v + b * neg; c = -neg.astype(np.int64)
    raw.sort(axis=1); D = raw[:, ::-1]
    return D[:, :m] - D[:, ::-1][:, :m]
def key(G, b):
    k = np.zeros(len(G), np.int64)
    for i in range(G.shape[1]): k = k * b + G[:, i]
    return k
def simplex(m, b):
    g = np.indices((b,) * m).reshape(m, -1).T
    ok = np.all(g[:, :-1] >= g[:, 1:], axis=1)
    return g[ok]
def solve(d, b):
    """returns G, succ, depth, recurrent mask, attractor label, periods"""
    m = d // 2; G = simplex(m, b); k = key(G, b); pos = np.full(b ** m, -1, np.int64); pos[k] = np.arange(len(G))
    nx = pos[key(stepv(G, d, b), b)]
    S = np.arange(len(G)); sizes = [len(G)]
    while True:
        T = np.unique(nx[S])
        if len(T) == len(S): break
        S = T; sizes.append(len(S))
    rec = np.zeros(len(G), bool); rec[S] = True
    dep = np.zeros(len(G), np.int64); u = np.arange(len(G)); t = 0
    while not rec[u].all(): dep += ~rec[u]; u = np.where(rec[u], u, nx[u])
    lab = np.full(len(G), -1); per = []
    for s in S:
        if lab[s] < 0:
            v = s; n = 0
            while lab[v] < 0: lab[v] = len(per); v = nx[v]; n += 1
            per.append(n)
    return G, nx, dep, rec, lab[u], per, sizes
