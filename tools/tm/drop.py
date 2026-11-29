"""Savollarni tartib raqami bo'yicha o'chiradi: python3 tools/tm/drop.py bkp 2 3 7 15"""
import sys, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(ROOT, sys.argv[1], f"t{sys.argv[2]}.txt")
drop = {int(x) for x in sys.argv[3:]}
lines = open(p, encoding="utf8").read().split("\n")
out, k, skip = [], 0, False
for l in lines:
    if l.startswith("#"):
        k += 1; skip = k in drop
    elif l.startswith("//"):
        skip = False
    if not skip: out.append(l)
open(p, "w", encoding="utf8").write(re.sub(r"\n{3,}", "\n\n", "\n".join(out)))
print("o'chirildi", len(drop))
