#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
// The reference em in scaled TeX points.
#ifndef INTRECCIO_EM_SP
#define INTRECCIO_EM_SP 655360
#endif
constexpr double em = INTRECCIO_EM_SP;
struct P {
  double x, y;
  P operator-(P b) const { return {x - b.x, y - b.y}; }
  P operator+(P b) const { return {x + b.x, y + b.y}; }
  P operator*(double t) const { return {x * t, y * t}; }
  double sq() const { return x * x + y * y; }
  double dot(P v) const { return x * v.x + y * v.y; }
};
struct E {
  P a, b, r;
  double len;
  double x1, y1, x2, y2;
  E(P p, P q)
      : a(p), b(q), r(q - p), len(r.sq()), x1(min(p.x, q.x)), y1(min(p.y, q.y)),
        x2(max(p.x, q.x)), y2(max(p.y, q.y)) {}
  double d(P p) const {
    P g = p - a;
    double t = g.dot(r);
    if (t <= 0)
      return g.sq();
    if (t >= len)
      return (p - b).sq();
    return max(0., g.sq() - t * t / len);
  }
};
struct Glyph {
  vector<E> edges;
  double L = 1e6, R = -1e6, T = -1e6, B = 1e6;
  void add(P a, P b) {
    if ((a - b).sq() < 1e-12)
      return;
    edges.emplace_back(a, b);
    L = min(L, min(a.x, b.x));
    R = max(R, max(a.x, b.x));
    T = max(T, max(a.y, b.y));
    B = min(B, min(a.y, b.y));
  }
  void curve(P a, P b, P c, P d) {
    E chord(a, d);
    if (chord.len > 1e-8 && max(chord.d(b), chord.d(c)) < .0025) {
      add(a, d);
      return;
    }
    if (chord.len < 1e-8 && max((a - b).sq(), (a - c).sq()) < .0025) {
      add(a, d);
      return;
    }
    P l = (a + b) * .5, r = (c + d) * .5, m = (b + c) * .5, h = (l + m) * .5,
      g = (r + m) * .5, v = (h + g) * .5;
    curve(a, l, h, v);
    curve(v, g, r, d);
  }
};
double wedge(P a, P b) { return a.x * b.y - b.x * a.y; }
struct Letter {
  int gid, size;
  P pos;
};
vector<Glyph> G(9000);
double closest(Letter left, Letter right, double shift = 0,
               double maxdist = 110) {
  const Glyph &A = G[left.gid], &B = G[right.gid];
  P p = right.pos - left.pos;
  p.x += shift;
  double s = left.size / em, t = right.size / em;
  double radius = maxdist, u = radius * radius;
  double L = p.x + t * B.L, R = p.x + t * B.R, T = p.y + t * B.T,
         D = p.y + t * B.B;
  if (s * A.R + radius < L || s * A.L - radius > R || s * A.T + radius < D ||
      s * A.B - radius > T)
    return radius;
  for (auto &i : A.edges) {
    if (s * i.x2 + radius < L || s * i.x1 - radius > R ||
        s * i.y2 + radius < D || s * i.y1 - radius > T)
      continue;
    E a(i.a * s, i.b * s);
    for (auto &j : B.edges) {
      if (a.x2 + radius < p.x + t * j.x1 || a.x1 - radius > p.x + t * j.x2 ||
          a.y2 + radius < p.y + t * j.y1 || a.y1 - radius > p.y + t * j.y2)
        continue;
      E b(p + j.a * t, p + j.b * t);
      P v = b.a - a.a;
      double k = wedge(a.r, b.r);
      if (k != 0) {
        double f = wedge(v, b.r) / k, g = wedge(v, a.r) / k;
        if (f >= 0 && f <= 1 && g >= 0 && g <= 1)
          return 0;
      }
      double r = min(min(a.d(b.a), a.d(b.b)), min(b.d(a.a), b.d(a.b)));
      if (r < u) {
        u = r;
        radius = sqrt(r);
      }
    }
  }
  return radius;
}
int main(int argc, char **argv) {
  ifstream path(argv[1]);
  string row;
  while (getline(path, row)) {
    stringstream ss(row);
    int j;
    ss >> j;
    Glyph &g = G[j];
    char op;
    P pen{}, start{}, a, b, c;
    while (ss >> op) {
      if (op == 'M') {
        ss >> start.x >> start.y;
        pen = start;
      } else if (op == 'L') {
        ss >> a.x >> a.y;
        g.add(pen, a);
        pen = a;
      } else if (op == 'C') {
        ss >> a.x >> a.y >> b.x >> b.y >> c.x >> c.y;
        g.curve(pen, a, b, c);
        pen = c;
      } else if (op == 'Z') {
        g.add(pen, start);
        pen = start;
      }
    }
  }
  printf("caseid,i,j,leftgid,rightgid,size1,size2,dx,dy,gap,needed\n");
  while (getline(cin, row)) {
    replace(row.begin(), row.end(), ',', ' ');
    istringstream in(row);
    int id, w;
    in >> id >> w;
    vector<Letter> v;
    Letter l;
    while (in >> l.gid >> l.size >> l.pos.x >> l.pos.y) {
      l.pos = l.pos * (1000. / em);
      v.push_back(l);
    }
    for (int i = 0; i < (int)v.size(); i++)
      for (int j = i + 1; j < (int)v.size(); j++) {
        auto a = v[i], b = v[j];
        double g = closest(a, b), shift = 0;
        double threshold = min(a.size, b.size) * (.000059 * 655360.0 / em);
        if (g < threshold) {
          double lo = 0, hi = 300.;
          if (a.pos.x > b.pos.x)
            swap(a, b);
          for (int k = 0; k < 12; k++) {
            double mid = (lo + hi) / 2;
            if (closest(a, b, mid, threshold + 1) < threshold)
              lo = mid;
            else
              hi = mid;
          }
          shift = hi;
        }
        a = v[i];
        b = v[j];
        printf("%d,%d,%d,%d,%d,%d,%d,%.3f,%.3f,%.3f,%.3f\n", id, i, j, a.gid,
               b.gid, a.size, b.size, b.pos.x - a.pos.x, b.pos.y - a.pos.y, g,
               shift);
      }
  }
}
