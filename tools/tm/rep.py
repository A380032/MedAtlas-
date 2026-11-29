"""Matnni almashtirish: python3 tools/tm/rep.py bkp 2 /tmp/r.txt  (fayl: eski\\n=>\\nyangi\\n---\\n...)"""
import sys, os
ROOT = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(ROOT, sys.argv[1], f"t{sys.argv[2]}.txt")
t = open(p, encoding="utf8").read()
pairs = [b.split("\n=>\n") for b in open(sys.argv[3], encoding="utf8").read().strip("\n").split("\n---\n")]
for a, b in pairs:
    a, b = a.strip("\n"), b.strip("\n")
    n = t.count(a)
    if n != 1: print("XATO", n, a[:60]); continue
    t = t.replace(a, b)
open(p, "w", encoding="utf8").write(t)
print("almashtirildi", len(pairs))
