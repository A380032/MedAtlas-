"""Test markazi — sessiya testlari bazasi.

Manba: tools/tm/<fan>/tN.txt (N — qo'llanmadagi amaliy mashg'ulot raqami). Format:

    # Savol matni
    @ p19_6            ← ixtiyoriy: rasm (data/img/<fan>/p19_6.webp)
    + to'g'ri javob
    - noto'g'ri javob
    = Izoh (javobdan keyin ko'rinadi)

To'g'ri javoblar soni → variantlar soni: 1→5, 2→4, 3→6, 4→8, 5→10.
Bir mavzuda ko'pi bilan 100 ta savol.

python3 tools/tm/build.py            → barcha fanlar: data/tests/<fan>-sessiya.json + data/tests/index.json
python3 tools/tm/build.py bkp        → faqat bitta fan (index baribir to'liq qayta yoziladi)
python3 tools/tm/build.py bkp --stat → mavzular bo'yicha batafsil statistika
python3 tools/tm/build.py --en       → inglizcha bazalar: tools/tm/en/<fan>/tN.txt → data/tests/<fan>-sessiya-en.json
                                        (savollar o'zbekcha tN.txt bilan bir xil tartibda; tekshiruv: tools/tm/en/check.py)
"""
import json, os, re, sys, glob, hashlib, random
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(ROOT))
NOPT = {1: 5, 2: 4, 3: 6, 4: 8, 5: 10}
MAXQ = 100
COURSE = {"bkp": "3", "ikp": "3", "frm": "3", "pan": "3", "pfz": "3",
          "fzl": "2", "bkm": "2", "mkb": "2", "ant": "1", "tkm": "1", "bio": "1"}
# Bank "sid"i ilovadagi katalog qisqartmasiga mos bo'lishi kerak (savol manbasi havolasi uchun)
SID_APP = {"fzl": "fiz"}


def norm(s):
    s = s.lower().replace("‘", "'").replace("’", "'").replace("ʻ", "'").replace("ʼ", "'")
    return re.sub(r"[^\w']+", " ", s).strip()


def parse(path):
    qs, cur, errs, pending = [], None, [], None
    for ln, raw in enumerate(open(path, encoding="utf8"), 1):
        l = raw.strip()
        if not l or l.startswith("//"):
            continue
        tag, body = l[0], l[1:].strip()
        if tag == "@" and (cur is None or cur["o"]):
            # «@» savoldan OLDIN yozilgan (oldingi savol variantlari tugagan) → keyingi savolga tegishli
            if pending: errs.append(f"{path}:{ln}: ketma-ket ikki «@»")
            pending = body
            continue
        if tag == "#":
            cur = {"q": body, "o": [], "c": [], "e": "", "img": pending, "ln": ln}
            pending = None
            qs.append(cur)
        elif cur is None:
            errs.append(f"{path}:{ln}: savoldan oldin matn")
        elif tag in "+-":
            if tag == "+": cur["c"].append(len(cur["o"]))
            cur["o"].append(body)
        elif tag == "=":
            cur["e"] = (cur["e"] + " " + body).strip()
        elif tag == "@":
            cur["img"] = body
        else:
            errs.append(f"{path}:{ln}: noma'lum qator «{l[:40]}»")
    if pending: errs.append(f"{path}: oxirida savolsiz «@ {pending}»")
    return qs, errs


EN = "--en" in sys.argv


def check(sid, n, qs, seen):
    errs = []
    if len(qs) > MAXQ: errs.append(f"t{n}: {len(qs)} savol > {MAXQ}")
    for i, q in enumerate(qs, 1):
        tag = f"t{n}#{i} (qator {q['ln']}) «{q['q'][:45]}»"
        k = len(q["c"])
        if k not in NOPT: errs.append(f"{tag}: to'g'ri javoblar {k}"); continue
        if len(q["o"]) != NOPT[k]: errs.append(f"{tag}: {k} to'g'ri → {NOPT[k]} variant kerak, bor {len(q['o'])}")
        if len({norm(o) for o in q["o"]}) != len(q["o"]): errs.append(f"{tag}: variantlar takrorlangan")
        if not q["e"]: errs.append(f"{tag}: izoh (=) yo'q")
        if q["img"] and not os.path.exists(os.path.join(REPO, f"data/img/{sid}/{q['img']}.webp")):
            errs.append(f"{tag}: rasm yo'q {q['img']}")
        for s in [q["q"], q["e"]] + q["o"]:
            if not EN and re.search(r"[A-Za-z]'[a-z]", s) or "`" in s: errs.append(f"{tag}: oddiy apostrof (‘ yoki ’ kerak): «{s[:50]}»")
            if "  " in s: errs.append(f"{tag}: ikki bo'sh joy")
        if any(len(o) > 220 for o in q["o"]): errs.append(f"{tag}: variant juda uzun")
        if re.search(r"\b(barchasi|hammasi|hech biri)\b" if not EN else r"\b(all|none|both) of (the above|these|them)\b|\ball the above\b", " ".join(q["o"]).lower()):
            errs.append(f"{tag}: «barchasi/hammasi/hech biri» varianti ishlatilmasin")
        key = str(q["img"]) + norm(q["q"]) + "|" + "|".join(sorted(norm(o) for o in q["o"]))
        if key in seen: errs.append(f"{tag}: savol takrorlangan ({seen[key]})")
        seen[key] = f"t{n}#{i}"
    return errs


def bias(qs):
    """To'g'ri javob eng uzun variant bo'lib qolish ulushi (tasodifiy kutilma bilan solishtirish uchun)."""
    r = defaultdict(lambda: [0, 0])
    for q in qs:
        k = len(q["c"])
        if k not in NOPT: continue
        L = [len(o) for o in q["o"]]
        m = max(L)
        if L.count(m) == 1:
            r[k][0] += L.index(m) in q["c"]
        r[k][1] += 1
    return r


def build(sid, stat=False):
    subj = json.load(open(os.path.join(REPO, f"data/{'en/' if EN else ''}subjects/{sid}.json")))
    topics = subj["topics"]
    files = sorted(glob.glob(os.path.join(ROOT, "en" if EN else "", sid, "t*.txt")), key=lambda p: int(re.findall(r"\d+", os.path.basename(p))[0]))
    allq, errs, seen, rows = [], [], {}, []
    tot_bias = defaultdict(lambda: [0, 0])
    for p in files:
        n = int(re.findall(r"\d+", os.path.basename(p))[0])
        qs, e = parse(p)
        errs += e + check(sid, n, qs, seen)
        b = bias(qs)
        for k, v in b.items(): tot_bias[k][0] += v[0]; tot_bias[k][1] += v[1]
        typ = Counter(len(q["c"]) for q in qs)
        rows.append(f"  t{n:<3}{len(qs):>4} savol | " + " ".join(f"{k}/{NOPT[k]}:{typ[k]}" for k in NOPT)
                    + f" | rasmli {sum(1 for q in qs if q['img'])}"
                    + " | eng uzun=to'g'ri: " + " ".join(f"{k}:{v[0]}/{v[1]}" for k, v in sorted(b.items())))
        tid = topics[n - 1]["id"]
        for q in qs:
            rnd = random.Random(int(hashlib.md5((sid + q["q"]).encode()).hexdigest()[:8], 16))
            idx = list(range(len(q["o"])))
            rnd.shuffle(idx)
            item = {"q": q["q"], "o": [q["o"][i] for i in idx], "c": sorted(idx.index(c) for c in q["c"]), "t": tid, "e": q["e"]}
            if q["img"]: item["img"] = f"data/img/{sid}/{q['img']}.webp"
            allq.append(item)
    if errs:
        print("\n".join(errs), file=sys.stderr)
        sys.exit(1)
    for i, q in enumerate(allq, 1):
        q["n"] = i
    used = {q["t"] for q in allq}
    sfx = "-en" if EN else ""
    bank = {"id": f"{sid}-sessiya{sfx}", "title": f"{subj.get('title') or subj.get('name') or sid.upper()} — {'session tests' if EN else 'sessiya testlari'}",
            "sid": SID_APP.get(sid, sid), "topics": [{"id": t["id"], "no": t["no"], "title": t["title"]} for t in topics if t["id"] in used],
            "questions": [{k: q[k] for k in ("n", "q", "o", "c", "t", "e", "img") if k in q} for q in allq]}
    json.dump(bank, open(os.path.join(REPO, f"data/tests/{sid}-sessiya{sfx}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    tb = " ".join(f"{k}/{NOPT[k]}: {v[0]}/{v[1]} ({100*v[0]//max(v[1],1)}%, tasodif {100*k//NOPT[k]}%)" for k, v in sorted(tot_bias.items()))
    for k, v in sorted(tot_bias.items()):
        if v[1] >= 10 and abs(v[0] / v[1] - k / NOPT[k]) > 0.15:
            print(f"  OGOHLANTIRISH {k}/{NOPT[k]}: eng uzun variant to'g'ri bo'lish ulushi tasodifdan juda uzoq — longest.py bilan tekshiring", file=sys.stderr)
    print(f"{sid}: {len(files)} mavzu, {len(allq)} savol, rasmli {sum(1 for q in allq if 'img' in q)}\n  eng uzun variant to'g'ri: {tb}")
    if stat: print("\n".join(rows))
    return bank


def write_index():
    idx = []
    for p in sorted(glob.glob(os.path.join(REPO, "data/tests/*-sessiya.json")) + glob.glob(os.path.join(REPO, "data/tests/*-sessiya-en.json"))):
        b = json.load(open(p))
        idx.append({"id": b["id"], "title": b["title"], "sid": b["sid"], "count": len(b["questions"]),
                    "course": COURSE.get(b["id"].split("-sessiya", 1)[0], ""), "lang": "en" if b["id"].endswith("-en") else "uz"})
    idx.sort(key=lambda e: (-int(e["course"] or 0), e["id"]))
    json.dump(idx, open(os.path.join(REPO, "data/tests/index.json"), "w"), ensure_ascii=False, indent=1)
    print("index:", ", ".join(f"{e['id']}={e['count']}" for e in idx))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    base = os.path.join(ROOT, "en") if EN else ROOT
    sids = args or sorted(d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)) and glob.glob(os.path.join(base, d, "t*.txt")))
    for s in sids:
        build(s, "--stat" in sys.argv)
    write_index()
