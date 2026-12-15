# Step 3 — "Hindi news, mobile, Uttar Pradesh, women 25–34, floor under ₹100"

**Why cleaning matters here:** running this search on the raw export would miss bhaskar.com (tagged Marathi), ndtv.in (tagged English) and Zee News (tagged Punjabi). Those are three of the strongest Hindi news matches. The cleaned data returns 7 properties from 6 publishers.

**What the planner should see, in this order**
1. **The search turned into filter chips** they can edit: Hindi · News · Mobile app + mobile web · UP · Women 25–34 · Floor < ₹100. Any filter the data can't support yet is greyed out and labelled. Today that's *UP* and *Women 25–34*.
2. **A summary line:** "6 publishers. Estimated UP women 25–34 reach: X–Y M (deduplicated). 2 verified."
3. **Results grouped by publisher**, not by row, so the same people aren't counted twice. For example, ndtv.in and the NDTV app appear as one card. Within a group, app and mobile web sit side by side.
4. **Ranking:** estimated **target reach** (reach × UP share × women 25–34 share), weighted by **data confidence** (verified seller path, measured vs modelled numbers), with the **effective price per target person** as a tiebreaker. Each card shows a one-line "why it ranks here".
5. **Badges on every card:** Verified seller path · Floor is a default value · Demographics modelled · Language confirmed.
6. **Near misses**, shown below the main results: floor ₹100–120, Hindi as a secondary language (Way2News, Dailyhunt), or a missing UP split. Planners can widen the brief knowingly instead of getting zero results.
7. **Gaps in supply:** UP's biggest Hindi news brands (e.g. Amar Ujala, Dainik Jagran, Live Hindustan) aren't in the catalogue. That's a signal for whoever adds new publishers, not only for the planner.

*With today's data the best possible order is Dainik Bhaskar (web + app), then NDTV India (web + app), then Zee News, then Way2News and Dailyhunt as near misses. It's ranked only by reach and verification, because UP and gender × age data don't exist yet.*

**Data the console needs to answer this well**
- **Geography:** reach and impressions **by state** for each property, ideally from SSP or DV360 bid logs.
- **Combined demographics:** gender × age (× state), not just separate splits. Each needs its source, sample size, date, and a check that shares add up to 100%.
- **Deduplicated reach:** monthly unique users per property, plus overlap within a publisher group.
- **Verified identity:** canonical domain or app bundle ID, publisher group, and the language taken from the site's `lang` tag or store listing.
- **Standard taxonomy:** channel / device / content category (IAB), not the mixed "Mobile OTT".
- **Real prices:** floor by deal and ad format, plus recent clearing prices, so "under ₹100" means something.
- **Buyability:** the verified seller path (Step 2 rule), deal ID, and available impressions for this targeting.
- **Freshness and confidence:** "last verified" date and a confidence score on every field.
