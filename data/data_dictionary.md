# Shared data dictionary — 9 metallurgy business-insight repos

Every key number that appears in more than one repo, with the value each
repo uses, its source + vintage + year, and whether the repos agree.
The machine-readable version is [`data_dictionary.csv`](data_dictionary.csv).
The checker that verifies the comparable rows against the live repo files
is [`src/check_consistency.py`](../src/check_consistency.py); its output is
[`outputs/consistency_report.md`](../outputs/consistency_report.md).

## How to read the "Agree?" column

- **Yes** — the repos agree within tolerance (0.1% for production tonnages,
  0.5 pp for shares, 0.5% for prices, 1% for HHI).
- **No** — the values genuinely differ. The note says why and which value
  the hub headline uses. Nothing here was silently harmonised.
- **Method difference** — the numbers differ because the method differs
  (e.g. a monthly mean vs a published annual average).
- **Different concepts** — similar names, different measures (e.g. crude
  production vs apparent consumption).
- **Single source** — only one repo carries the number.
- **Source tension** — one source publication disagrees with its own table.

## The numbers

| Concept (year) | Values by repo | Agree? |
|---|---|---|
| Indonesia mined nickel, 2024 | 2,310,000 t (indonesia-nickel-downstream; commodity-price-forecasting; indonesia-mining-smelter-map — USGS MCS 2026) vs 2,200,000 t (battery-metals-market; battery-supply-chain-map 2024 files — USGS MCS 2025) | No — USGS revised the estimate between editions; use 2,310,000 t |
| Indonesia mined nickel, 2025 | 2,600,000 t in all four repos (USGS MCS 2026 estimate) | Yes |
| Indonesia mined nickel, 2020 | 767,000 t (MCS 2026 / Yearbook 2024) vs 771,000 t (commodity-price-forecasting, MCS 2022) | No — older edition; use 767,000 t |
| Indonesia mined nickel, 2021 | 1,069,000 t (MCS 2026 / Yearbook 2024) vs 1,040,000 t (commodity-price-forecasting, MCS 2023) | No — older edition; use 1,069,000 t |
| Indonesia mined nickel, 2019 | 853,000 t in all three repos | Yes |
| Indonesia mined cobalt, 2024 | 35,000 t (Yearbook 2024 Table 1) vs 28,000 t (MCS 2025 estimate) | No — quote with the source; neither vintage is obviously newer |
| Indonesia nickel reserves, 2025 | 62,000,000 t in both repos (USGS MCS 2026) | Yes |
| LME nickel annual average, 2024 | $16,812/t (USGS) vs $16,816/t (monthly mean) | Yes (within 0.5%) |
| LME nickel annual average, 2025 | $15,000/t (USGS estimate) vs $15,161/t (monthly mean) | Method difference — quote the USGS $15,000 as the annual figure |
| China lithium refining, 2025 | 75.0% (battery-metals-market, IEA headline) vs 74.0% (battery-supply-chain-map, IEA Annex 235 kt of 319 kt) | No — same IEA edition, different reading |
| China cobalt refining, 2025 | 75.0% vs 76.0% (Annex 180 kt of 238 kt) | No — same IEA edition, different reading |
| Indonesia nickel refining, 2025 | 46.0% vs 45.1% (Annex 1,681 kt of 3,729 kt) | No — same IEA edition, different reading |
| China nickel refining, 2025 | 32.0% vs 31.1% (Annex 1,160 kt of 3,729 kt) | No — same IEA edition, different reading |
| China graphite refining, 2025 | 94.0% vs 94.4% (Annex 2,139 kt of 2,266 kt) | Yes (within 0.5 pp) |
| China graphite / lithium refining, 2024 | 90.0% / 70.0% in both repos (IEA GCMO 2025) | Yes |
| China manganese refining, 2025 | 95.0% (battery-metals-market only) | Single source — first year IEA publishes a manganese refining share |
| China share of world graphite mining, 2025 | 77.8% (both repos, USGS table) vs ~82% (USGS chapter text) | Source tension — use the table value 77.8% |
| Nickel mining HHI, 2025 | 4,614 vs 4,618 | Yes (rounding) |
| Lithium mining top-1 (Australia), 2025 | 31.7% in both repos | Yes |
| Cobalt mining top-1 (DR Congo), 2025 | 74.2% in both repos | Yes |
| China crude steel, 2025 | 960.8 Mt (World Steel in Figures 2026) vs 950.1 Mt (summed monthly releases) | No — monthly releases are revised in the annual publication; use 960.8 Mt |
| China crude steel, 2024 / 2023 | 1,005.1 / 1,028.9 Mt vs 991.3 / 1,011.0 Mt (monthly sums) | No — same revision pattern |
| China apparent steel use, 2025 | 796.0 Mt in both repos (World Steel in Figures 2026) | Yes (2021–2025 all agree) |
| Indonesia steel, 2024 | 18.6 Mt crude production vs 18.3 Mt apparent consumption | Different concepts — do not compare as the same number |
| EV battery demand 2030, base | 3,000 GWh = 1,470 China + 540 Europe + 270 US + 720 Rest of world | Yes |
| EV battery nickel demand 2030, base | 920,910 t in all three output files | Yes |

## Lithium labelling — read this before quoting any lithium price

**IMF PLITH is lithium METAL, 99% — not lithium carbonate.** Some secondary
sites label the same IMF series as "lithium carbonate"; that is wrong.
Lithium metal is a further refining step beyond the chemicals and trades at
a very different price: about USD 132,771/t for IMF lithium metal in
October 2026, against roughly USD 12,000/t for battery-grade lithium
carbonate spot in China in early December 2026. The two must never be
quoted as if they were the same product. See
`commodity-price-forecasting/data/SOURCES.md` for the full note.
