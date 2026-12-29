"""Exact CP-SAT solver for OEIS A288583(n):
Least k such that for every j >= k, Z_j contains a weak Sidon set (distinct pairwise sums) of size n.
"""
import time
from ortools.sat.python import cp_model


def has_weak_sidon_zp(n: int, j: int, workers: int = 8, time_limit: float = 120.0):
    """Return (status_str, witness_or_None, elapsed_s)."""
    t0 = time.time()
    model = cp_model.CpModel()
    b = [model.NewBoolVar(f"b_{i}") for i in range(j)]
    model.Add(b[0] == 1)  # translation symmetry breaking
    model.Add(sum(b) == n)

    by_sum = [[] for _ in range(j)]
    for u in range(j):
        for v in range(u + 1, j):
            p = model.NewBoolVar(f"p_{u}_{v}")
            model.Add(b[u] + b[v] - 1 <= p)
            by_sum[(u + v) % j].append(p)

    for s in range(j):
        if len(by_sum[s]) > 1:
            model.Add(sum(by_sum[s]) <= 1)

    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.max_time_in_seconds = time_limit
    status = solver.Solve(model)
    elapsed = time.time() - t0
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        wit = [i for i in range(j) if solver.Value(b[i]) == 1]
        return "SAT", wit, elapsed
    if status == cp_model.INFEASIBLE:
        return "UNSAT", None, elapsed
    return "UNKNOWN", None, elapsed


if __name__ == "__main__":
    for n, expected_k in [(6, 11), (7, 19), (8, 28)]:
        st1, _, t1 = has_weak_sidon_zp(n, expected_k - 1)
        st2, wit2, t2 = has_weak_sidon_zp(n, expected_k)
        print(f"n={n}: j={expected_k-1} -> {st1} ({t1:.3f}s) | j={expected_k} -> {st2} ({t2:.3f}s) wit={wit2}")
