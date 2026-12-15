"""Inventory tool: audit a raw export, find duplicates, and run a planner search.

  python3 scripts/inventory_tool.py audit  data/inventory_raw.csv [--audience data/audience_split_tv9hindi_raw.csv]
  python3 scripts/inventory_tool.py dedupe data/inventory_raw.csv
  python3 scripts/inventory_tool.py search data/inventory_clean.csv --language Hindi --category News \
          --device mobile --max-floor 100 [--geo UP] [--demo "F 25-34"]

Standard library only. Rules are deliberately simple and explainable: each flag says why it fired.
"""
import argparse, csv, re, sys
from collections import Counter, defaultdict

LANGUAGES = {"hindi", "english", "marathi", "punjabi", "telugu", "tamil", "kannada", "malayalam",
             "bengali", "gujarati", "odia", "assamese", "urdu", "bhojpuri"}
# Properties that are not sold through open programmatic, with the reason (extend as needed).
NOT_PROGRAMMATIC = {
    "facebook": "Meta walled garden: bought in Meta Ads Manager, not via DV360 open deals",
    "whatsapp": "No display ads on whatsapp.com",
    "instagram": "Meta walled garden",
    "netflix": "No ad tier in India; outside India sold only as Netflix 1:1 PMP / PG",
}
GENERIC_WORDS = {"app", "short", "news", "the", "official", "live", "tv", "india"}


def norm_key(name):
    """'Way2News - Short News App' -> 'way2news', 'ndtv.in' -> 'ndtv', 'Dainik Bhaskar' -> 'dainikbhaskar'."""
    n = name.lower().split(" - ")[0]
    n = re.sub(r"\.(com|in|co\.in|net|org|tv)$", "", n.strip())
    words = [w for w in re.split(r"[^a-z0-9]+", n) if w and w not in GENERIC_WORDS]
    return "".join(words) or n


def group_duplicates(rows, name_col):
    """Group rows whose normalised names are equal or one contains the other (bhaskar in dainikbhaskar)."""
    keys = {r["row"]: norm_key(r[name_col]) for r in rows}
    parent = {k: k for k in keys}

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    ids = list(keys)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            ka, kb = keys[a], keys[b]
            if ka == kb or (min(len(ka), len(kb)) >= 4 and (ka in kb or kb in ka)):
                parent[find(b)] = find(a)
    groups = defaultdict(list)
    for r in rows:
        groups[find(r["row"])].append(r)
    return [g for g in groups.values() if len(g) > 1]


def split_langs(value):
    return [l.strip() for l in re.split(r"[,|]", value) if l.strip()]


def audit(path, audience=None):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    issues = []  # (row, category, message)
    floors = Counter(r["floor_cpm_inr"] for r in rows)
    top_floor, top_n = floors.most_common(1)[0]
    for r in rows:
        rid, key = r["row"], norm_key(r["site_or_app"])
        for k, why in NOT_PROGRAMMATIC.items():
            if k in key:
                issues.append((rid, "not buyable", f"{r['site_or_app']}: {why}"))
        for lang in split_langs(r["language"]):
            if lang.lower().lstrip("+ ").strip() not in LANGUAGES:
                issues.append((rid, "language", f"'{lang}' is not a filterable language"))
            elif lang.startswith("+"):
                issues.append((rid, "language", f"'{lang}' looks like a truncated UI label (+N more)"))
        if top_n / len(rows) >= 0.3 and r["floor_cpm_inr"] == top_floor:
            issues.append((rid, "floor", f"₹{top_floor} floor shared by {top_n}/{len(rows)} rows: likely a default"))
        reach = float(r["reach_m"])
        if reach and abs(reach / 4.5 - round(reach / 4.5)) < 1e-9:
            issues.append((rid, "reach", f"{reach}M is an exact multiple of 4.5: looks modelled"))
        if "OTT" in r["platform"] and r["media_type"] != "Video":
            issues.append((rid, "taxonomy", "OTT platform but non-video media type"))
        if "OTT" in r["platform"] and "news" in r["site_or_app"].lower():
            issues.append((rid, "taxonomy", "News app labelled as OTT"))
    for g in group_duplicates(rows, "site_or_app"):
        names = ", ".join(f"#{r['row']} {r['site_or_app']}" for r in g)
        total = sum(float(r["reach_m"]) for r in g)
        for r in g:
            issues.append((r["row"], "duplicate", f"same publisher as [{names}]; summed reach {total:g}M double counts"))
    if audience:
        sums = Counter()
        for a in csv.DictReader(open(audience, encoding="utf-8")):
            sums[a["dimension"]] += float(a["share_pct"])
        for dim, s in sums.items():
            if abs(s - 100) > 0.5:
                issues.append(("audience", "audience", f"{dim} shares sum to {s:g}%, not 100%"))
    by_cat = Counter(c for _, c, _ in issues)
    print(f"Audited {len(rows)} rows: {len(issues)} flags  " + ", ".join(f"{c}={n}" for c, n in by_cat.most_common()))
    for rid, cat, msg in issues:
        print(f"  row {rid:>8}  {cat:12} {msg}")
    return issues


def dedupe(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    groups = group_duplicates(rows, "site_or_app")
    print(f"{len(groups)} publisher clusters found in {len(rows)} rows")
    for g in groups:
        print("  - " + " | ".join(f"#{r['row']} {r['site_or_app']} ({r['platform']}, {r['reach_m']}M)" for r in g))


def search(path, language, category, device, max_floor, geo=None, demo=None):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    unsupported = [f for f, v in (("geo", geo), ("demo", demo)) if v]
    cols = set(rows[0].keys())
    hits, near = defaultdict(list), []
    for r in rows:
        if r["status"].startswith(("Exclude", "Hold")):
            continue
        langs = [l.lower() for l in split_langs(r["languages"])]
        lang_primary = bool(langs) and langs[0].startswith(language.lower())
        lang_any = any(l.startswith(language.lower()) for l in langs) or "multilingual" in r["languages"].lower()
        dev_ok = device.lower() in r["device"].lower()
        cat_ok = category.lower() in r["content_category"].lower()
        floor = float(r["floor_cpm_inr"])
        if not (dev_ok and cat_ok):
            continue
        reasons = []
        if not lang_any:
            continue
        if not lang_primary:
            reasons.append(f"{language} is not the primary language")
        if floor >= max_floor:
            if floor > max_floor * 1.2:
                continue
            reasons.append(f"floor ₹{floor:g} is just over ₹{max_floor:g}")
        (near.append((r, reasons)) if reasons else hits[r["publisher_group"]].append(r))

    def score(group):  # verified rows first, then the largest single property (never sum overlapping reach)
        return (sum(r["status"].startswith("Verified") for r in group), max(float(r["reach_m"]) for r in group))
    print(f"Query: {language} · {category} · {device} · floor < ₹{max_floor:g}"
          + "".join(f" · {f}={v}" for f, v in (("geo", geo), ("demo", demo)) if v))
    for f in unsupported:
        if f not in cols:
            print(f"  ! '{f}' filter ignored: the data has no {'state-level reach' if f == 'geo' else 'gender x age'} column yet")
    print(f"{len(hits)} publishers match:")
    for i, (pub, group) in enumerate(sorted(hits.items(), key=lambda kv: score(kv[1]), reverse=True), 1):
        print(f" {i}. {pub}  (reach at least {max(float(r['reach_m']) for r in group):g}M, not summed: audiences overlap)")
        for r in group:
            badges = [b for b, on in (("verified", r["status"].startswith("Verified")),
                                      ("floor may be default", "default" in r["floor_flag"].lower()),
                                      ("reach looks modelled", "modelled" in r["reach_flag"].lower())) if on]
            print(f"      - {r['property_name']:24} {r['channel']:4} ₹{r['floor_cpm_inr']:>4}  {r['reach_m']:>5}M  [{', '.join(badges)}]")
    if near:
        print("Near misses:")
        for r, reasons in near:
            print(f"   - {r['property_name']}: {'; '.join(reasons)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("audit"); a.add_argument("csv"); a.add_argument("--audience")
    d = sub.add_parser("dedupe"); d.add_argument("csv")
    s = sub.add_parser("search"); s.add_argument("csv")
    s.add_argument("--language", required=True); s.add_argument("--category", default="News")
    s.add_argument("--device", default="Mobile"); s.add_argument("--max-floor", type=float, default=100)
    s.add_argument("--geo"); s.add_argument("--demo")
    args = ap.parse_args()
    if args.cmd == "audit":
        audit(args.csv, args.audience)
    elif args.cmd == "dedupe":
        dedupe(args.csv)
    else:
        search(args.csv, args.language, args.category, args.device, args.max_floor, args.geo, args.demo)


if __name__ == "__main__":
    sys.exit(main())
