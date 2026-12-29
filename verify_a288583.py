"""Independent verifier for OEIS A288583(10) = 76 witnesses and A288583(11) <= 96 witnesses."""
import json
import os


def verify_weak_sidon_zp(wit, n: int, j: int) -> bool:
    if wit is None or len(wit) != n or len(set(wit)) != n:
        return False
    if any(x < 0 or x >= j for x in wit):
        return False
    sums = set()
    for a in range(n):
        for b in range(a + 1, n):
            s = (wit[a] + wit[b]) % j
            if s in sums:
                return False
            sums.add(s)
    return True


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    n10 = json.load(open(os.path.join(base, "n10_results.json"), encoding="utf-8"))
    ok10 = 0
    for j in range(76, 116):
        w = n10[str(j)]["witness"]
        assert verify_weak_sidon_zp(w, 10, j), f"Failed n=10 j={j}"
        ok10 += 1
    n11 = json.load(open(os.path.join(base, "n11_results.json"), encoding="utf-8"))
    ok11 = 0
    for j in range(96, 146):
        w = n11[str(j)]["witness"]
        assert verify_weak_sidon_zp(w, 11, j), f"Failed n=11 j={j}"
        ok11 += 1
    print(f"VERIFIED: n=10 (j=76..115: {ok10}/40 PASS), n=11 (j=96..145: {ok11}/50 PASS)")
