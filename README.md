# Ad-Tech Inventory Data Quality — Junior Product Manager Project

**Start here:** [`AdTech_Inventory_Data_Quality.pdf`](AdTech_Inventory_Data_Quality.pdf), the 2-page write-up. The same content is in `.html` if you want to edit it.

| Folder | Contents |
|---|---|
| `data/` | `inventory_raw.csv` (the export as given), **`inventory_clean.csv`** (cleaned, with a status, flags, issues and assumptions on every row), and the tv9hindi.com audience split, raw and cleaned |
| `scripts/` | `inventory_tool.py` (audit / dedupe / search), `parse_adstxt.py`, `check_sellers.py`. Python 3 standard library only. See `scripts/README.md` |
| `evidence/` | ads.txt files fetched on 13 Dec 2026 (bhaskar.com, ndtv.in, netflix.com), PubMatic and Index Exchange sellers.json, and Netflix help-page HTML. Google's sellers.json (about 107 MB) is left out; download it from `https://storage.googleapis.com/adx-rtb-dictionaries/sellers.json` |
| `notes/` | Longer working notes for each step (the full issue log, verification detail, planner-search reasoning) |

Quick check:
```bash
python3 scripts/inventory_tool.py audit data/inventory_raw.csv --audience data/audience_split_tv9hindi_raw.csv
python3 scripts/inventory_tool.py search data/inventory_clean.csv --language Hindi --category News --device Mobile --max-floor 100 --geo UP --demo "F 25-34"
```

AI use: Claude (an AI assistant) helped with drafting, arithmetic checks, fetching and parsing ads.txt / sellers.json, and writing the scripts. Details are at the end of the PDF.
