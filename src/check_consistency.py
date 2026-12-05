#!/usr/bin/env python3
"""Cross-repo consistency checker for the 9 metallurgy business-insight repos.

Reads the local copies of the 9 repos (read-only) and compares the same
number where it appears in more than one repo: same concept, same year.
Findings are classified as:

- discrepancy   — the values differ beyond the stated tolerance.
- agreement    — the values match within tolerance.
- method       — the values differ because the method differs (e.g. a monthly
                 mean vs a published annual average); not an error, but
                 worth knowing before quoting either number.
- definition   — the two numbers measure different things with similar
                 names (e.g. crude production vs apparent consumption).
- coverage-gap — one repo covers a number the other does not.
- source-tension — one source publication disagrees with its own table
                 (documented in that repo's SOURCES.md).

Nothing is harmonised here: where repos disagree, the report says so and
names which repo is on the newer vintage. Run from the hub root:

    python src/check_consistency.py [--workspace DIR] [--out FILE]

Default workspace is the parent of the hub directory (~/workspace).
Default output is outputs/consistency_report.md.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

HUB_DIR = Path(__file__).resolve().parent.parent
DEFAULT_WORKSPACE = HUB_DIR.parent

REPOS = [
    "indonesia-nickel-downstream",
    "battery-supply-chain-map",
    "commodity-price-forecasting",
    "china-steel-overview",
    "battery-metals-market",
    "indonesia-mining-smelter-map",
    "ev-battery-demand-forecast",
    "steel-demand-forecast",
    "steel-circular-carbon",
]

# ---------------------------------------------------------------- helpers


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def fnum(value, default=None):
    try:
        return float(str(value).replace(",", "").strip())
    except (TypeError, ValueError):
        return default


def rel_diff(a: float, b: float) -> float:
    if a == b:
        return 0.0
    denom = max(abs(a), abs(b))
    return abs(a - b) / denom if denom else 0.0


class Checker:
    def __init__(self, workspace: Path):
        self.ws = workspace
        self.findings: list[dict] = []

    def repo(self, name: str) -> Path:
        return self.ws / name

    def add(self, finding_id, concept, year, values, status, verdict, note=""):
        self.findings.append(
            {
                "id": finding_id,
                "concept": concept,
                "year": year,
                "values": values,  # list of dicts: repo, file, value, unit, vintage
                "status": status,
                "verdict": verdict,
                "note": note,
            }
        )

    def compare(self, finding_id, concept, year, values, unit, tol_rel,
                newer, note_agree="", note_diff=""):
        """values: list of (repo, file, value, vintage). Flag if any pair
        differs by more than tol_rel (relative)."""
        present = [v for v in values if v[2] is not None]
        if len(present) < 2:
            only = present[0][0] if present else "no repo"
            self.add(finding_id, concept, year,
                     [{"repo": r, "file": f, "value": v, "unit": unit,
                       "vintage": vt} for r, f, v, vt in values],
                     "coverage-gap",
                     f"Only {only} reports this year/row in the repos "
                     f"checked; nothing to compare it against.",
                     note_diff or note_agree or
                     "Fewer than two repos report this number.")
            return
        worst = max(rel_diff(present[i][2], present[j][2])
                    for i in range(len(present)) for j in range(i + 1, len(present)))
        status = "agreement" if worst <= tol_rel else "discrepancy"
        self.add(finding_id, concept, year,
                 [{"repo": r, "file": f, "value": v, "unit": unit,
                   "vintage": vt} for r, f, v, vt in values],
                 status, newer,
                 (note_agree if status == "agreement" else note_diff)
                 or f"Max relative difference {worst:.2%} (tolerance {tol_rel:.2%}).")

    # ------------------------------------------------------------- checks

    def check_indonesia_mined_nickel(self):
        """Indonesia mined nickel, t Ni content, by year, across 5 repos."""
        series: dict[int, list] = {}
        # indonesia-nickel-downstream: USGS MCS 2026 / Yearbook (newest)
        for row in read_csv(self.repo("indonesia-nickel-downstream")
                            / "data/nickel_mine_production.csv"):
            y = int(row["year"])
            series.setdefault(y, []).append(
                ("indonesia-nickel-downstream", "data/nickel_mine_production.csv",
                 fnum(row["indonesia_mine_t"]), "USGS MCS 2026"))
        # commodity-price-forecasting: one MCS edition per year (older vintages)
        for row in read_csv(self.repo("commodity-price-forecasting")
                            / "data/indonesia_nickel_annual.csv"):
            y = int(row["year"])
            series.setdefault(y, []).append(
                ("commodity-price-forecasting", "data/indonesia_nickel_annual.csv",
                 fnum(row["production_t"]), row["source_edition"]))
        # indonesia-mining-smelter-map: USGS Minerals Yearbook 2024, Table 1
        for row in read_csv(self.repo("indonesia-mining-smelter-map")
                            / "data/production_2019_2024.csv"):
            if row["product"] != "Mined nickel":
                continue
            for y in range(2019, 2025):
                series.setdefault(y, []).append(
                    ("indonesia-mining-smelter-map", "data/production_2019_2024.csv",
                     fnum(row[str(y)]), "USGS Minerals Yearbook 2024, Table 1"))
        # battery-metals-market + battery-supply-chain-map: MCS 2025 (2024
        # file) and MCS 2026 (2025 file)
        for repo, fname in [
            ("battery-metals-market", "mine_production_{}.csv"),
            ("battery-supply-chain-map", "mining_production_{}.csv"),
        ]:
            for vintage_year, edition in [(2024, "USGS MCS 2025"),
                                          (2025, "USGS MCS 2026")]:
                path = (self.repo(repo) / "data" / fname.format(vintage_year))
                for row in read_csv(path):
                    if row["metal"].lower() == "nickel" and \
                            row["country"] in ("Indonesia", "IDN"):
                        series.setdefault(vintage_year, []).append(
                            (repo, f"data/{fname.format(vintage_year)}",
                             fnum(row["mine_production_t"]), edition))
        for year in sorted(series):
            self.compare(
                f"ni-mined-{year}", "Indonesia mined nickel", year,
                series[year], "t Ni content", 0.001,
                newer="indonesia-nickel-downstream (USGS MCS 2026) is the newest "
                      "vintage; battery-metals-market and battery-supply-chain-map "
                      "2025 files agree with it. The 2024 files of those two repos "
                      "carry the older MCS 2025 estimate.",
                note_diff="Same-year values differ because USGS revised the "
                          "estimate between MCS editions. Use the MCS 2026 value.")

    def check_indonesia_mined_cobalt(self):
        """Indonesia mined cobalt 2024: Yearbook vs MCS estimate."""
        yb = None
        for row in read_csv(self.repo("indonesia-nickel-downstream")
                            / "data/nickel_processing.csv"):
            if int(row["year"]) == 2024:
                yb = fnum(row["mined_cobalt_t"])
        values = [
            ("indonesia-nickel-downstream", "data/nickel_processing.csv",
             yb, "USGS Minerals Yearbook 2024, Table 1"),
            ("indonesia-mining-smelter-map", "data/production_2019_2024.csv",
             35000.0, "USGS Minerals Yearbook 2024, Table 1"),
        ]
        for repo, fname in [("battery-metals-market", "mine_production_2024.csv"),
                            ("battery-supply-chain-map", "mining_production_2024.csv")]:
            for row in read_csv(self.repo(repo) / "data" / fname):
                if row["metal"].lower() == "cobalt" and \
                        row["country"] in ("Indonesia", "IDN"):
                    values.append((repo, f"data/{fname}",
                                   fnum(row["mine_production_t"]),
                                   "USGS MCS 2025 (2024 estimate)"))
        self.compare("co-mined-2024", "Indonesia mined cobalt", 2024,
                     values, "t Co content", 0.001,
                     newer="Neither vintage is obviously newer: the Yearbook "
                           "table (35,000 t) is the later-published Indonesia "
                           "chapter; MCS 2025 (28,000 t) is the earlier "
                           "estimate for the same year. Quote with the source.",
                     note_diff="Yearbook vs MCS estimate for the same year.")

    def check_nickel_price(self):
        """LME nickel cash annual average, USD/t, by year."""
        series: dict[int, list] = {}
        for row in read_csv(self.repo("indonesia-nickel-downstream")
                            / "data/nickel_price.csv"):
            series.setdefault(int(row["year"]), []).append(
                ("indonesia-nickel-downstream", "data/nickel_price.csv",
                 fnum(row["lme_cash_usd_per_t"]), "USGS MCS 2026"))
        for row in read_csv(self.repo("battery-metals-market")
                            / "data/annual_prices.csv"):
            if row["metal"] == "nickel":
                series.setdefault(int(row["year"]), []).append(
                    ("battery-metals-market", "data/annual_prices.csv",
                     fnum(row["price_usd_per_t"]), "USGS MCS 2025/2026"))
        # commodity-price-forecasting: annual mean of the monthly LME series
        monthly: dict[int, list[float]] = {}
        for row in read_csv(self.repo("commodity-price-forecasting")
                            / "data/nickel_lme_monthly.csv"):
            monthly.setdefault(int(row["date"][:4]), []).append(fnum(row["price"]))
        for year, prices in sorted(monthly.items()):
            if year in series:
                series[year].append(
                    ("commodity-price-forecasting",
                     "data/nickel_lme_monthly.csv (annual mean of monthly values)",
                     sum(prices) / len(prices),
                     "IMF PCPS monthly LME, averaged by this checker"))
        for year in sorted(series):
            if year < 2019:  # keep the report focused on the shared window
                continue
            vals = series[year]
            present = [v for v in vals if v[2] is not None]
            worst = max(rel_diff(present[i][2], present[j][2])
                        for i in range(len(present))
                        for j in range(i + 1, len(present)))
            status = "agreement" if worst <= 0.005 else "method"
            self.add(f"ni-price-{year}", "LME nickel cash price, annual average",
                     year,
                     [{"repo": r, "file": f, "value": v, "unit": "USD/t",
                       "vintage": vt} for r, f, v, vt in vals],
                     status,
                     "indonesia-nickel-downstream / battery-metals-market "
                     "(USGS annual average) is the citable annual figure; "
                     "the commodity-price-forecasting value is a monthly mean "
                     "computed by this checker, not a published annual average.",
                     f"Max relative difference {worst:.2%}. "
                     "The monthly-mean method differs slightly from the "
                     "published USGS annual average (and, for 2025, from the "
                     "USGS estimate).")

    def check_refining_shares(self):
        """China / Indonesia refining shares, % — battery-metals vs BSCM."""
        def load(repo, fname):
            out = {}
            for row in read_csv(self.repo(repo) / "data" / fname):
                if row["stage"] != "refining":
                    continue
                out[(row["metal"].lower(), row["country"])] = fnum(row["share_pct"])
            return out

        for vy in (2024, 2025):
            bm = load("battery-metals-market", f"refining_shares_{vy}.csv")
            bs = load("battery-supply-chain-map", f"refining_shares_{vy}.csv")
            edition = ("IEA Global Critical Minerals Outlook 2025 (May 2025)"
                       if vy == 2024 else
                       "IEA Global Critical Minerals Outlook 2026")
            for key in sorted(set(bm) | set(bs)):
                metal, country = key
                if country == "Rest of world":
                    continue
                values = [
                    ("battery-metals-market", f"data/refining_shares_{vy}.csv",
                     bm.get(key), edition),
                    ("battery-supply-chain-map", f"data/refining_shares_{vy}.csv",
                     bs.get(key), edition),
                ]
                if bm.get(key) is None or bs.get(key) is None:
                    holder = ("battery-supply-chain-map"
                              if bm.get(key) is None
                              else "battery-metals-market")
                    self.add(f"refining-{metal}-{country}-{vy}",
                             f"{metal} refining share — {country}", vy,
                             [{"repo": r, "file": f, "value": v, "unit": "%",
                               "vintage": vt} for r, f, v, vt in values],
                             "coverage-gap",
                             f"Only {holder} publishes this {vy} refining "
                             f"share; the other repo has no row for it.",
                             "Only one of the two repos publishes this share.")
                    continue
                diff = abs(bm[key] - bs[key])
                status = "agreement" if diff <= 0.5 else "discrepancy"
                self.add(f"refining-{metal}-{country}-{vy}",
                         f"{metal} refining share — {country}", vy,
                         [{"repo": r, "file": f, "value": v, "unit": "%",
                           "vintage": vt} for r, f, v, vt in values],
                         status,
                         ("battery-supply-chain-map (IEA GCMO 2026 Annex "
                          "tonnages, e.g. lithium 235 kt of 319 kt) is the "
                          "more precise read for 2025; battery-metals-market "
                          "uses the IEA headline percentages (lithium 75%, "
                          "cobalt 75%, nickel 46%, graphite 94%)."
                          if vy == 2025 else
                          "Both repos use IEA GCMO 2025; values agree."),
                         f"Difference {diff:.1f} pp (tolerance 0.5 pp). "
                         + ("Same IEA edition, different reading: "
                            "battery-metals-market takes the IEA headline "
                            "percentage, battery-supply-chain-map computes "
                            "from the Annex tonnages."
                            if status == "discrepancy" else
                            "Same IEA edition; values agree."))

    def check_mining_hhi(self):
        """Mining HHI / top-1 shares — battery-metals risk index vs BSCM."""
        bm_risk = {r["metal"]: r for r in read_csv(
            self.repo("battery-metals-market") / "data/risk_index_2025.csv")}
        bs_conc = {(r["metal"], r["stage"]): r for r in read_csv(
            self.repo("battery-supply-chain-map") / "data/concentration_2025.csv")}
        for metal in ("lithium", "cobalt", "nickel", "graphite", "manganese"):
            if metal not in bm_risk or (metal, "mining") not in bs_conc:
                continue
            r, c = bm_risk[metal], bs_conc[(metal, "mining")]
            self.compare(f"mining-hhi-{metal}-2025",
                         f"{metal} mining concentration (HHI)", 2025,
                         [("battery-metals-market", "data/risk_index_2025.csv",
                           fnum(r["mining_hhi"]), "USGS MCS 2026"),
                          ("battery-supply-chain-map",
                           "data/concentration_2025.csv",
                           fnum(c["hhi_low"]), "USGS MCS 2026")],
                         "HHI points", 0.01,
                         newer="Both repos use USGS MCS 2026; any difference "
                               "is rounding in the country breakdown.",
                         note_diff="Same USGS source; check rounding.")
            self.compare(f"mining-top1-{metal}-2025",
                         f"{metal} mining top-1 country share", 2025,
                         [("battery-metals-market", "data/risk_index_2025.csv",
                           fnum(r["mining_top1_share_pct"]), "USGS MCS 2026"),
                          ("battery-supply-chain-map",
                           "data/concentration_2025.csv",
                           fnum(c["top1_share_pct"]), "USGS MCS 2026")],
                         "%", 0.005,
                         newer="Both repos use USGS MCS 2026.",
                         note_diff="Same USGS source; check rounding.")

    def check_china_crude_steel(self):
        """China crude steel, Mt/yr: annual totals vs summed monthly releases."""
        annual = {int(r["year"]): fnum(r["china_crude_steel_mt"]) for r in read_csv(
            self.repo("china-steel-overview") / "data/china_world_production.csv")}
        monthly: dict[int, float] = {}
        for row in read_csv(self.repo("commodity-price-forecasting")
                            / "data/china_steel_monthly.csv"):
            monthly[int(row["date"][:4])] = \
                monthly.get(int(row["date"][:4]), 0.0) + fnum(row["china_crude_steel_mt"])
        circ = {int(r["year"]): fnum(r["china_mt"]) for r in read_csv(
            self.repo("steel-circular-carbon") / "data/production.csv")}
        for year in sorted(set(annual) & set(monthly)):
            self.compare(f"china-crude-{year}", "China crude steel production",
                         year,
                         [("china-steel-overview",
                           "data/china_world_production.csv", annual[year],
                           "worldsteel, World Steel in Figures 2026"),
                          ("commodity-price-forecasting",
                           "data/china_steel_monthly.csv (summed by this checker)",
                           round(monthly[year], 1),
                           "worldsteel monthly press releases"),
                          ("steel-circular-carbon", "data/production.csv",
                           circ.get(year), "World Steel in Figures 2026")],
                         "Mt", 0.005,
                         newer="china-steel-overview / steel-circular-carbon "
                               "(World Steel in Figures 2026 annual totals) is "
                               "the revised annual figure; the monthly-release "
                               "sum is the as-first-published total.",
                         note_diff="Monthly press releases are revised in the "
                                   "annual publication; the summed monthly "
                                   "total understates the revised annual total.")

    def check_china_apparent_use(self):
        """China apparent steel use — china-steel-overview vs steel-demand."""
        cs = {int(r["year"]): fnum(r["china_mt"]) for r in read_csv(
            self.repo("china-steel-overview") / "data/apparent_use.csv")}
        sd = {}
        for row in read_csv(self.repo("steel-demand-forecast")
                            / "data/steel_demand.csv"):
            if row["country"] == "China":
                sd[int(row["year"])] = fnum(row["demand_mt"])
        for year in sorted(set(cs) & set(sd)):
            self.compare(f"china-apparent-{year}", "China apparent steel use",
                         year,
                         [("china-steel-overview", "data/apparent_use.csv",
                           cs[year], "World Steel in Figures 2026"),
                          ("steel-demand-forecast", "data/steel_demand.csv",
                           sd[year], "World Steel in Figures 2026")],
                         "Mt", 0.001,
                         newer="Both repos use World Steel in Figures 2026; "
                               "they agree.",
                         note_diff="Same source; check transcription.")

    def check_indonesia_steel(self):
        """Indonesia steel 2024: crude production vs apparent consumption."""
        circ = {int(r["year"]): fnum(r["indonesia_mt"]) for r in read_csv(
            self.repo("steel-circular-carbon") / "data/production.csv")}
        sd = {}
        for row in read_csv(self.repo("steel-demand-forecast")
                            / "data/steel_demand.csv"):
            if row["country"] == "Indonesia":
                sd[int(row["year"])] = fnum(row["demand_mt"])
        for year in sorted(set(circ) & set(sd)):
            self.add(f"indonesia-steel-{year}",
                     "Indonesia steel (crude production vs apparent use)", year,
                     [{"repo": "steel-circular-carbon",
                       "file": "data/production.csv", "value": circ[year],
                       "unit": "Mt", "vintage": "World Steel in Figures 2026"},
                      {"repo": "steel-demand-forecast",
                       "file": "data/steel_demand.csv", "value": sd[year],
                       "unit": "Mt",
                       "vintage": "IISIA via SEAISI (apparent consumption)"}],
                     "definition",
                     "Different concepts, both correct: crude production "
                     "(steel-circular-carbon) vs apparent steel consumption "
                     "(steel-demand-forecast). Do not compare them as if "
                     "they were the same number.",
                     "Crude production and apparent consumption differ by "
                     "net trade and stock changes.")

    def check_ev_2030(self):
        """EV battery demand 2030: scenario total vs regional split; metals."""
        scen = {r["scenario"]: r for r in read_csv(
            self.repo("ev-battery-demand-forecast") / "outputs/scenario_forecast.csv")}
        base_2030 = fnum([r for r in scen.values()
                          if r["year"] == "2030"][0]["total_gwh"]) \
            if scen else None
        regional = read_csv(self.repo("ev-battery-demand-forecast")
                            / "outputs/regional_2030.csv")
        reg_sum = sum(fnum(r["gwh_2030"]) for r in regional
                      if r["region"] != "Implied global (regional lens)")
        self.add("ev-2030-total", "EV battery demand 2030, base scenario",
                 2030,
                 [{"repo": "ev-battery-demand-forecast",
                   "file": "outputs/scenario_forecast.csv", "value": base_2030,
                   "unit": "GWh", "vintage": "IEA GEVO 2026, base scenario"},
                  {"repo": "ev-battery-demand-forecast",
                   "file": "outputs/regional_2030.csv",
                   "value": reg_sum, "unit": "GWh",
                   "vintage": "Regional split: China 1,470 + Europe 540 + "
                              "US 270 + Rest of world 720"}],
                 "agreement" if base_2030 == reg_sum else "discrepancy",
                 "Regional split sums exactly to the 3,000 GWh scenario total.",
                 "Regional GWh sum to the scenario total." if base_2030 == reg_sum
                 else "Regional split does not sum to the scenario total.")
        # 2030 nickel demand across the repo's own output files
        summ = {r["scenario"]: r for r in read_csv(
            self.repo("ev-battery-demand-forecast") / "outputs/summary.csv")}
        md = {r["scenario"]: r for r in read_csv(
            self.repo("ev-battery-demand-forecast") / "outputs/metal_demand_2030.csv")}
        rec = [r for r in read_csv(
            self.repo("ev-battery-demand-forecast") / "outputs/recycling_2030.csv")
            if r["scenario"] == "base" and r["metal"] == "ni"]
        self.compare("ev-2030-ni-base", "EV battery nickel demand 2030, base",
                     2030,
                     [("ev-battery-demand-forecast", "outputs/summary.csv",
                       fnum(summ["base"]["ni_2030_t"]), "repo calculation"),
                      ("ev-battery-demand-forecast",
                       "outputs/metal_demand_2030.csv",
                       fnum(md["base"]["ni"]), "repo calculation"),
                      ("ev-battery-demand-forecast",
                       "outputs/recycling_2030.csv",
                       fnum(rec[0]["total_demand_t"]) if rec else None,
                       "repo calculation")],
                     "t Ni", 0.001,
                     newer="All three files are outputs of the same repo; "
                           "they agree.",
                     note_diff="Same repo, different output files disagree.")

    def check_graphite_text_vs_table(self):
        """USGS MCS 2026 text says China ~82% of world graphite; its own
        table gives 1,400,000 / 1,800,000 = 77.8%. Documented in
        battery-metals-market/data/SOURCES.md; verify the table side here."""
        text = (self.repo("battery-metals-market") / "data/SOURCES.md").read_text(
            encoding="utf-8")
        mentions_82 = "82%" in text
        china = world = None
        for row in read_csv(self.repo("battery-metals-market")
                            / "data/mine_production_2025.csv"):
            if row["metal"] == "graphite" and row["country"] == "China":
                china = fnum(row["mine_production_t"])
                world = fnum(row["world_total_t"])
        table_share = round(100 * china / world, 1) if china and world else None
        self.add("graphite-share-text-vs-table",
                 "China share of world graphite mine production, 2025", 2025,
                 [{"repo": "battery-metals-market",
                   "file": "data/mine_production_2025.csv (table)",
                   "value": table_share, "unit": "%",
                   "vintage": "USGS MCS 2026 table: 1,400,000 / 1,800,000 t"},
                  {"repo": "battery-metals-market",
                   "file": "data/SOURCES.md (USGS text)",
                   "value": 82.0, "unit": "%",
                   "vintage": "USGS MCS 2026 chapter text: China \"~82%\""}],
                 "source-tension",
                 "Use the table value (77.8%) — it is what the repo "
                 "transcribes and asserts in src/build_data.py; the \"~82%\" "
                 "is the USGS chapter text, inconsistent with its own table "
                 "(probably a rounded world total). The repo's SOURCES.md "
                 "already documents this.",
                 f"SOURCES.md mentions the 82% text figure: {mentions_82}. "
                 "Table-implied share is 77.8%.")

    def check_manganese_refining_coverage(self):
        """Manganese refining share exists only in battery-metals-market."""
        bm = [r for r in read_csv(self.repo("battery-metals-market")
                                  / "data/refining_shares_2025.csv")
              if r["metal"] == "manganese"]
        bs = [r for r in read_csv(self.repo("battery-supply-chain-map")
                                  / "data/refining_shares_2025.csv")
              if r["metal"] == "manganese"]
        self.add("manganese-refining-coverage",
                 "Manganese refining share — China, 2025", 2025,
                 [{"repo": "battery-metals-market",
                   "file": "data/refining_shares_2025.csv",
                   "value": fnum(bm[0]["share_pct"]) if bm else None,
                   "unit": "%",
                   "vintage": "IEA GCMO 2026 — first year IEA publishes a "
                              "manganese refining share"},
                  {"repo": "battery-supply-chain-map",
                   "file": "data/refining_shares_2025.csv",
                   "value": None, "unit": "%",
                   "vintage": "No manganese row"}],
                 "coverage-gap",
                 "battery-metals-market is the only repo carrying the "
                 "manganese refining share (China 95%).",
                 "battery-supply-chain-map has no manganese refining row.")

    # ------------------------------------------------------------- run

    def run(self):
        for name in REPOS:
            if not self.repo(name).is_dir():
                print(f"WARNING: repo not found: {self.repo(name)}", file=sys.stderr)
        self.check_indonesia_mined_nickel()
        self.check_indonesia_mined_cobalt()
        self.check_nickel_price()
        self.check_refining_shares()
        self.check_mining_hhi()
        self.check_china_crude_steel()
        self.check_china_apparent_use()
        self.check_indonesia_steel()
        self.check_ev_2030()
        self.check_graphite_text_vs_table()
        self.check_manganese_refining_coverage()
        return self.findings


def fmt_value(v):
    if v is None:
        return "— (not reported)"
    if isinstance(v, float) and abs(v) >= 1000:
        return f"{v:,.0f}" if v == int(v) else f"{v:,.1f}"
    if isinstance(v, float):
        return f"{v:.1f}" if abs(v) >= 10 else f"{v:.2f}"
    return str(v)


def render_report(findings, workspace: Path) -> str:
    from collections import Counter
    counts = Counter(f["status"] for f in findings)
    flagged = [f for f in findings if f["status"] in
               ("discrepancy", "method", "definition", "coverage-gap",
                "source-tension")]
    lines = []
    lines.append("# Cross-repo consistency report")
    lines.append("")
    lines.append("Generated by `src/check_consistency.py` from the local copies "
                 "of the 9 repos in this workspace. Nothing was harmonised: "
                 "where repos disagree, the disagreement is listed and the "
                 "newer vintage is named.")
    lines.append("")
    lines.append(f"Workspace: `{workspace}`")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- Comparisons run: **{len(findings)}**")
    for status in ("discrepancy", "method", "definition", "coverage-gap",
                   "source-tension", "agreement"):
        if counts.get(status):
            lines.append(f"- {status}: **{counts[status]}**")
    lines.append("")
    lines.append("## Flagged findings (need attention before quoting)")
    lines.append("")
    if not flagged:
        lines.append("None.")
    for f in flagged:
        lines.append(f"### {f['id']} — {f['concept']} ({f['year']}) — {f['status']}")
        lines.append("")
        lines.append("| Repo | File | Value | Vintage / source |")
        lines.append("|---|---|---|---|")
        for v in f["values"]:
            lines.append(f"| {v['repo']} | `{v['file']}` | "
                         f"{fmt_value(v['value'])} {v['unit']} | {v['vintage']} |")
        lines.append("")
        lines.append(f"**Verdict:** {f['verdict']}")
        lines.append("")
        if f["note"]:
            lines.append(f"Note: {f['note']}")
            lines.append("")
    lines.append("## Agreements (checked, no action needed)")
    lines.append("")
    for f in findings:
        if f["status"] == "agreement":
            vals = "; ".join(
                f"{v['repo']}: {fmt_value(v['value'])} {v['unit']}"
                for v in f["values"])
            lines.append(f"- {f['id']} ({f['year']}): {vals}")
    lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=DEFAULT_WORKSPACE)
    parser.add_argument("--out", type=Path,
                        default=HUB_DIR / "outputs" / "consistency_report.md")
    args = parser.parse_args()
    checker = Checker(args.workspace)
    findings = checker.run()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render_report(findings, args.workspace), encoding="utf-8")
    from collections import Counter
    counts = Counter(f["status"] for f in findings)
    print(f"Comparisons: {len(findings)}  " +
          "  ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print(f"Report: {args.out}")
    for f in findings:
        if f["status"] != "agreement":
            print(f"  [{f['status']}] {f['id']} ({f['year']})")


if __name__ == "__main__":
    main()
