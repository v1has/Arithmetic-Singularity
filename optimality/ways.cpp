// Extra read-only queries on the existing engine: every way, not only the cheapest, to build a meaning from stored ones.
#include "../workarounds/engine.cpp"
extern "C" {
// for each stored meaning and each quantifier (exists x,y,z, forall x,y,z): hash of the result
void quants(E* e, u* o) { int B = e->B; V a(B), q(B); for (long i = 0; i < e->N(); i++) { const u* t = &e->tab[i * B]; for (int k = 0; k < B; k++) q[k] = ~t[k] & e->valid[k];
  for (int v = 0; v < 3; v++) { e->ex(v, t, a.data()); o[i * 6 + v] = e->hash(a.data()); e->ex(v, q.data(), a.data()); for (int k = 0; k < B; k++) a[k] = ~a[k] & e->valid[k]; o[i * 6 + 3 + v] = e->hash(a.data()); } } }
// t = a AND b (mode 0) / a OR b (mode 1) with total cost <= bound: a random sample of up to K pairs from the `cap` cheapest compatible meanings. returns how many there are
long pairs(E* e, const u* t, int mode, int cap, int bound, u seed, int K, int32_t* out, int* nout) {
  int B = e->B; std::vector<int> c; for (long i = 0; i < e->N() && (int)c.size() < cap; i++) { const u* s = &e->tab[i * B]; if (e->cost[i] + 2 > bound) break; bool ok = true, eq = true; for (int k = 0; k < B && ok; k++) { ok = mode ? (s[k] & ~t[k]) == 0 : (t[k] & ~s[k]) == 0; eq &= s[k] == t[k]; } if (ok && !eq) c.push_back(i); }
  std::mt19937_64 g(seed); long seen = 0; *nout = 0; for (size_t i = 0; i < c.size(); i++) { const u* a = &e->tab[(long)c[i] * B]; if (2 * e->cost[c[i]] + 1 > bound) break; for (size_t j = i + 1; j < c.size(); j++) { if (e->cost[c[i]] + e->cost[c[j]] + 1 > bound) break; const u* b = &e->tab[(long)c[j] * B]; bool ok = true;
    for (int k = 0; k < B && ok; k++) ok = (mode ? (a[k] | b[k]) : (a[k] & b[k])) == t[k]; if (!ok) continue; long p = seen++ < K ? seen - 1 : (long)(g() % seen); if (p < K) { out[2 * p] = c[i]; out[2 * p + 1] = c[j]; if (seen <= K) *nout = seen; } } }
  return seen; }
}
