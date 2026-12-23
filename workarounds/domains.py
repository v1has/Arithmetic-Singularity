"""Six domains. Development: arithmetic, relations. Evaluation: modular, maps, permutations, dynamics.
Words are listed before anything is hidden; each is definable from the base with three variables."""
import itertools, numpy as np
from worlds import Dom
x, y, z = 0, 1, 2
def pick(n, k, seed): return sorted(np.random.default_rng(seed).choice(n, k, replace=False))
def fn(maps, n): return np.array([[[i < len(m) and m[i] == j for j in range(n)] for i in range(n)] for m in maps])
def arithmetic(n=15):
    r = np.arange(n); a, b = np.meshgrid(r, r, indexing='ij'); return Dom('arithmetic', [n], dict(add=(a[:, :, None] + b[:, :, None] == r)[None], dvd=np.where(a == 0, b == 0, b % np.maximum(a, 1) == 0)[None], one=(r == 1)[None]), dict(
        even=(1, ('ey', ('add', y, y, x))), leq=(2, ('ez', ('add', x, z, y))), succ=(2, ('ez', ('and', ('one', z), ('add', x, z, y)))), coprime=(2, ('az', ('imp', ('and', ('dvd', z, x), ('dvd', z, y)), ('one', z)))),
        prime=(1, ('and', ('not', ('one', x)), ('ay', ('imp', ('dvd', y, x), ('or', ('one', y), ('eq', y, x)))))), properdiv=(2, ('and', ('dvd', x, y), ('not', ('eq', x, y)))), two=(1, ('ey', ('and', ('one', y), ('add', y, y, x))))))
def rel_words(R='R'): return dict(symmetric=(0, ('ax', ('ay', ('imp', (R, x, y), (R, y, x))))), reflexive=(0, ('ax', (R, x, x))), transitive=(0, ('ax', ('ay', ('imp', ('ez', ('and', (R, x, z), (R, z, y))), (R, x, y))))), antisymmetric=(0, ('ax', ('ay', ('imp', ('and', (R, x, y), (R, y, x)), ('eq', x, y))))), serial=(0, ('ax', ('ey', (R, x, y)))), leftunique=(0, ('ax', ('ay', ('imp', ('ez', ('and', (R, x, z), (R, y, z))), ('eq', x, y))))), linked=(2, ('or', (R, x, y), (R, y, x))), twostep=(2, ('ez', ('and', (R, x, z), (R, z, y)))))
def relations(seed=11, k=120):
    A = list(itertools.product([0, 1], repeat=9)); return Dom('relations', [3] * k, dict(R=np.array([np.reshape(A[i], (3, 3)) for i in pick(512, k, seed)])), rel_words())
def modular(ms=(4, 5, 6, 7, 8, 9)):
    n = max(ms); r = np.arange(n); return Dom('modular', list(ms), dict(mul=np.array([(np.multiply.outer(r, r)[:, :, None] % m == r) & (r[:, None, None] < m) & (r[None, :, None] < m) & (r < m) for m in ms])), dict(
        zero=(1, ('ay', ('mul', x, y, x))), one=(1, ('ay', ('mul', x, y, y))), unit=(1, ('ay', ('ez', ('mul', x, z, y)))), square=(1, ('ey', ('mul', y, y, x))), divides=(2, ('ez', ('mul', x, z, y))), associate=(2, ('and', ('ez', ('mul', x, z, y)), ('ez', ('mul', y, z, x)))), annihilates=(2, ('ez', ('and', ('mul', x, y, z), ('mul', z, x, z))))))
def map_words(): return dict(injective=(0, ('ax', ('ay', ('imp', ('ez', ('and', ('f', x, z), ('f', y, z))), ('eq', x, y))))), involution=(0, ('ax', ('ay', ('imp', ('f', x, y), ('f', y, x))))), idempotent=(0, ('ax', ('ay', ('imp', ('f', x, y), ('f', y, y))))), hasfixed=(0, ('ex', ('f', x, x))), constant=(0, ('ey', ('ax', ('f', x, y)))), samevalue=(2, ('ez', ('and', ('f', x, z), ('f', y, z)))), twostep=(2, ('ez', ('and', ('f', x, z), ('f', z, y)))), image=(1, ('ey', ('f', y, x))))
def maps(seed=12, k=100): A = list(itertools.product(range(4), repeat=4)); return Dom('maps', [4] * k, dict(f=fn([A[i] for i in pick(256, k, seed)], 4)), map_words())
def permutations(seed=13, k=60):
    A = list(itertools.permutations(range(4))) + [list(itertools.permutations(range(5)))[i] for i in pick(120, k - 24, seed)]; r = np.arange(5); lt = np.array([(r[:, None] < r) & (r < len(p)) for p in A]); return Dom('permutations', [len(p) for p in A], dict(p=fn(A, 5), lt=lt), dict(
        involution=(0, ('ax', ('ay', ('imp', ('p', x, y), ('p', y, x))))), derangement=(0, ('ax', ('not', ('p', x, x)))), exceedance=(1, ('ey', ('and', ('p', x, y), ('lt', x, y)))), least=(1, ('ay', ('not', ('lt', y, x)))), cover=(2, ('and', ('lt', x, y), ('not', ('ez', ('and', ('lt', x, z), ('lt', z, y)))))), inversion=(2, ('and', ('lt', x, y), ('ez', ('and', ('p', x, z), ('ex', ('and', ('p', y, x), ('lt', x, z))))))), twostep=(2, ('ez', ('and', ('p', x, z), ('p', z, y))))))
def dynamics(seed=14, k=110):
    A = list(itertools.product(itertools.product(range(4), repeat=4), itertools.product([0, 1], repeat=4))); q = [A[i] for i in pick(len(A), k, seed)]; return Dom('dynamics', [4] * k, dict(f=fn([a for a, _ in q], 4), S=np.array([s for _, s in q])), dict(
        invariant=(0, ('ax', ('ay', ('imp', ('and', ('S', x), ('f', x, y)), ('S', y))))), backinvariant=(0, ('ax', ('ay', ('imp', ('and', ('S', y), ('f', x, y)), ('S', x))))), holdsfixed=(0, ('ex', ('and', ('S', x), ('f', x, x)))), nonempty=(0, ('ex', ('S', x))), enters=(1, ('ey', ('and', ('f', x, y), ('S', y)))), injective=map_words()['injective'], twostep=map_words()['twostep'], image=map_words()['image']))
DEV, EVAL = [arithmetic, relations], [modular, maps, permutations, dynamics]
