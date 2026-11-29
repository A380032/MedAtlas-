"""Qo'llanma mavzusini oddiy matnga chiqaradi (Test markazi savollarini yozish uchun manba).
python3 tools/tm/dump.py bkp 1  → mavzu matni, rasmlar ro'yxati (kalit + izoh) bilan"""
import json, sys, os, re

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def blk(b, out):
    ty = b.get("type")
    if ty in ("p", "h", "sub"):
        out.append(("### " if ty in ("h", "sub") else "") + b.get("text", ""))
    elif ty == "list":
        for i in b.get("items", []):
            out.append("- " + (i if isinstance(i, str) else json.dumps(i, ensure_ascii=False)))
    elif ty == "table":
        if b.get("caption"): out.append("[jadval] " + b["caption"])
        for r in [b.get("head", [])] + b.get("rows", []):
            out.append(" | ".join(str(c) for c in r))
    elif ty == "img":
        k = os.path.splitext(os.path.basename(b.get("src", "")))[0]
        out.append(f"[RASM @{k}] {b.get('label','')}: {b.get('caption','')}")
    elif ty in ("box", "note"):
        out.append(f"[{b.get('kind','')}]")
        for x in b.get("parts", []) + b.get("blocks", []): blk(x, out)
        if b.get("text"): out.append(b["text"])
    else:
        for x in b.get("parts", []) + b.get("blocks", []): blk(x, out)
        if b.get("text"): out.append(b["text"])

def main():
    sid, n = sys.argv[1], int(sys.argv[2])
    t = json.load(open(os.path.join(REPO, f"data/subjects/{sid}.json")))["topics"][n - 1]
    out = [f"# {t['no']}. {t['title']}"]
    for s in t["sections"] + t.get("skills", []):
        out.append("\n## " + s.get("title", ""))
        for b in s.get("blocks", []): blk(b, out)
    txt = "\n".join(out)
    print(re.sub(r"\*\*|~~", "", txt))

if __name__ == "__main__":
    main()
