"""Eng uzun varianti to'g'ri bo'lib qolgan savollarni ko'rsatadi: python3 tools/tm/longest.py bkp 1"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import parse, ROOT
sid, n = sys.argv[1], sys.argv[2]
qs, _ = parse(os.path.join(ROOT, sid, f"t{n}.txt"))
for q in qs:
    L = [len(o) for o in q["o"]]; m = max(L)
    if L.count(m) == 1 and L.index(m) in q["c"]:
        w = max(l for i, l in enumerate(L) if i not in q["c"])
        print(f"[{len(q['c'])}] qator {q['ln']}: {q['q'][:70]}  | to'g'ri {m} > xato {w}")
        for i, o in enumerate(q["o"]): print("     ", "+" if i in q["c"] else "-", len(o), o)
