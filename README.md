# OEIS A288583 — Exact Modular Weak Sidon Bounds

Author: **Md Mushfiqur Rahim** (ORCID: `0009-0003-1021-685X`)

## Verified Results
1. **`A288583(10) = 76` (Exact Value Proven):**
   - `j = 75`: **UNSAT** (proven in `462.392 s` using OR-Tools CP-SAT, 12 workers).
   - `j = 76 .. 115`: **ALL SAT** (explicit witnesses in `n10_results.json`; non-modular embedding handles all `j >= 116`).
2. **`82 <= A288583(11) <= 96` (In Progress):**
   - `j = 76, 77, 79, 80, 81`: **UNSAT** via GitHub Actions.
   - `j = 96 .. 145`: **ALL SAT** (explicit witnesses in `n11_results.json`).

## Independent Verification
```bash
python verify_a288583.py
```
