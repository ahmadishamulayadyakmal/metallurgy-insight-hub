"""Metallurgy Insight Hub — one dashboard across the 9 business-insight repos.

Reads its registry from data/headlines.csv (name, case, GitHub URL, headline
numbers with source + year) and the shared data dictionary from
data/data_dictionary.csv. The consistency report in
outputs/consistency_report.md is rendered if present; the hub never
harmonises numbers — where repos disagree, the disagreement is shown.
"""

from __future__ import annotations

import csv
from pathlib import Path

import streamlit as st

HUB_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = HUB_DIR / "data"


def load_headlines() -> list[dict]:
    with open(DATA_DIR / "headlines.csv", newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_dictionary() -> list[dict]:
    with open(DATA_DIR / "data_dictionary.csv", newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_report() -> str | None:
    report = HUB_DIR / "outputs" / "consistency_report.md"
    if report.exists():
        return report.read_text(encoding="utf-8")
    return None


def main() -> None:
    st.set_page_config(page_title="Metallurgy Insight Hub", layout="wide")
    st.title("Metallurgy Insight Hub")
    st.markdown(
        "One dashboard across nine business-insight repos on the metallurgy "
        "industry — Indonesia, China, and the world. Every headline number "
        "carries its source and year. Where the repos disagree, the hub "
        "reports the disagreement instead of silently picking one value."
    )

    repos = load_headlines()

    st.header("Headline dashboard")
    cols = st.columns(3)
    for i, repo in enumerate(repos):
        with cols[i % 3]:
            st.subheader(repo["slug"])
            st.markdown(f"*{repo['one_line_case']}*")
            st.markdown(repo["headline"])
            st.caption(f"Source: {repo['headline_source']} ({repo['headline_year']})")
            st.link_button("GitHub", repo["github_url"])

    st.header("All nine repos")
    st.dataframe(
        [
            {
                "Repo": r["repo"],
                "Case": r["one_line_case"],
                "GitHub": r["github_url"],
                "Headline": r["headline"],
                "Source": r["headline_source"],
                "Year": r["headline_year"],
                "Local path": r["local_path"],
            }
            for r in repos
        ],
        width="stretch",
        hide_index=True,
    )

    st.header("Shared numbers — do the repos agree?")
    dictionary = load_dictionary()
    st.dataframe(
        [
            {
                "Concept": d["concept"],
                "Unit": d["unit"],
                "Year": d["year"],
                "Values by repo": d["value_by_repo"],
                "Source": d["source_and_vintage"],
                "Agree?": d["agree"],
            }
            for d in dictionary
        ],
        width="stretch",
        hide_index=True,
    )
    disagreements = [d for d in dictionary if d["agree"].strip() == "No"]
    st.warning(
        f"{len(disagreements)} shared numbers disagree across repos "
        "(mostly USGS revisions between editions, and two different readings "
        "of the same IEA 2026 refining shares). See the consistency report "
        "below for each one."
    )

    st.header("Lithium labelling")
    st.info(
        "IMF PLITH is lithium **METAL, 99%** — not lithium carbonate. "
        "Lithium metal traded around USD 132,771/t in October 2026, against "
        "roughly USD 12,000/t for battery-grade lithium carbonate spot in "
        "China in early December 2026. Never quote PLITH as a carbonate price."
    )

    st.header("Cross-repo consistency report")
    report = load_report()
    if report:
        st.markdown(report)
    else:
        st.warning(
            "No consistency report found. Run `python src/check_consistency.py` "
            "from the hub root to generate outputs/consistency_report.md."
        )


if __name__ == "__main__":
    main()
