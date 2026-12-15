# Scripts (bonus)

Plain Python 3, standard library only. Run them from the project root.

| Script | What it does | Used in |
|---|---|---|
| `inventory_tool.py audit` | Flags problems in a raw export, each with a reason: inventory that isn't open programmatic, labels that aren't real languages or are cut off, default-looking floors, reach that looks modelled (the ×4.5 pattern), mixed-up categories, duplicates, and audience splits that don't add up to 100% | Step 1 |
| `inventory_tool.py dedupe` | Groups rows from the same publisher by matching normalised names (e.g. `ndtv.com` / `ndtv.in` / `NDTV`, `bhaskar.com` / `Dainik Bhaskar`) | Step 1 |
| `inventory_tool.py search` | Runs a planner search on the cleaned file. Results are grouped by publisher with reach never added up, verified rows rank first, badges show weak data, near misses are listed, and the tool says which filters (geo, demographics) it can't apply yet | Step 3 |
| `parse_adstxt.py` | Summarises an ads.txt / app-ads.txt file: DIRECT vs RESELLER counts, ad systems, OWNERDOMAIN, malformed lines | Step 2 |
| `check_sellers.py` | Checks each DIRECT ads.txt line against SSP sellers.json files and shows who really owns each seller ID | Step 2 |

```bash
python3 scripts/inventory_tool.py audit data/inventory_raw.csv --audience data/audience_split_tv9hindi_raw.csv
python3 scripts/inventory_tool.py dedupe data/inventory_raw.csv
python3 scripts/inventory_tool.py search data/inventory_clean.csv --language Hindi --category News --device Mobile --max-floor 100 --geo UP --demo "F 25-34"
python3 scripts/check_sellers.py evidence/ads_bhaskar.com.txt google.com=evidence/sj_storage.googleapis.com.json pubmatic.com=evidence/sj_pubmatic.com.json
```

**Results on the sample data**
- `audit`: 35 flags across 16 rows. It catches the ₹60 default floor (9 rows), the ×4.5 reach pattern (10 rows), the 3 rows that can't be bought, 4 duplicate clusters and the 101% income split.
- `search`: returns 3 publishers for the planner's query (Dainik Bhaskar, NDTV India, Zee News) plus 3 near misses, and warns that UP and women 25–34 can't be filtered with today's data.

**Limits, and what to build next**
- `audit` can't tell that "Marathi" is wrong for bhaskar.com from the export alone. The next step is to fetch each site's `<html lang>` tag or store listing and compare (done by hand in Step 2).
- `dedupe` only matches names. In production it should match on publisher IDs from sellers.json and on the ads.txt `OWNERDOMAIN` value.
- The not-programmatic list is a small hand-kept list. In production it should come from ads.txt / sellers.json checks.

**AI use:** Claude (AI assistant) wrote the scripts from my rules. I checked each output against the data by hand.
