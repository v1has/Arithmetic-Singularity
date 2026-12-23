// Cost-ordered enumeration of three-variable first-order formulas, one class per exact meaning on a finite set of worlds.
// A meaning is a bit table over (world, x, y, z). Cost = number of symbols, a word with its arguments counting 1.
// Up to R derivations of equal least cost are kept per meaning (reservoir), so ties can be broken at random or canonically.
#include <cstdint>
#include <cstring>
#include <random>
#include <vector>
typedef uint64_t u; typedef std::vector<u> V;
const int R = 6;
struct E {
  int W, n, B; long nb; V valid, z0[3]; long st[3]; V tab, hs; std::vector<int32_t> cost, dv, seen; std::vector<uint8_t> dep; std::vector<u> key; std::vector<int32_t> val; u mask; std::mt19937_64 rng; long tried = 0;
  long N() const { return cost.size(); }
  u hash(const u* t) const { u h = 0x9E3779B97F4A7C15ull; for (int i = 0; i < B; i++) { h ^= t[i]; h *= 0xff51afd7ed558ccdull; h ^= h >> 32; } return h | 1; }
  static void shr(u* o, const u* t, long k, int B) { long q = k >> 6; int r = k & 63; for (int i = 0; i < B; i++) { u a = i + q < B ? t[i + q] : 0, b = r && i + q + 1 < B ? t[i + q + 1] : 0; o[i] = r ? (a >> r) | (b << (64 - r)) : a; } }
  static void shl(u* o, const u* t, long k, int B) { long q = k >> 6; int r = k & 63; for (int i = B - 1; i >= 0; i--) { u a = i - q >= 0 ? t[i - q] : 0, b = r && i - q - 1 >= 0 ? t[i - q - 1] : 0; o[i] = r ? (a << r) | (b >> (64 - r)) : a; } }
  void ex(int v, const u* t, u* o) const { static thread_local V a, r; a.resize(B); r.assign(B, 0); for (int k = 0; k < n; k++) { shr(a.data(), t, k * st[v], B); for (int i = 0; i < B; i++) r[i] |= a[i] & z0[v][i]; } memset(o, 0, 8 * B); for (int k = 0; k < n; k++) { shl(a.data(), r.data(), k * st[v], B); for (int i = 0; i < B; i++) o[i] |= a[i]; } for (int i = 0; i < B; i++) o[i] &= valid[i]; }
  void grow() { V k2(key.size() * 2, 0); std::vector<int32_t> v2(k2.size()); u m = k2.size() - 1; for (size_t i = 0; i < key.size(); i++) if (key[i]) { u j = key[i] >> 7 & m; while (k2[j]) j = (j + 1) & m; k2[j] = key[i]; v2[j] = val[i]; } key.swap(k2); val.swap(v2); mask = m; }
  long find(u h) const { u j = h >> 7 & mask; while (key[j]) { if (key[j] == h) return val[j]; j = (j + 1) & mask; } return -1; }
  void add(const u* t, int c, int op, int a, int b) {
    tried++; u h = hash(t); u j = h >> 7 & mask; while (key[j]) { if (key[j] == h) { int i = val[j]; if (cost[i] == c) { int s = seen[i]++; int p = s < R ? s : (int)(rng() % (s + 1)); if (p < R) { dv[(i * R + p) * 3] = op; dv[(i * R + p) * 3 + 1] = a; dv[(i * R + p) * 3 + 2] = b; } } return; } j = (j + 1) & mask; }
    bool any = false, all = true; for (int i = 0; i < B; i++) { any |= t[i] != 0; all &= t[i] == valid[i]; } if (!any || all) return;
    key[j] = h; val[j] = N(); hs.push_back(h); cost.push_back(c); seen.push_back(1); size_t q = dv.size(); dv.resize(q + 3 * R, -1); dv[q] = op; dv[q + 1] = a; dv[q + 2] = b; tab.insert(tab.end(), t, t + B); if ((u)N() * 2 > mask) grow();
  }
};
extern "C" {
// ops: 0 atom(a = index) 1 not 2 and 3 or 4 implies 5,6,7 exists x,y,z 8,9,10 forall x,y,z
E* run(int W, int n, const u* valid, int na, const u* atoms, long budget, int maxcost, u seed, int qc) {   // qc = cost of a quantifier
  E* e = new E; e->W = W; e->n = n; e->nb = (long)W * n * n * n; e->B = (e->nb + 63) / 64; int B = e->B; e->valid.assign(valid, valid + B); e->st[0] = n * n; e->st[1] = n; e->st[2] = 1; e->rng.seed(seed); e->key.assign(1 << 16, 0); e->val.assign(1 << 16, 0); e->mask = (1 << 16) - 1;
  for (int v = 0; v < 3; v++) { e->z0[v].assign(B, 0); for (long i = 0; i < e->nb; i++) if (i / e->st[v] % n == 0) e->z0[v][i >> 6] |= 1ull << (i & 63); }
  std::vector<long> lv{0, 0}; for (int i = 0; i < na; i++) e->add(atoms + (long)i * B, 1, 0, i, -1); lv.push_back(e->N()); V o(B), p(B);
  auto T = [&](long i) { return e->tab.data() + i * B; };
  for (int c = 2; c <= maxcost && e->N() < budget; c++) {
    e->tab.reserve(e->tab.size() * 2);
    for (long i = lv[c - 1]; i < lv[c] && e->N() < budget; i++) { V t(T(i), T(i) + B); for (int k = 0; k < B; k++) o[k] = ~t[k] & e->valid[k]; e->add(o.data(), c, 1, i, -1); }
    if (c > qc) for (long i = lv[c - qc]; i < lv[c - qc + 1] && e->N() < budget; i++) { V t(T(i), T(i) + B); for (int k = 0; k < B; k++) o[k] = ~t[k] & e->valid[k]; V q = o; for (int v = 0; v < 3; v++) { e->ex(v, t.data(), o.data()); if (memcmp(o.data(), t.data(), 8 * B)) e->add(o.data(), c, 5 + v, i, -1); e->ex(v, q.data(), p.data()); for (int k = 0; k < B; k++) p[k] = ~p[k] & e->valid[k]; if (memcmp(p.data(), t.data(), 8 * B)) e->add(p.data(), c, 8 + v, i, -1); } }
    for (int a = 1; a <= c - 2; a++) { int b = c - 1 - a; for (long i = lv[a]; i < lv[a + 1] && e->N() < budget; i++) { V t(T(i), T(i) + B); for (long j = lv[b]; j < lv[b + 1]; j++) { if (e->N() >= budget) break; const u* s = T(j); if (a < b || (a == b && i < j)) { for (int k = 0; k < B; k++) o[k] = t[k] & s[k]; e->add(o.data(), c, 2, i, j); s = T(j); for (int k = 0; k < B; k++) o[k] = t[k] | s[k]; e->add(o.data(), c, 3, i, j); s = T(j); } if (i != j) { for (int k = 0; k < B; k++) o[k] = (~t[k] & e->valid[k]) | s[k]; e->add(o.data(), c, 4, i, j); } } } }
    lv.push_back(e->N());
  }
  e->dep.resize(e->N()); return e;
}
long size(E* e) { return e->N(); } long tried(E* e) { return e->tried; }
void get(E* e, int32_t* cost, u* hs, int32_t* dv, int32_t* seen) { memcpy(cost, e->cost.data(), 4 * e->N()); memcpy(hs, e->hs.data(), 8 * e->N()); memcpy(dv, e->dv.data(), 4 * e->dv.size()); memcpy(seen, e->seen.data(), 4 * e->N()); }
void deps(E* e, uint8_t* o) { V t(e->B); for (long i = 0; i < e->N(); i++) { o[i] = 0; for (int v = 0; v < 3; v++) { e->ex(v, &e->tab[i * e->B], t.data()); if (memcmp(t.data(), &e->tab[i * e->B], 8 * e->B)) o[i] |= 1 << v; } } }
void table(E* e, long i, u* o) { memcpy(o, &e->tab[i * e->B], 8 * e->B); }
u hash(E* e, const u* t) { return e->hash(t); }
// cheapest formulas agreeing with t on mask: returns cost (or -1); *cnt = how many at that cost, *good = how many of them equal t everywhere
int fit(E* e, const u* t, const u* m, long* cnt, long* good) { int best = -1; *cnt = *good = 0; int B = e->B; for (long i = 0; i < e->N(); i++) { if (best >= 0 && e->cost[i] > best) break; const u* s = &e->tab[i * B]; bool ok = true; for (int k = 0; k < B && ok; k++) ok = ((s[k] ^ t[k]) & m[k]) == 0; if (ok) { best = e->cost[i]; ++*cnt; *good += memcmp(s, t, 8 * B) == 0; } } return best; }
// goal-directed step: cheapest t = a AND b (mode 0) or a OR b (mode 1) from stored meanings, looking at the `cap` cheapest compatible ones. returns total cost, up to 6 random ties in out
int split(E* e, const u* t, int mode, int cap, int bound, u seed, int32_t* out, int* nout) {
  int B = e->B, best = bound; std::vector<int> c; for (long i = 0; i < e->N() && (int)c.size() < cap; i++) { const u* s = &e->tab[i * B]; bool ok = true; for (int k = 0; k < B && ok; k++) ok = mode ? (s[k] & ~t[k]) == 0 : (t[k] & ~s[k]) == 0; if (ok) c.push_back(i); }
  std::mt19937_64 g(seed); long seen = 0; *nout = 0; for (size_t i = 0; i < c.size(); i++) { const u* a = &e->tab[(long)c[i] * B]; if (e->cost[c[i]] * 2 + 1 > best) break; for (size_t j = i; j < c.size(); j++) { int q = e->cost[c[i]] + e->cost[c[j]] + 1; if (q > best) break; const u* b = &e->tab[(long)c[j] * B]; bool ok = true; for (int k = 0; k < B && ok; k++) ok = mode ? (a[k] | b[k]) == t[k] : (a[k] & b[k]) == t[k]; if (!ok) continue; if (q < best) { best = q; seen = 0; *nout = 0; } long p = seen++; if (p >= 6) p = g() % seen; if (p < 6) { out[2 * p] = c[i]; out[2 * p + 1] = c[j]; if (*nout < 6) ++*nout; } } }
  return *nout ? best : -1; }
void drop(E* e) { delete e; }
}
