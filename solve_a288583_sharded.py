"""Sharded exact CP-SAT solver for OEIS A288583(n) using minimum circular gap
and second-gap interval partitioning.

Theorem (Exhaustive Partition):
Any n-element subset A of Z_j has minimum circular gap g in [1, floor(j / n)].
By translation, WLOG 0 in A and g in A, and no two distinct elements of A
have circular distance < g. Let x_2 be the smallest element of A strictly
greater than g (so 2g <= x_2 <= j - (n - 2)g). Partitioning x_2 into
disjoint intervals [L, R] covers every valid weak Sidon set of size n in Z_j.
"""
import argparse
import json
import time
from ortools.sat.python import cp_model


def solve_shard(n: int, j: int, g: int, x2_min: int | None = None, x2_max: int | None = None,
                workers: int = 4, time_limit: float = 20400.0):
    t0 = time.time()
    m = cp_model.CpModel()
    b = [m.NewBoolVar(f"b_{i}") for i in range(j)]
    m.Add(b[0] == 1)
    m.Add(b[g] == 1)
    m.Add(sum(b) == n)

    # Minimum circular gap >= g
    for i in range(j):
        for d in range(1, g):
            m.Add(b[i] + b[(i + d) % j] <= 1)

    # Optional x_2 = min(A \ {0, g}) in [x2_min, x2_max]
    if x2_min is not None:
        for i in range(g + 1, min(x2_min, j)):
            m.Add(b[i] == 0)
    if x2_max is not None and x2_min is not None:
        hi = min(x2_max, j - 1)
        lo = max(x2_min, g + 1)
        if lo <= hi:
            m.Add(sum(b[lo:hi + 1]) >= 1)
        else:
            return "UNSAT", None, time.time() - t0

    # Distinct pairwise sums mod j
    by_sum = [[] for _ in range(j)]
    for u in range(j):
        for v in range(u + 1, j):
            p = m.NewBoolVar(f"p_{u}_{v}")
            m.Add(b[u] + b[v] - 1 <= p)
            by_sum[(u + v) % j].append(p)

    for s in range(j):
        if len(by_sum[s]) > 1:
            m.Add(sum(by_sum[s]) <= 1)

    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.max_time_in_seconds = time_limit
    st = solver.Solve(model := m)
    dt = time.time() - t0
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        wit = [i for i in range(j) if solver.Value(b[i]) == 1]
        return "SAT", wit, dt
    if st == cp_model.INFEASIBLE:
        return "UNSAT", None, dt
    return "UNKNOWN", None, dt


def verify_weak_sidon(n: int, j: int, wit: list[int]) -> bool:
    if len(wit) != n or len(set(wit)) != n or any(x < 0 or x >= j for x in wit):
        return False
    sums = set()
    for i in range(n):
        for k in range(i + 1, n):
            s = (wit[i] + wit[k]) % j
            if s in sums:
                return False
            sums.add(s)
    return True


def run_shard_spec(n: int, j: int, spec: str, workers: int = 4, time_limit: float = 20400.0):
    t0 = time.time()
    if spec == "g3plus":
        max_g = j // n
        sub = []
        for g in range(3, max_g + 1):
            st, wit, dt = solve_shard(n, j, g, workers=workers, time_limit=max(1.0, time_limit - (time.time() - t0)))
            sub.append({"g": g, "status": st, "time": round(dt, 3), "witness": wit})
            if st == "SAT":
                assert verify_weak_sidon(n, j, wit)
                return {"n": n, "j": j, "spec": spec, "status": "SAT", "time": round(time.time() - t0, 3), "witness": wit, "sub": sub}
            if st == "UNKNOWN":
                return {"n": n, "j": j, "spec": spec, "status": "UNKNOWN", "time": round(time.time() - t0, 3), "witness": None, "sub": sub}
        return {"n": n, "j": j, "spec": spec, "status": "UNSAT", "time": round(time.time() - t0, 3), "witness": None, "sub": sub}

    # Format: g1_2_3, g1_4_6, g1_7_11, g1_12_inf, g2_4_6, g2_7_11, g2_12_inf
    parts = spec.split("_")
    g = int(parts[0][1:])
    lo = int(parts[1])
    hi = None if parts[2] == "inf" else int(parts[2])
    st, wit, dt = solve_shard(n, j, g, x2_min=lo, x2_max=hi, workers=workers, time_limit=time_limit)
    if st == "SAT":
        assert verify_weak_sidon(n, j, wit)
    return {"n": n, "j": j, "spec": spec, "g": g, "x2_min": lo, "x2_max": hi, "status": st, "time": round(dt, 3), "witness": wit}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--j", type=int, required=True)
    ap.add_argument("--spec", type=str, required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--time-limit", type=float, default=20400.0)
    ap.add_argument("--out", type=str, default="")
    args = ap.parse_args()
    res = run_shard_spec(args.n, args.j, args.spec, workers=args.workers, time_limit=args.time_limit)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2)
    print(json.dumps(res))
