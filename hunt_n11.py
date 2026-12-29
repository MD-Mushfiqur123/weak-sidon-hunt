"""Resumable 1-hour CP-SAT hunt for OEIS A288583(11).
Saves progress after every single j to n11_results.json so zero progress is ever lost.
"""
import json
import os
import time
from solve_a288583 import has_weak_sidon_zp

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "n11_results.json")
MAX_WALL_SEC = 3600.0  # 1 hour budget
PER_J_TIMEOUT = 120.0
WORKERS = 12

if os.path.exists(OUT):
    res = json.load(open(OUT, encoding="utf-8"))
else:
    res = {}

t_start = time.time()
for j in range(76, 146):
    key = str(j)
    if key in res and res[key]["status"] in ("SAT", "UNSAT"):
        continue
    if time.time() - t_start >= MAX_WALL_SEC:
        print(f"Reached 1h wall budget at j={j}. Stopping cleanly.", flush=True)
        break
    st, wit, dt = has_weak_sidon_zp(11, j, workers=WORKERS, time_limit=PER_J_TIMEOUT)
    res[key] = {"status": st, "time": round(dt, 3), "witness": wit}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2)
    print(f"n=11 j={j}: {st} ({dt:.3f}s) [elapsed={time.time()-t_start:.0f}s]", flush=True)
