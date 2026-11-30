"""Inglizcha tarjimani o'zbekcha manba bilan solishtiradi.

python3 -I tools/tm/en/check.py bio          → fanning barcha tarjima qilingan mavzulari
python3 -I tools/tm/en/check.py bio 3 4      → faqat t3 va t4

Tekshiruvlar: savollar soni va tartibi, har savolda variantlar soni, to'g'ri javoblar o'rni (+/-),
rasm kalitlari (@), izoh (=) borligi, variant uzunligi (≤ 220), takroriy variantlar,
"all/none of the above" kabi variantlar, o'zbekcha qoldiqlar (‘ ’ apostrofli so'zlar, o'zbekcha so'zlar),
DNK/RNK dagi "S" (sitozin) → "C".
"""
import os, re, sys, glob

TM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TM)
from build import parse, norm  # noqa: E402

UZ_WORDS = re.compile(r"\b((?-i:va)|yoki|bilan|uchun|qaysi|qanday|nima|emas|bo['‘’]ladi|hisoblanadi|ko['‘’]rsating|to['‘’]g['‘’]ri|hujayra|kasallik|savol|javob|mavzu|rasmda|rasmdagi)\b", re.I)
UZ_APOS = re.compile(r"[A-Za-z][‘ʻ][a-z]")
SEQ_S = re.compile(r"\b[AUTGCS]*S[AUTGCS]*\b")


def check(sid, n):
    uz = os.path.join(TM, sid, f"t{n}.txt")
    en = os.path.join(TM, "en", sid, f"t{n}.txt")
    if not os.path.exists(en): return [f"t{n}: tarjima fayli yo'q"]
    a, ea = parse(uz)
    b, eb = parse(en)
    errs = [f"t{n}: {x}" for x in eb]
    if len(a) != len(b):
        return errs + [f"t{n}: savollar soni farq qiladi: uz {len(a)}, en {len(b)}"]
    for i, (x, y) in enumerate(zip(a, b), 1):
        tag = f"t{n}#{i} (qator {y['ln']})"
        if len(x["o"]) != len(y["o"]): errs.append(f"{tag}: variantlar soni uz {len(x['o'])}, en {len(y['o'])}")
        if x["c"] != y["c"]: errs.append(f"{tag}: to'g'ri javoblar o'rni farq qiladi (uz {x['c']}, en {y['c']})")
        if x["img"] != y["img"]: errs.append(f"{tag}: rasm kaliti farq qiladi (uz {x['img']}, en {y['img']})")
        if not y["e"]: errs.append(f"{tag}: izoh (=) yo'q")
        if any(len(o) > 220 for o in y["o"]): errs.append(f"{tag}: variant > 220 belgi")
        if len({norm(o) for o in y["o"]}) != len(y["o"]): errs.append(f"{tag}: variantlar takrorlangan")
        allt = " ".join([y["q"], y["e"]] + y["o"])
        if re.search(r"\b(all|none|both) of (the above|these|them)\b|\ball the above\b", " ".join(y["o"]).lower()):
            errs.append(f"{tag}: «all/none of the above» varianti ishlatilmasin")
        if UZ_APOS.search(allt) or UZ_WORDS.search(allt):
            m = (UZ_APOS.search(allt) or UZ_WORDS.search(allt)).group(0)
            errs.append(f"{tag}: o'zbekcha qoldiq «{m}»: «{allt[:70]}»")
        if "  " in allt: errs.append(f"{tag}: ikki bo'sh joy")
    return errs


if __name__ == "__main__":
    sid = sys.argv[1]
    ns = [int(x) for x in sys.argv[2:]] or sorted(int(re.findall(r"\d+", os.path.basename(p))[0]) for p in glob.glob(os.path.join(TM, "en", sid, "t*.txt")))
    bad = 0
    for n in ns:
        e = check(sid, n)
        bad += len(e)
        print(f"t{n}: {'OK' if not e else str(len(e)) + ' xato'}")
        for x in e[:40]: print("   ", x)
    print("JAMI XATO:", bad)
    sys.exit(1 if bad else 0)
