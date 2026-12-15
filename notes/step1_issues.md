# Step 1 — Data issues, top 5, and cleaned file

## Full issue log

### A. Inventory that shouldn't be in the catalogue
| # | Rows | Issue |
|---|---|---|
| A1 | 3 | facebook.com: Meta is a walled garden and isn't sold as open-web display in DV360. 315M web display reach isn't credible. |
| A2 | 4 | whatsapp.com carries no display ads. |
| A3 | 5 | Netflix: no ad-supported plan in India as far as I know, so there's nothing to sell. The ₹650 floor has no source. *(Confirm in Step 2.)* |
| A4 | 15 | Roblox: gaming, not premium Indian content. Much of the audience is under 18, and India's DPDP Act restricts tracking and targeted ads for children. |
| A5 | 16 | sarkariresult.com: ad-heavy utility site with an unknown publisher, so it may be made-for-advertising. Doesn't fit "premium". |

### B. Wrong or unusable language labels
| # | Rows | Issue |
|---|---|---|
| B1 | 6 | bhaskar.com is listed as **Marathi**. It's Dainik Bhaskar's **Hindi** site. |
| B2 | 8 | Zee News is listed as **Punjabi**. It's a **Hindi** news brand. |
| B3 | 10 | ndtv.in is listed as **English**. It's NDTV's **Hindi** site. |
| B4 | 14 | "Multilingual" isn't a language, so a planner can't filter on it. |
| B5 | 13 | "Telugu, Tamil, + Hindi" looks like a cut-off "+N more" UI label, which means the export lost data. |
| B6 | 1, 2 | JioHotstar's languages stop at "Hindi, English" for a service that streams in many Indian languages. |

### C. Duplicates and no shared identity
| # | Rows | Issue |
|---|---|---|
| C1 | 12, 13 | Way2News appears twice under two names, with different reach (13.5M vs 10M) and different formats. |
| C2 | 9, 10, 11 | NDTV appears 3 times, as different properties, with no shared publisher ID. Adding them up double-counts people. |
| C3 | 1, 2 / 6, 7 | Same problem for JioHotstar (app + CTV) and Bhaskar (web + app). |
| C4 | all | `site_or_app` mixes domains ("ndtv.com"), brand names ("NDTV") and store titles ("Way2News - Short News App"). There's no domain or app bundle ID to match against ads.txt or the app stores. |

### D. Taxonomy mixes different things
| # | Rows | Issue |
|---|---|---|
| D1 | all | `platform` (Mobile OTT / CTV / Web / App) mixes device, channel and content type. `environment` repeats it in another format ("App, OTT" vs "Web/mWeb"). |
| D2 | 13 | A short-news app is labelled "Mobile OTT / Video". |

### E. Reach and floor numbers look made up or defaulted
| # | Rows | Issue |
|---|---|---|
| E1 | 6–8, 10, 12–16 | **9 of 16 floors are exactly ₹60.** That looks like a default value, not a real price. |
| E2 | 3, 4, 6–10, 12, 14, 16 (+ tv9hindi) | **10 of 16 reach values are exact multiples of 4.5** (9, 13.5, 18, 22.5, 27, 31.5, 45, 315), and 7.2 = 4.5 × 1.6. That suggests a modelled estimate, not a measured number. |
| E3 | all | Reach has no definition (monthly or daily? unique users or devices? India only?), no source and no date. |
| E4 | 1, 2 | Mobile reach (330M) and CTV reach (130.4M) for the same service overlap, so they can't be added. |
| E5 | 1, 2, 11 | Decimal precision varies (330 vs 130.4 vs 12.2), which suggests the values come from different sources. |

### F. Audience split (tv9hindi.com)
| # | Issue |
|---|---|
| F1 | Household income shares add up to **101%**. |
| F2 | The income bands don't say whether they're monthly or yearly, or what currency basis they use. |
| F3 | tv9hindi.com isn't in the inventory export at all: either the export is incomplete or the split belongs to no row. |
| F4 | Gender, age and income are reported separately, never combined. "Women 25–34" can only be estimated by assuming they're independent: 38% × 26% ≈ 9.9% ≈ 1.8M. |
| F5 | No source, sample size or method is given, and there's no split by region (state). |
| F6 | 55+ (18%) is as large as 18–24 (18%), which is unusual for digital news. It may be a template number. |
| F7 | Gender has no "unknown" bucket, and age starts at 18 without saying under-18s were excluded. |

### G. Missing fields a planner needs
Region or state, seller and SSP path, deal ID, ad formats and sizes, brand-safety category, data source and last-updated date.

---

## Top 5, ranked by harm to a planner's trust or a campaign

1. **Inventory that can't actually be bought (Facebook, WhatsApp, Netflix).**
   - A planner builds a plan, the deal never activates in DV360, and they stop trusting the whole catalogue.
   - These three rows also add 390M of reach that doesn't exist.
2. **Wrong language labels (bhaskar.com, Zee News, ndtv.in).**
   - Language is the main way regional inventory gets targeted.
   - The likely result is a Hindi creative running in a Marathi-labelled slot, or a Hindi campaign missing ndtv.in entirely.
   - It's also the kind of mistake a planner spots instantly.
3. **Duplicates with no shared ID (NDTV ×3, Way2News ×2, JioHotstar ×2, Bhaskar ×2).**
   - Reach gets double-counted and frequency caps break.
   - The same inventory can end up bought twice through two deals.
4. **Reach and floors that look defaulted or modelled (₹60 ×9, the 4.5 pattern, undefined reach).**
   - Budgets, forecasts and the "floor under ₹100" filter all rest on these numbers.
   - If ₹60 is a placeholder, every filter based on floor price returns the wrong results.
5. **An audience split that doesn't add up and has no source (101% income, no period, no combined segments, no state).**
   - Demographic and region targeting is what planners pay a premium for.
   - A visible arithmetic error makes every percentage in the console look suspect.

*(Close 6th: brand-safety and child-safety risk from Roblox and sarkariresult.com. It hurts the brand more than the plan.)*

---

## Cleaned files and assumptions

- `data/inventory_clean.csv`: one row per property (15 rows; rows 12 and 13 merged).
  - **No row is silently deleted.** Each one gets a `status`:
    - **Ready - verify** (10 rows)
    - **Hold** (Roblox, sarkariresult)
    - **Exclude** (Facebook, WhatsApp, Netflix pending a check)
  - New columns: `property_id`, `publisher_group` (for deduping), `channel` / `device` / `content_category` (in place of the mixed platform field), `reach_flag`, `floor_flag`, `issues_found`, `changes_and_assumptions`.
  - Languages are separated with `|` so they can be filtered.
- `data/audience_split_tv9hindi_clean.csv`: keeps the raw shares, adds income shares normalised to 100%, adds estimated reach per segment (share × 18M), and flags the problems.

**Assumptions**
1. Reach and floor numbers are kept as given, only flagged. I have no better source yet, and changing numbers without one would be worse than flagging them.
2. Way2News: kept the higher reach (13.5M) and the Display format, and flagged the conflict.
3. Language fixes are based on what each publisher is publicly known for. They get confirmed in Step 2.
4. Netflix is "Exclude - pending check" because my information about its India ad plan may be out of date.
5. Income shares are normalised proportionally (÷101) as a display fix only. The real fix is to correct the source.
6. Reach for properties of the same publisher is never added up. `publisher_group` exists so the console can remove overlap.
7. Audience shares are assumed to be % of the row's reach.

**AI use:** Claude (AI assistant) helped draft the issue log and check the arithmetic (sums, the 4.5 pattern, ₹60 counts, normalisation). Language and walled-garden calls are based on general knowledge and get confirmed in Step 2.
