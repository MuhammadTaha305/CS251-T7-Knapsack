# Case study: flood-relief packages under a PKR 500,000 budget

## Scenario

A relief group in Punjab has PKR 500,000 to spend on supplies for flood-affected families in the first two
weeks after a flood. Suppliers sell each item in a fixed lot (for example "50 mosquito nets"). Each lot is
bought whole or not at all, so the choice is a 0/1 knapsack:

| Knapsack term | Case-study meaning |
| --- | --- |
| item | one supplier lot (30 lots, `packages.csv`) |
| weight | lot cost in units of PKR 500, rounded **up** (so a plan never under-states its cost) |
| value | priority score 1-100 from the rubric below |
| capacity W | budget PKR 500,000 / 500 = 1000 |

Some items appear twice: a large lot and a small lot (for example P05 ORS x1000 and P23 ORS x300). They are
separate purchases, so the planner can buy one, both or neither.

## Priority rubric (0-100)

| Part | Range | Meaning |
| --- | --- | --- |
| urgency | 0-40 | how directly it prevents death or disease in the first 2 weeks (water, ORS, medicine score highest) |
| reach | 0-30 | how many people it serves, relative to the other lots |
| gap | 0-20 | how hard it is to replace with another lot in this list |
| logistics | 0-10 | shelf life, weight, ease of storage and distribution |

The four part-scores for every lot are in `packages.csv`; `src/build_case_study.py` adds them up.
The scores are judgements, not measured data; change them in the CSV and re-run to see the effect.

**Assumptions and limits.** Priorities add up (no diminishing returns: a second lot of ORS counts as much
as the first). Prices are single retail or appeal prices at the date checked, not bulk tenders; flood-time
prices can be much higher (S2 reports tents doubling in price). Delivery and storage costs are ignored.

## Price sources (checked December 2026)

| ID | Source | Price used |
| --- | --- | --- |
| S1 | LUMS Flood Relief Campaign, cost estimates of essential items. https://lums.edu.pk/lums-flood-relief-campaign | medicine PKR 1,000; water filter PKR 4,000; clothes and shoes PKR 5,000; medical camp PKR 50,000 |
| S2 | Express Tribune, "Prices of essential items soar by 100 per cent" (Rawalpindi, 2022). https://tribune.com.pk/story/2376705/entertainment | basic tent PKR 4,000; standard tent PKR 12,000 |
| S3 | Alkhidmat Foundation, food pack donation page. https://alkhidmat.org/donations/islamic-giving/ramadan/food-pack | food pack PKR 10,000 |
| S4 | foodpanda.pk grocery listings (Peditral ORS sachet; Pakola water 1.5 L; Nestle Nangrow 300 g). https://www.foodpanda.pk/groceries/product/P48VF0/peditral-ors-orange-1-sachet | ORS PKR 30; water 1.5 L PKR 75; formula 300 g PKR 1,250 |
| S5 | D.Watson, Aqua Tablets 20s. https://dwatson.pk/aqua-tabs-20s-33mg.html | PKR 160 per 20 tablets |
| S6 | GoFundMe, "Provide Mosquito Nets for Flood Victims in Alipur" (PKR 600-700 per net). https://www.gofundme.com/f/provide-mosquito-nets-for-flood-victims-in-alipur-pakistan | PKR 650 |
| S7 | Daraz, fleece double-bed blanket (PKR 2,792); Daraz, AC fleece blanket single/double (PKR 1,824). https://www.daraz.pk/products/luxury-soft-fleece-ac-blanket-for-double-bed-king-size-i482176052.html , https://www.daraz.pk/products/ac-fleee-blankets-double-and-single-size-latest-design-i374598394.html | PKR 2,792 and PKR 1,824 |
| S8 | Daraz, waterproof PVC tarpaulin. https://www.daraz.pk/products/-i749917199.html | PKR 4,050 |
| S9 | Daraz, household first-aid kit (PKR 1,551); Healthwire, First Aid F-800 box (PKR 2,115). https://www.daraz.pk/products/medical-kit-household-large-capacity-multi-layer-storage-box-large-plastic-first-aid-kit-household-emergency-medicine-kit-i897678865.html , https://healthwire.pk/pharmacy/medicine/first-aid-box-f800 | PKR 1,551 and PKR 2,115 |
| S10 | Laptab, portable solar camping lantern. https://www.laptab.com.pk/solar-lamp-portable-camping-lantern.html | PKR 2,718 |
| S11 | Al Jazeera, "How Pakistani entrepreneurs stepped in after flood disaster" (2022): solar lantern sold for flood relief at PKR 4,000 (normally PKR 6,500). https://www.aljazeera.com/news/2022/9/18/how-pakistanis-young-and-old-stepped-in-after-flood-disaster | PKR 4,000 |
| S12 | Dawn, "Robust commodity sales on expedited flood relief" (2022): ration bag for 5-7 people for 15 days. https://www.dawn.com/news/1709472 | PKR 3,660 |
| S13 | Daily Times, "Wheat and flour prices soar as floods hit Pakistan hard" (2025): 20 kg flour bag. https://dailytimes.com.pk/1364609/wheat-and-flour-prices-soar-as-floods-hit-pakistan-hard/ | PKR 1,810 |

**How the prices were checked (20 December 2026).** Opened and read directly: S1, S2, S5, S7, S8, S9, S10, S12,
S13. Confirmed only through search-result excerpts, because the site blocked or failed an automated visit: S3, S4, S6,
S11. Open those four in a browser before the viva. Shop prices (S4, S5, S7 to S10) change often; the
figures above are the sale prices on the date checked.

## Files

| File | Contents |
| --- | --- |
| `packages.csv` | the 30 lots: quantity, unit price, source, four rubric scores |
| `packages.txt` | knapsack instance built from the CSV (`python src/build_case_study.py`) |
| `output.txt` | validated result (`python src/case_study.py --input data/case_study/packages.txt --sweep`) |
| `budget_sweep.csv` | DP vs greedy on the same lots at budgets PKR 50,000-600,000 |
