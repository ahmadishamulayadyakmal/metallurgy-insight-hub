"""Smoke tests for the Metallurgy Insight Hub.

- test_headlines: every repo row has a name, case, GitHub URL, headline,
  source and year; no row uses the word "portfolio".
- test_dictionary: every dictionary row has a concept, values and a verdict.
- test_app: the Streamlit app renders without error (AppTest) and shows
  all nine repo slugs.

Run:  python -m pytest tests/ -q
"""

from __future__ import annotations

import csv
from pathlib import Path

HUB_DIR = Path(__file__).resolve().parent.parent

REPO_SLUGS = [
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


def _read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_headlines():
    rows = _read_csv(HUB_DIR / "data" / "headlines.csv")
    assert [r["repo"] for r in rows] == REPO_SLUGS
    for row in rows:
        for field in ("slug", "one_line_case", "github_url", "headline",
                      "headline_source", "headline_year"):
            assert row[field].strip(), f"{row['repo']}: empty {field}"
        assert row["github_url"].startswith(
            "https://github.com/ahmadishamulayadyakmal/")
        assert "portfolio" not in " ".join(row.values()).lower()


def test_dictionary():
    rows = _read_csv(HUB_DIR / "data" / "data_dictionary.csv")
    assert len(rows) >= 20
    for row in rows:
        assert row["concept"].strip()
        assert row["value_by_repo"].strip()
        assert row["agree"].strip() in (
            "Yes", "No", "Method difference", "Different concepts",
            "Different products", "Single source", "Source tension")
    assert any(r["agree"] == "No" for r in rows)
    assert any("PLITH" in r["concept"] for r in rows)


def test_no_portfolio_wording_in_docs():
    for path in [HUB_DIR / "README.md",
                 HUB_DIR / "data" / "data_dictionary.md",
                 HUB_DIR / "outputs" / "consistency_report.md"]:
        assert "portfolio" not in path.read_text(encoding="utf-8").lower(), path


def test_app():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(HUB_DIR / "app" / "app.py")).run()
    assert not at.exception, at.exception
    text_parts = []
    for el in list(at.markdown) + list(at.subheader) + list(at.caption) + list(at.info) + list(at.warning):
        text_parts.append(getattr(el, "value", "") or "")
    for df in at.dataframe:
        try:
            text_parts.append(df.value.to_string())
        except Exception:
            text_parts.append(str(df.value))
    text = "\n".join(text_parts)
    for slug in REPO_SLUGS:
        assert slug in text, f"missing slug in app output: {slug}"
    assert "METAL, 99%" in text
