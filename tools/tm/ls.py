"""Mavzu savollari ro'yxati: python3 tools/tm/ls.py bkp 2"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import parse, ROOT
qs, _ = parse(os.path.join(ROOT, sys.argv[1], f"t{sys.argv[2]}.txt"))
from collections import Counter
print(Counter(len(q["c"]) for q in qs), len(qs))
for i, q in enumerate(qs, 1):
    L = [len(o) for o in q["o"]]; m = max(L)
    lc = "L" if L.count(m) == 1 and L.index(m) in q["c"] else " "
    print(f"{i:>3} {len(q['c'])}{lc} {q['q'][:66]}")
