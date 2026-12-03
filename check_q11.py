"""Exact rational-arithmetic checks for the paper.

Checks 1-5 concern the dyadic example X = {0} u {2^-j : j >= 0}; check 6 the sparse sequence U:
1. e_X(A) = r/2, where r is the largest dyadic with r/2 <= A (brute force over contiguous runs of a truncation).
2. For queries q in X, the targets r and r/2 admit a common legal reply.
3. Pure multiplicative noise: at most 1 + floor(2 log2 M) dyadics in [w/M, M w].
4. Positive additive noise, origin reply w > 2 delta: at most 1 + floor(log2(2M^2+M)) dyadics in [(w-delta)/M, M w + delta].
5. The reply 1/M is legal at every distance in [2^-k, 1] when k = floor(2 log2 M).
6. Sparse sequence u_j = 2^(-2^j): d_j strictly decreasing, d_j >= u_{j+1}, and e_U(A) = d_k (k first index with d_k <= A).
7. Proposition 1.8: the tree of its proof in Y = {0} u {1/n}.
8. Proposition 1.9: the counts L and k' in the strategy on Z.
9. Proposition 8.1: the ultrametric space E.

With --neg, a negative control tightens the profile, the counting bounds, the upper bound of eq. (2), the leaf size
and the number of points the responder keeps; it must report failures. The other checks have no control.
Exit code 0 when no check fails, 1 otherwise.
"""
import sys
from fractions import Fraction as F

N = 60
X = sorted([F(0)] + [F(1, 2**j) for j in range(N + 1)])
NEG = "--neg" in sys.argv
fails = 0


def floor_log2(x):
    """floor(log2 x) for a positive Fraction, exactly."""
    k = x.numerator.bit_length() - x.denominator.bit_length()
    while F(2) ** k > x:
        k -= 1
    while F(2) ** (k + 1) <= x:
        k += 1
    return k


def e_profile(pts, A):
    best = F(0)
    n = len(pts)
    for i in range(n):
        for j in range(i, n):
            if pts[j] - pts[i] > A:
                break
            S = pts[i:j + 1]
            rad = min(max(abs(c - y) for y in (S[0], S[-1])) for c in pts)
            best = max(best, rad)
    return best


def legal(w, d, M, delta):
    return w >= 0 and w <= M * d + delta and d <= M * w + delta


# 1. profile, A on and around every dyadic boundary
c1 = 0
for j in range(0, 12):
    for A in (F(1, 2**(j + 1)), F(1, 2**(j + 1)) * F(999, 1000), F(1, 2**(j + 1)) * F(1001, 1000), F(3, 2**(j + 3))):
        r = max(x for x in X if x > 0 and x / 2 <= A) if any(x > 0 and x / 2 <= A for x in X) else None
        if r is None:
            continue
        got = e_profile(X, A)
        c1 += 1
        if got != (r if NEG else r / 2):
            fails += 1
            print("FAIL profile", A, got, r / 2)

# 2. common reply for {r, r/2}
c2 = 0
for M in (F(1), F(11, 10), F(3, 2), F(2), F(4)):
    for delta in (F(1, 7), F(1, 33), F(1, 1000)):
        A = (M + 1) * delta
        r = max(x for x in X if x > 0 and x / 2 <= A)
        for q in X:
            a, b = abs(q - r), abs(q - r / 2)
            m, D = min(a, b), max(a, b)
            lo, hi = max(F(0), (D - delta) / M), M * m + delta
            c2 += 1
            if not (lo <= hi and legal(lo, a, M, delta) and legal(lo, b, M, delta)):
                fails += 1
                print("FAIL common reply", M, delta, q)

# 3 and 4. dyadic counts, with replies on and near the interval boundaries
dy = [F(1, 2**j) for j in range(N + 1)]
c3 = c4 = 0
for M in (F(1), F(11, 10), F(3, 2), F(2), F(5, 2), F(4), F(7)):
    b3 = 1 + floor_log2(M * M) - (1 if NEG else 0)
    b4 = 1 + floor_log2(2 * M * M + M) - (1 if NEG else 0)
    ws = set()
    for x in dy[:30]:
        for t in (M * x, x / M, M * x * F(1001, 1000), x / M * F(999, 1000), x):
            ws.add(t)
    for w in ws:
        n3 = sum(1 for x in dy if w / M <= x <= M * w)
        c3 += 1
        if n3 > b3:
            fails += 1
            print("FAIL count3", M, w, n3, b3)
    delta = F(1, 2**12)
    for x in dy[:30]:
        for w in (x, 2 * delta * F(1001, 1000), M * x + delta, (x - delta) * M if x > delta else x, x * 3):
            if w <= 2 * delta:
                continue
            n4 = sum(1 for y in dy if (w - delta) / M <= y <= M * w + delta)
            c4 += 1
            if n4 > b4:
                fails += 1
                print("FAIL count4", M, w, n4, b4)

# 5. reply 1/M legal on [2^-k, 1]
c5 = 0
for M in (F(2), F(3), F(4), F(10), F(33)):
    k = floor_log2(M * M)
    for d in (F(1, 2**k), F(1), F(1, 2**(k - 1)) if k >= 1 else F(1)):
        c5 += 1
        if not legal(1 / M, d, M, F(0)):
            fails += 1
            print("FAIL reply 1/M", M, d)

# 6. sparse sequence
U = [F(1, 2**(2**j)) for j in range(7)]
d = [U[j] - U[j + 1] for j in range(6)]
c6 = 0
for j in range(5):
    c6 += 1
    if not (d[j] > d[j + 1] and d[j] >= U[j + 1]):
        fails += 1
        print("FAIL sparse", j)
Upts = sorted([F(0)] + U)
for A in (d[0], d[1] * F(3, 2), d[2], d[3] * F(1001, 1000)):
    k = min(j for j in range(6) if d[j] <= A)
    c6 += 1
    if e_profile(Upts, A) != d[k]:
        fails += 1
        print("FAIL sparse profile", A, e_profile(Upts, A), d[k])

# 7. Proposition 1.8: the M-tree in Y = {0} u {1/n}. For each M and T, build the tree of the proof and check
#    eq. (2) for every pair, and for every node: children inside the parent, every point of a child within rho_v of
#    its centre, rho_v < s_v/4, (s_v/2+rho_v)/(s_v/2-rho_v) < M^2; every leaf has two points.
c7 = 0
for M in (F(11, 10), F(3, 2), F(2)):
    K = 3
    while True:
        beta = F(2, K - 1)
        if beta < F(1, 4) and (F(1, 2) + beta) / (F(1, 2) - beta) < M * M:
            break
        K += 1
    for T in (1, 2, 3):
        Nn = K ** T
        c = 3 * Nn
        h = F(1, c * c)
        y = [F(1, c + i) for i in range(Nn + 1)]
        step = max(1, Nn // 60)  # eq. (2) on a sample of pairs
        for i in range(0, Nn + 1, step):
            for i2 in range(i + 1, Nn + 1, step):
                dd = y[i] - y[i2]
                c7 += 1
                lo = (i2 - i) * h / 2
                hi = (i2 - i) * h
                if NEG:
                    hi = lo  # the negative control drops the factor 2
                if not (lo <= dd <= hi):
                    fails += 1
                    if fails < 5:
                        print("FAIL eq2", M, T, i, i2)
        m = {"": 0}
        for depth in range(T):
            for v in [w for w in m if len(w) == depth]:
                n = T - depth
                m[v + "0"] = m[v]
                m[v + "1"] = m[v] + K ** n - K ** (n - 1)
        for v in m:
            n = T - len(v)
            lo_i, hi_i = m[v], m[v] + K ** n
            c7 += 1
            if not (0 <= lo_i and hi_i <= Nn):
                fails += 1
                print("FAIL range", M, T, v)
            if len(v) == T:
                c7 += 1
                if hi_i - lo_i + 1 < (3 if NEG else 2):
                    fails += 1
                    if fails < 5:
                        print("FAIL leaf", M, T, v)
                continue
            rho = K ** (n - 1) * h
            a = {b: y[m[v + b]] for b in "01"}
            s = abs(a["0"] - a["1"])
            for b in "01":
                clo, chi = m[v + b], m[v + b] + K ** (n - 1)
                c7 += 1
                if not (lo_i <= clo and chi <= hi_i):
                    fails += 1
                    print("FAIL nest", M, T, v, b)
                c7 += 1
                if max(abs(y[i] - a[b]) for i in range(clo, chi + 1)) > rho:
                    fails += 1
                    print("FAIL radius", M, T, v, b)
            c7 += 1
            if not (rho < s / 4 and (s / 2 + rho) / (s / 2 - rho) < M * M):
                fails += 1
                print("FAIL tree cond", M, T, v)

# 8. Proposition 1.9: the counts in the strategy on Z. For a hidden point z and a legal answer w at 0, at most L
#    clusters meet [w/M, M w]; for a legal answer w_i at a centre c_i != z, at most k' points c_i(1+2^-j) of C_i
#    have distance in [w_i/M, M w_i]; and z itself always survives both filters.
c8 = 0
I, Jm = 18, 18
for M in (F(1), F(11, 10), F(3, 2), F(2), F(3)):
    L = 1 + floor_log2(F(5, 4) * M * M) - (1 if NEG else 0)
    kp = 1 + floor_log2(M * M) - (1 if NEG else 0)
    cent = [F(1, 2**i) for i in range(I)]
    clus = [[ci] + [ci * (1 + F(1, 2**j)) for j in range(2, Jm)] for ci in cent]
    for i0 in range(0, I - 4, 3):
        for z in clus[i0][::4]:
            for w in {z / M, M * z, z}:
                cand = [i for i in range(I) if cent[i] <= M * w and F(5, 4) * cent[i] >= w / M]
                c8 += 1
                if len(cand) > L or i0 not in cand:
                    fails += 1
                    if fails < 5:
                        print("FAIL clusters", M, z, w, len(cand), L)
                if z == cent[i0]:
                    continue
                dz = z - cent[i0]
                for wi in {dz / M, M * dz, dz}:
                    feas = [y for y in clus[i0][1:] if wi / M <= y - cent[i0] <= M * wi]
                    c8 += 1
                    if len(feas) > kp or z not in feas:
                        fails += 1
                        if fails < 5:
                            print("FAIL in-cluster", M, z, wi, len(feas), kp)

# 9. Proposition 8.1: the ultrametric space E, truncated at level 12. Check the ultrametric inequality, and that for
#    S = level T+2 every query point q has an answer (exact for delta = 0, any M >= 1) legal for every point of S
#    except at most q itself, so at least two points of S survive T queries.
c9 = 0
NE = 12
pts = [(0, None)] + [(n, i) for n in range(1, NE + 1) for i in range(n)]


def iota(p):
    return 10**9 if p[0] == 0 else p[0]


def dE(p, q):
    return F(0) if p == q else F(1, 2 ** min(iota(p), iota(q)))


for a in pts:
    for b in pts:
        for c in pts[::3]:
            if len({a, b, c}) == 3:
                c9 += 1
                if dE(a, c) > max(dE(a, b), dE(b, c)):
                    fails += 1
                    print("FAIL ultrametric", a, b, c)
for T in range(0, NE - 1):
    S = [(T + 2, i) for i in range(T + 2)]
    for q in pts:
        others = [y for y in S if y != q]
        w = min(dE(q, y) for y in others)
        kept = [y for y in others if dE(q, y) == w]
        c9 += 1
        need = len(S) if NEG else len(S) - 1
        if len(kept) < need:
            fails += 1
            if fails < 5:
                print("FAIL E responder", T, q, len(kept))

print(f"profile {c1}, common-reply {c2}, count3 {c3}, count4 {c4}, reply1/M {c5}, sparse {c6}, "
      f"harmonic-tree {c7}, Z-counts {c8}, E-space {c9}; failures {fails}")
sys.exit(1 if fails else 0)
