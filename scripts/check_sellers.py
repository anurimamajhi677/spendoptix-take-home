"""Cross-check DIRECT ads.txt lines against SSP sellers.json files.
Usage: check_sellers.py <ads.txt> <system=sellers.json> ...
For each DIRECT line on a covered ad system, report who the seller ID belongs to."""
import sys, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from parse_adstxt import parse

ads, maps = sys.argv[1], dict(a.split("=", 1) for a in sys.argv[2:])
sellers = {}
for system, path in maps.items():
    data = json.load(open(path, encoding="utf-8", errors="replace"))
    sellers[system] = {str(s.get("seller_id")).lower(): s for s in data.get("sellers", [])}
recs, variables, _ = parse(ads)
print(f"== {ads}  {variables}")
for r in recs:
    if r["system"] not in sellers:
        continue
    s = sellers[r["system"]].get(r["seller_id"].lower())
    if s is None:
        print(f"  {r['rel']:8} {r['system']:20} {r['seller_id']:24} -> NOT FOUND in sellers.json")
    else:
        print(f"  {r['rel']:8} {r['system']:20} {r['seller_id']:24} -> {s.get('seller_type','?'):13} "
              f"{s.get('name','(confidential)')!s:40.40} {s.get('domain','')}")
