> **Archived. The projects listed here moved into 12 repos; start at https://github.com/ahmadishamulayadyakmal.**

# Metallurgy Insight Hub

One dashboard across nine business-insight repos on the metallurgy
industry — Indonesia, China, and the world. The hub links all nine repos,
presents their headline numbers with source and year, and — most
importantly — checks whether the numbers the repos share actually agree.

**Built locally only. Nothing in this repo has been pushed anywhere.**
To publish it, create an empty public GitHub repo named
`metallurgy-insight-hub` (no README) and push this directory to it
(see [Publishing](#publishing) below).

## The nine repos

| Repo | One-line case |
|---|---|
| [indonesia-nickel-downstream](https://github.com/ahmadishamulayadyakmal/indonesia-nickel-downstream) | What the 2020 ore export ban actually changed: mined nickel rose 20× in a decade, then the price fell 42% from its 2022 peak. |
| [battery-supply-chain-map](https://github.com/ahmadishamulayadyakmal/battery-supply-chain-map) | Where battery metals are mined, refined and shipped — and how concentrated each stage is. |
| [commodity-price-forecasting](https://github.com/ahmadishamulayadyakmal/commodity-price-forecasting) | Can macro drivers forecast nickel, lithium and iron ore prices? An expanding-window backtest says: mostly no. |
| [china-steel-overview](https://github.com/ahmadishamulayadyakmal/china-steel-overview) | China still makes over half the world's steel — but output, use and exports are all turning down from the peak. |
| [battery-metals-market](https://github.com/ahmadishamulayadyakmal/battery-metals-market) | Which battery metals carry real supply risk — mining, refining, reserves and price in one index. |
| [indonesia-mining-smelter-map](https://github.com/ahmadishamulayadyakmal/indonesia-mining-smelter-map) | Where Indonesia's nickel ore becomes metal: 24 facilities, mines, parks and ports on one map. |
| [ev-battery-demand-forecast](https://github.com/ahmadishamulayadyakmal/ev-battery-demand-forecast) | How much battery — and how much lithium, nickel and cobalt — EVs will need by 2030, under five chemistry scenarios. |
| [steel-demand-forecast](https://github.com/ahmadishamulayadyakmal/steel-demand-forecast) | China's steel use is falling, Indonesia's is still growing — forecasts to 2030 for both, by sector. |
| [steel-circular-carbon](https://github.com/ahmadishamulayadyakmal/steel-circular-carbon) | How much steel is recycled, where, and what closing the electric-furnace gap would save in CO₂. |

## Headline dashboard

| Repo | Headline | Source |
|---|---|---|
| indonesia-nickel-downstream | Mined nickel 2,310,000 t in 2024; 2,600,000 t est. 2025; 66.7% of world mine production; LME nickel $15,000/t est. 2025, 41.9% below the 2022 peak | USGS MCS 2026 |
| battery-supply-chain-map | 24 map nodes, 14 with documented facility locations; 12 flows, 4 with UN Comtrade 2025 volumes; China 94.4% of battery-grade graphite refining in 2025 | IEA GCMO 2026; UN Comtrade 2025 |
| commodity-price-forecasting | Drivers did NOT help nickel (pooled MAPE 20.18% with drivers vs 13.44% without) or lithium metal (63.14% vs 39.06%); the iron ore driver win is fragile — it wins in only 1 of 3 driver windows | Repo expanding-window backtest; IMF PCPS |
| china-steel-overview | Crude steel 960.8 Mt in 2025 (52.0% of world); exports 119.02 Mt in 2025, a record; Jan–Oct 2026 crude 795.6 Mt, −2.8% YoY | worldsteel World Steel in Figures 2026; Oct 2026 release |
| battery-metals-market | Graphite risk 62.1 Critical in 2025; manganese moved Low (22.9) to High (47.0) with the first published manganese refining share (China 95%); lithium carbonate $9,000/t est. 2025 | USGS MCS 2026; IEA GCMO 2026 |
| indonesia-mining-smelter-map | 24 facilities after the Century Metalindo correction (it is not at Pomalaa); every mapped smelter within 18.7 km of a port; USGS counts 44 Class II smelters operating in 2023 | USGS Minerals Yearbook 2024 |
| ev-battery-demand-forecast | 3,000 GWh in 2030 (base), from 950 GWh in 2024; regional split China 1,470 / Europe 540 / US 270 / Rest of world 720 GWh; recycling covers only 2% Li, 3% Ni, 5% Co in 2030 (central) | IEA Global EV Outlook 2026 |
| steel-demand-forecast | China apparent use 796.0 Mt in 2025, −16.6% vs 2021; worldsteel Short Range Outlook Oct 2026 anchors 780.1 Mt for 2026; Indonesia 18.3 Mt in 2024, base forecast 24.52 Mt in 2030 | World Steel in Figures 2026; worldsteel SRO Oct 2026; SEAISI |
| steel-circular-carbon | World recycled steel use ~630 Mt/yr; China 227.0 Mt in 2025 (23.6% share); BIR H1 2026 key reporting markets 234.1 Mt, −0.7% YoY; China EAF 10.6% → 20% by 2030 would save ~149 Mt CO₂/yr (illustrative) | BIR World Steel Recycling in Figures 17th edition; worldsteel |

The full registry (one row per repo, with local paths) is
[`data/headlines.csv`](data/headlines.csv).

## Known cross-repo discrepancies

The checker ran **60 comparisons**: 32 agreements, 11 discrepancies,
1 method difference, 4 definition differences, 11 coverage gaps and
1 source tension. Full detail:
[`outputs/consistency_report.md`](outputs/consistency_report.md).
The real discrepancies — none hidden, none harmonised:

1. **Indonesia mined nickel, 2024: 2,310,000 t vs 2,200,000 t.**
   USGS revised the estimate between MCS 2025 and MCS 2026.
   The 2024 files of battery-metals-market and battery-supply-chain-map
   still carry the older 2,200,000 t. Use 2,310,000 t.
2. **Indonesia mined nickel, 2020: 767,000 t vs 771,000 t; 2021:
   1,069,000 t vs 1,040,000 t.** commodity-price-forecasting records one
   MCS edition per year, so its older years carry older USGS revisions.
   Use the MCS 2026 values (767,000 t; 1,069,000 t).
3. **Indonesia mined cobalt, 2024: 35,000 t vs 28,000 t.** The USGS
   Minerals Yearbook 2024 Indonesia chapter says 35,000 t; MCS 2025
   estimated 28,000 t. Quote with the source.
4. **2025 refining shares, same IEA edition, two readings.**
   battery-metals-market uses the IEA Global Critical Minerals Outlook
   2026 headline percentages; battery-supply-chain-map computes from the
   Annex tonnages: lithium China 75% vs 74.0% (235 kt of 319 kt),
   cobalt China 75% vs 76.0% (180 kt of 238 kt), nickel Indonesia 46%
   vs 45.1% (1,681 kt of 3,729 kt), nickel China 32% vs 31.1%
   (1,160 kt of 3,729 kt). Graphite agrees within tolerance
   (94% vs 94.4%).
5. **China crude steel, 2023–2025: annual totals vs summed monthly
   releases.** worldsteel revises monthly press-release figures in the
   annual publication: 2025 is 960.8 Mt (annual) vs 950.1 Mt (monthly
   sum); 2024 is 1,005.1 vs 991.3 Mt; 2023 is 1,028.9 vs 1,011.0 Mt.
   Use the annual totals.
6. **LME nickel 2025: $15,000/t vs $15,161/t.** Method, not an error:
   the USGS annual estimate vs the mean of the IMF monthly series.
   Quote the USGS $15,000 as the annual figure.
7. **China graphite mining share, 2025: 77.8% vs ~82%.** The USGS MCS
   2026 chapter text says "~82%", but its own table gives 1,400,000 /
   1,800,000 t = 77.8%. Both repos transcribe the table. Use 77.8%.
8. **Indonesia steel, 2024: 18.6 Mt vs 18.3 Mt.** Different concepts:
   crude production (steel-circular-carbon) vs apparent consumption
   (steel-demand-forecast). Both correct; do not compare them as the
   same number.
9. **Coverage gaps.** battery-supply-chain-map has no manganese refining
   row (battery-metals-market: China 95%, 2025 — the first year IEA
   published one), and no second-country refining rows for 2025
   (Chile/Argentina lithium, Finland cobalt, Japan graphite, Canada
   nickel), which only battery-supply-chain-map's Annex breakdown has.

What agrees (checked, no action needed): Indonesia mined nickel 2019,
2022, 2023 and 2025; nickel reserves 62 Mt; LME nickel annual averages
2019–2024; all 2024 refining shares; all 2025 mining HHI/top-1 shares;
China apparent steel use 2021–2025 (796.0 Mt in 2025 in both repos);
EV battery demand 2030 (3,000 GWh scenario = regional split) and 2030
base nickel demand (920,910 t in three output files).

## Lithium labelling

**IMF PLITH is lithium METAL, 99% — not lithium carbonate.** Some
secondary sites label the same IMF series as "lithium carbonate"; that
is wrong. Lithium metal is a further refining step beyond the chemicals
and trades at a very different price: about USD 132,771/t for IMF
lithium metal in October 2026, against roughly USD 12,000/t for
battery-grade lithium carbonate spot in China in early December 2026.
Never quote PLITH as a carbonate price. Full note in
`commodity-price-forecasting/data/SOURCES.md`.

## How to run

```bash
python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
# Windows: .venv\Scripts\python.exe -m pip install -r requirements-dev.txt

# the hub
.venv/bin/streamlit run app/app.py

# the consistency checker (reads the 9 local repos, read-only)
python src/check_consistency.py
# writes outputs/consistency_report.md

# tests (AppTest smoke test + data checks)
.venv/bin/python -m pytest tests/ -q
```

The checker looks for the 9 repos in the parent directory of the hub
(`../<repo>`). Override with `--workspace DIR`, and `--out FILE` for the
report path. It needs no network and no GPU — plain CPU, standard
library only.

## Files

- `app/app.py` — Streamlit hub: overview KPIs, headline cards, shared-numbers list, difference findings, agreements, lithium note.
- `app/style.css` — the design system: colour tokens, type scale, components, print and reduced-motion rules.
- `app/hub_data.py` — CSV loaders and the parser that turns `outputs/consistency_report.md` into findings.
- `data/headlines.csv` — one row per repo: case, GitHub URL, headline, source, year, local path.
- `data/data_dictionary.csv` / `data/data_dictionary.md` — every key number used in more than one repo, with the value each repo uses, source + vintage, and whether they agree.
- `src/check_consistency.py` — the checker. Reads the 9 local repos' data files and flags same-number differences.
- `outputs/consistency_report.md` — the checker's actual output (60 comparisons, generated 2026-12-03).
- `tests/test_hub.py` — pytest smoke tests, including a Streamlit AppTest run.

## The dashboard

The hub answers one question — *can I quote this number?* — so the page is
ordered by that question, not by repo:

1. **Overview** — five KPI tiles (repos, comparisons, agreements, findings
   needing a decision, coverage gaps) and one stacked bar showing all 60
   comparisons by outcome.
2. **Read before quoting** — the lithium-metal callout sits above the data,
   where a reader cannot miss it.
3. **Headline dashboard** — nine cards, filterable by theme and searchable.
   Each card leads with the first clause of the repo's headline and keeps the
   remaining clauses underneath, unchanged.
4. **Shared numbers** — every cross-repo number with each repo's value, the
   source vintage and a verdict badge. Filters: *Needs attention*, *Coverage
   gaps*, *Agree*.
5. **Differences** — the report's findings as expandable rows, sorted by
   severity, each keeping the file and vintage per repo, the verdict, and the
   note on which figure to use. The 32 clean agreements sit in one collapsed
   disclosure at the end.

Design notes:

- **Tokens over hex** — the palette lives in `.streamlit/config.toml` (for
  Streamlit's own widgets) and in `app/style.css` as CSS custom properties.
  One accent (deep teal), one warm neutral paper, and six semantic pairs for
  the verdicts.
- **Mobile first** — single column from 320px, two card columns at 700px,
  three at 1060px. The four-column findings table becomes stacked repo cards
  below 640px rather than scrolling sideways.
- **Accessible** — body text ≥ 4.5:1 and UI text ≥ 3:1 against its own
  background; status is never colour-only (each badge carries its word);
  native `<details>`/`<summary>` for disclosure, visible focus rings, real
  heading order, `aria-label` on the comparison bar, and reduced-motion
  support. The page is pinned to the light theme so those contrasts hold.
- **No new runtime** — Streamlit is still the only dependency. The bar, the
  badges and the cards are HTML and CSS, not a charting library.

## Deploying

The app is a standard Streamlit entry point, so it runs anywhere Streamlit
runs. On Streamlit Community Cloud: point a new app at this repo, branch
`main`, main file `app/app.py`. `.streamlit/config.toml` carries the theme,
so the hosted app matches the local one.

The stylesheet is read from disk on every rerun, so editing
`app/style.css` shows up on the next interaction without restarting the
server. Editing `app/hub_data.py` needs a restart.

## Limitations

- The hub reads the local copies of the 9 repos in `~/workspace/`. If a
  repo is refreshed, re-run `python src/check_consistency.py` and check
  that `data/headlines.csv` still matches.
- The checker compares values as recorded in the repos' data files; it
  does not re-download or re-verify the underlying sources.
- The `.venv/` directory is local tooling and is git-ignored;
  `requirements.txt` rebuilds it.
- Streamlit is the only runtime dependency.
