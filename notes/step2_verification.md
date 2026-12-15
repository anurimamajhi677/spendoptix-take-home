# Step 2 — Verifying three rows against public sources

Checked on 13 Dec 2026. Sources: each publisher's `ads.txt`, the `sellers.json` files from Google AdX (the exchange DV360 buys from most directly), PubMatic and Index Exchange, the publisher sites, and Netflix's own advertising and help pages. Raw files are in `evidence/`. The checks can be re-run with `scripts/parse_adstxt.py` and `scripts/check_sellers.py`.

**Rows chosen:** one Web row that looked wrong (bhaskar.com), one Web row that's part of a duplicate cluster (ndtv.in), and one CTV row that looked unsellable (Netflix).

| | Row 6: bhaskar.com | Row 10: ndtv.in | Row 5: Netflix (CTV) |
|---|---|---|---|
| **Sold programmatically?** | **Yes** | **Yes** | **No, not in India** |
| **Main sellers** (publisher's own accounts) | Google AdX `pub-3985955077200088` and `pub-6939370777058488`, both "D B CORP LIMITED – DIGITAL DIVISION", domain bhaskar.com. PubMatic `69363`, "D B Corp Limited". | Google AdX `pub-7641565019577886`, `pub-8609501543919728`, `pub-6492718903754769` and `pub-7809897560547623`, all "NDTV Convergence". PubMatic `162091` and `158451`. Index Exchange `199221` and `195207`. | Netflix sells its own inventory: `netflix.com/ads.txt` has a single line, `netflix.com, 1, DIRECT`. |
| **What the row gets wrong** | Language is **Marathi**. The site declares `lang="hi"` and its title is "Hindi News… Dainik Bhaskar", so it's **Hindi**. The ₹60 floor can't be checked. | Language is **English**. The site metadata says language "hi" and "NDTV India is a Hindi News Website", so it's **Hindi**. Its ads.txt declares `OWNERDOMAIN=ndtv.com`, which confirms it's **the same owner as ndtv.com** (row 9). The two rows' reach can't be added. | The row shouldn't exist. Netflix's Ads FAQ says programmatic is available in "all ad-supported markets": the US, Canada, Brazil, Mexico, UK, Italy, France, Spain, Germany, Australia, Japan and South Korea. **India isn't on that list.** Netflix India's plans (₹149–₹649) include no ads plan. Even where it does sell ads, Netflix only offers 1:1 PMPs and Programmatic Guaranteed, bought directly from Netflix. The 30M reach and ₹650 floor have no basis. |
| **Decision** | Keep, with the language corrected → **Verified** | Keep, with the language corrected, and group it with NDTV → **Verified** | **Exclude** |

## What the supply chain shows (beyond the three rows)

1. **ads.txt files are bloated, and many "DIRECT" lines aren't direct.**
   - bhaskar.com: 927 seller lines (238 DIRECT, 689 RESELLER) across 160 ad systems.
   - ndtv.in: 897 lines (249 DIRECT, 648 RESELLER) across 147 ad systems.
   - Many "DIRECT" lines belong to resale companies, not the publisher.
     - On bhaskar.com: Next Millennium, Vertoz, AdPushup, Playstream, Adsolut and Skyline Digital.
     - On ndtv.in: unrelated companies such as **Fugo Games** (a Turkish game developer), **Dexerto Ltd**, First Media, Opti Digital and Adomega.
   - A buyer who trusts the "DIRECT" label could pay middlemen while believing they're buying from the publisher.
2. **Some seller IDs can't be verified.**
   - 5 of bhaskar.com's DIRECT Google IDs and 7 of ndtv.in's don't appear in Google's sellers.json at all.
   - Several more are marked "confidential".
   - Neither kind can be checked, so neither should go into a curated deal.
3. **No line for the deal curator appears in either ads.txt.** That's fine if the curator builds deals on top of SSPs like PubMatic or Index. But the console should show which SSP and seller ID each deal actually uses, so a planner can see the path.

## What this means for the product
- The language fixes from Step 1 are now confirmed by the publishers' own pages.
- The "Exclude Netflix" call is now confirmed by Netflix's own advertising FAQ and its ads.txt.
- **Proposed rule:** a row is only "Verified" if it passes three checks:
  1. a publisher-owned seller ID exists in the SSP's sellers.json, and that seller's domain matches the property
  2. that seller ID is listed as DIRECT in the property's ads.txt
  3. the language matches the site's own `lang` tag or store listing

  Anything else stays "Needs verification".

**AI use:** Claude (AI assistant) fetched the ads.txt and sellers.json files, wrote the two checking scripts, and drafted this page. The results are in `evidence/` and can be reproduced. Netflix's market list was read directly from advertising.netflix.com/en-us/faqs.

*Note: `evidence/sj_storage.googleapis.com.json` (Google's sellers.json, about 107 MB) is too large to upload. Leave it out of the submission and note that it can be downloaded again from storage.googleapis.com/adx-rtb-dictionaries/sellers.json.*
