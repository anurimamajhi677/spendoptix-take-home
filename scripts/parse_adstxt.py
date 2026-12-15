"""Summarise an ads.txt / app-ads.txt file: seller lines, DIRECT vs RESELLER, ad systems, variables."""
import sys, re
from collections import Counter, defaultdict

def parse(path):
    recs, variables, bad = [], [], []
    for raw in open(path, encoding="utf-8", errors="replace"):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if "=" in line and "," not in line:
            variables.append(line); continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3:
            bad.append(raw.strip()); continue
        rel = parts[2].upper().rstrip(";")
        if rel not in ("DIRECT", "RESELLER"):
            bad.append(raw.strip()); continue
        recs.append({"system": parts[0].lower(), "seller_id": parts[1], "rel": rel,
                     "cert": parts[3] if len(parts) > 3 else ""})
    return recs, variables, bad

if __name__ == "__main__":
    for path in sys.argv[1:]:
        recs, variables, bad = parse(path)
        rel = Counter(r["rel"] for r in recs)
        print(f"== {path}: {len(recs)} seller lines, DIRECT={rel['DIRECT']}, RESELLER={rel['RESELLER']}, malformed={len(bad)}")
        print("   variables:", variables[:6])
        direct = defaultdict(list)
        for r in recs:
            if r["rel"] == "DIRECT":
                direct[r["system"]].append(r["seller_id"])
        print("   DIRECT by system:", {k: v[:4] + (["..."] if len(v) > 4 else []) for k, v in sorted(direct.items())})
        print("   distinct ad systems:", len({r['system'] for r in recs}))
        for b in bad[:5]:
            print("   malformed:", b)
