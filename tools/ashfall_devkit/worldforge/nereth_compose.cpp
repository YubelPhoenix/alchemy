// The search of nereth_compose.py: expansion moves over every way to slide Angara across a land, each solved exactly by a graph cut.
// g++ -O3 -march=native -shared -fPIC -o compose.so nereth_compose.cpp
#include <cstdint>
#include <cstring>
#include <vector>
#include <random>
#include <chrono>
#include <algorithm>
using namespace std; typedef float F;
struct Cut { // Dinic on the land's cells; arcs 0 right 1 left 2 down 3 up
  int h, w, n; vector<F> c[4], s, t; vector<int> lev, q; vector<uint8_t> it, on;
  void init(int H, int W) { h = H; w = W; n = h*w; for (auto &a : c) a.assign(n, 0); s.assign(n, 0); t.assign(n, 0); lev.assign(n, -1); it.assign(n, 0); on.assign(n, 0); q.resize(n); }
  F dfs(int u, F f) {
    F got = 0; if (t[u] > 1e-4f) { F d = min(f, t[u]); t[u] -= d; got += d; if (got >= f-1e-5f) return got; }
    static const int R[4] = {1, 0, 3, 2}; const int D[4] = {1, -1, w, -w};
    for (; it[u] < 4; it[u]++) { int k = it[u]; if (c[k][u] <= 1e-4f) continue; int v = u+D[k]; if (lev[v] != lev[u]+1) continue; F d = dfs(v, min(f-got, c[k][u])); if (d > 0) { c[k][u] -= d; c[R[k]][v] += d; got += d; if (got >= f-1e-5f) return got; } }
    lev[u] = -2; return got; }
  bool bfs(const vector<int> &ns) { const int D[4] = {1, -1, w, -w}; int a = 0, b = 0; bool hit = false; for (int u : ns) { lev[u] = -1; it[u] = 0; } for (int u : ns) if (s[u] > 1e-4f) { lev[u] = 0; q[b++] = u; }
    while (a < b) { int u = q[a++]; if (t[u] > 1e-4f) hit = true; for (int k = 0; k < 4; k++) if (c[k][u] > 1e-4f) { int v = u+D[k]; if (on[v] && lev[v] == -1) { lev[v] = lev[u]+1; q[b++] = v; } } } return hit; }
  void run(const vector<int> &ns) { while (bfs(ns)) for (int u : ns) if (lev[u] == 0 && s[u] > 1e-4f) { F d = dfs(u, s[u]); s[u] -= d; } }
};
extern "C" double compose(int h, int w, int H, int W, int nsrc, int K, const int *st, const int *nb /*4*nsrc r l d u*/, const uint8_t *D /*4*K*K: l r t b strips*/, const uint8_t *inside, const float *U /*h*w*nsrc? no: per cell class rows*/,
  const uint64_t *sea, const uint64_t *want, const float *slack, const uint8_t *cls, const float *fit /*cells kinds * 13*/, const int *kind, const uint8_t *dry, const float *flagw /*cell*4: block deco trail plain*/, const float *block, const uint8_t *flags, const uint8_t *good, const uint8_t *need, const uint8_t *ways, int nborder, const int *bcell, const float *btab /*nborder*K*/, int *lab, double budget, int seed, double *stats) {
  int n = h*w; vector<int> bi(n, -1); for (int i = 0; i < nborder; i++) bi[bcell[i]] = i; const int *Nr = nb, *Nl = nb+nsrc, *Nd = nb+2*nsrc, *Nu = nb+3*nsrc; const size_t KK = (size_t)K*K; const uint8_t *Dl = D, *Dr = D+KK, *Dt = D+2*KK, *Db = D+3*KK;
  auto un = [&](int p, int a) -> F { F u = 85.f*__builtin_popcountll(sea[a]^want[p])/64.f*slack[p]; int c = cls[a]; if (dry[p] && c > 1) { u += fit[kind[p]*13+c]; u += flagw[p*4+1]*!(flags[a] & 1) + flagw[p*4+2]*!(flags[a] & 2); } u += flagw[p*4]*block[a] + flagw[p*4+3]*!(flags[a] & 4); u += 12.f*((flags[a] & 8) != 0); if (need[p]) { int miss = need[p] & ~ways[a]; u += 18.f*__builtin_popcount(miss & 15)+20.f*__builtin_popcount(miss >> 4); } if (bi[p] >= 0) u += btab[(size_t)bi[p]*K+st[a]]; return u; };
  auto dd = [&](const uint8_t *M, int a, int b) -> F { if (a < 0 || b < 0) return 60.f; return M[(size_t)st[a]*K+st[b]]*.33f; };
  auto vh = [&](int a, int b) -> F { if (Nr[a] == b && a < H*W) return 0; return min(dd(Dl, Nr[a], b), dd(Dr, a, Nl[b])); }; auto vv = [&](int a, int b) -> F { if (Nd[a] == b && a < H*W) return 0; return min(dd(Dt, Nd[a], b), dd(Db, a, Nu[b])); };
  vector<int> cells; for (int i = 0; i < n; i++) if (inside[i]) cells.push_back(i); vector<F> C(n, 0), T(n); for (int p : cells) C[p] = un(p, lab[p]); vector<int> nw(n), ns; vector<F> N(n); vector<uint8_t> can(n), seen(n); Cut g; g.init(h, w); mt19937 rng(seed); auto t0 = chrono::steady_clock::now(); auto el = [&] { return chrono::duration<double>(chrono::steady_clock::now()-t0).count(); };
  auto total = [&] { double e = 0; for (int p : cells) { e += C[p]; if ((p%w) < w-1 && inside[p+1]) e += vh(lab[p], lab[p+1]); if (p+w < n && inside[p+w]) e += vv(lab[p], lab[p+w]); } return e; };
  double E = total(); long took = 0, tried = 0; int rnd = 0;
  auto move = [&](auto src) {
    F gain = 0; ns.clear(); for (int p : cells) { int a = src(p); can[p] = 0; nw[p] = lab[p]; if (a < 0 || !good[a] || a == lab[p]) { continue; } F u = un(p, a); if (u > C[p]+45) continue; can[p] = 1; nw[p] = a; N[p] = u; if (u < C[p]) gain += C[p]-u; ns.push_back(p); }
    if (gain < .5f && rnd < 3) return; if (ns.empty()) return; for (int p : ns) { T[p] = N[p]-C[p]; for (int k = 0; k < 4; k++) g.c[k][p] = 0; g.on[p] = 1; }
    auto pr = [&](int p, int q, bool H_) { auto V = [&](int a, int b) { return H_ ? vh(a, b) : vv(a, b); }; F A = V(lab[p], lab[q]); if (can[p] && can[q]) { F B = V(lab[p], nw[q]), Cc = V(nw[p], lab[q]), Dd = V(nw[p], nw[q]); T[p] += Cc-A; T[q] += Dd-Cc; F cap = B+Cc-A-Dd; if (cap > 0) { g.c[H_ ? 0 : 2][p] += cap; } } else if (can[p]) T[p] += V(nw[p], lab[q])-A; else if (can[q]) T[q] += V(lab[p], nw[q])-A; };
    for (int p : ns) { int x = p%w; if (x < w-1 && inside[p+1]) pr(p, p+1, true); if (p+w < n && inside[p+w]) pr(p, p+w, false); if (x && inside[p-1] && !can[p-1]) pr(p-1, p, true); if (p >= w && inside[p-w] && !can[p-w]) pr(p-w, p, false); }
    // source side keeps (0), sink side takes (1): cost T if taken -> arc s->p of T when positive, p->t of -T when negative
    for (int p : ns) { g.s[p] = max(T[p], 0.f); g.t[p] = max(-T[p], 0.f); } g.run(ns); g.bfs(ns);
    vector<pair<int,int>> ch; vector<int> tk; for (int p : ns) if (g.lev[p] == -1) tk.push_back(p); for (int p : ns) g.on[p] = 0; if (tk.empty()) return;
    auto local = [&] { double e = 0; for (int p : tk) seen[p] = 1; for (int p : tk) { e += C[p]; int x = p%w; if (x < w-1 && inside[p+1]) e += vh(lab[p], lab[p+1]); if (p+w < n && inside[p+w]) e += vv(lab[p], lab[p+w]); if (x && inside[p-1] && !seen[p-1]) e += vh(lab[p-1], lab[p]); if (p >= w && inside[p-w] && !seen[p-w]) e += vv(lab[p-w], lab[p]); } for (int p : tk) seen[p] = 0; return e; };
    double a = local(); for (int p : tk) { swap(lab[p], nw[p]); swap(C[p], N[p]); } double b = local(); if (b < a-1e-3) { E += b-a; took++; } else for (int p : tk) { swap(lab[p], nw[p]); swap(C[p], N[p]); } };
  vector<pair<int,int>> sh; for (int a = -h+4; a < H-4; a++) for (int b = -w+4; b < W-4; b++) sh.push_back({a, b}); 
  for (rnd = 0; rnd < 40; rnd++) { shuffle(sh.begin(), sh.end(), rng); double e0 = E; for (auto &s : sh) { int a = s.first, b = s.second; move([&](int p) { int z = p/w+a, x = p%w+b; return z < 0 || x < 0 || z >= H || x >= W ? -1 : z*W+x; }); if (++tried%500 == 0) for (int k = 0; k < 3; k++) move([&](int) { return H*W+k; }); if (el() > budget) break; } fprintf(stderr, "round %d energy %.0f tried %ld took %ld %.0fs\n", rnd, E, tried, took, el()); if (el() > budget || e0-E < .0015*e0) break; }
  double sm = 0; int vis = 0; for (int p : cells) { if ((p%w) < w-1 && inside[p+1]) { F v = vh(lab[p], lab[p+1]); sm += v; vis += v > 3; } if (p+w < n && inside[p+w]) { F v = vv(lab[p], lab[p+w]); sm += v; vis += v > 3; } } stats[0] = sm; stats[1] = vis; stats[2] = total(); return E; }
extern "C" void strips(int K, int len, const uint8_t *a, uint8_t *out) { // how far apart two pictures' edge strips are, in quarters
  for (int i = 0; i < K; i++) for (int j = 0; j <= i; j++) { int s = 0; const uint8_t *p = a+(size_t)i*len, *q = a+(size_t)j*len; for (int k = 0; k < len; k++) s += abs((int)p[k]-(int)q[k]); float d = (float)s/len, v = d < .6f ? d*.5f : 7+min(d, 70.f)*.7f; out[(size_t)i*K+j] = out[(size_t)j*K+i] = (uint8_t)min(255.f, v*4+.999f); }
}
