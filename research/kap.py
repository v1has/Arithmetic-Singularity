"""Core exact arithmetic for Kaprekar's routine in 'charge space'.

A d-digit base-b number with sorted digits D1>=...>=Dd has gaps
g_i = D_i - D_{d+1-i}, i=1..m, m=floor(d/2), and K(n) = sum g_i (b^{d-i} - b^{i-1}).
So K(n) depends on n only through g ("charge"). Everything below acts on g.
"""
import itertools, math
import numpy as np

def digits_of_K(g, d, b):
    """digits (most significant first) of K for charge g, by explicit borrow."""
    m = d // 2
    raw = list(g) + [0] * (d - 2 * m) + [-x for x in reversed(g)]
    c = 0
    for i in range(d - 1, -1, -1):
        v = raw[i] + c
        c = 0
        if v < 0: v += b; c = -1
        raw[i] = v
    assert c == 0
    return raw

def step(g, d, b):
    D = sorted(digits_of_K(g, d, b), reverse=True)
    return tuple(D[i] - D[d - 1 - i] for i in range(d // 2))

def charges(d, b):
    m = d // 2
    for t in itertools.combinations_with_replacement(range(b - 1, -1, -1), m):
        yield t

def weight_table(d, b):
    """number of d-digit strings (leading zeros allowed) per charge"""
    from collections import Counter
    W = Counter(); f = math.factorial
    for D in itertools.combinations_with_replacement(range(b - 1, -1, -1), d):
        w = f(d)
        for k in Counter(D).values(): w //= f(k)
        W[tuple(D[i] - D[d - 1 - i] for i in range(d // 2))] += w
    return W

def analyse(d, b):
    """successor array, depth to cycle, cycle id, cycles list"""
    C = list(charges(d, b)); ix = {g: i for i, g in enumerate(C)}
    nx = [ix[step(g, d, b)] for g in C]
    n = len(C); depth = [-1] * n; att = [-1] * n; cyc = []
    for s in range(n):
        path = []; seen = {}; u = s
        while depth[u] < 0 and u not in seen:
            seen[u] = len(path); path.append(u); u = nx[u]
        if depth[u] < 0:
            k = seen[u]; loop = path[k:]
            for v in loop: depth[v] = 0; att[v] = len(cyc)
            cyc.append(loop); path = path[:k]
        for v in reversed(path): depth[v] = depth[nx[v]] + 1; att[v] = att[nx[v]]
    return C, nx, depth, att, cyc
