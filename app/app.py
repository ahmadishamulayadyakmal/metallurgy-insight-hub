"""Metallurgy Insight Hub — one dashboard across the nine business-insight repos.

Reads its registry from ``data/headlines.csv``, the shared data dictionary from
``data/data_dictionary.csv`` and the cross-repo check from
``outputs/consistency_report.md``. The hub never harmonises numbers: where the
repos disagree, the disagreement is shown, ranked, and left visible.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

from hub_data import (  # noqa: E402
    GITHUB_BASE,
    VERDICT_ORDER,
    VERDICT_STYLE,
    load_dictionary,
    load_headlines,
    load_report,
    parse_agreements,
    parse_findings,
    parse_summary,
)

APP_DIR = Path(__file__).resolve().parent

# Which verdicts sit in which filter bucket. "Needs attention" is everything
# that could make a reader quote the wrong number; coverage gaps are a
# different problem, so they get their own bucket.
ATTENTION = {"discrepancy", "source-tension", "method", "definition", "products"}
GAPS = {"coverage-gap", "single-source"}

# "Both repos agree." repeats what the value line already says — drop it.
TRIVIAL_NOTE = re.compile(r"^(both repos agree|all [a-z]+ repos agree)\.?$", re.IGNORECASE)

BAR_SEGMENTS = [
    ("agreement", "agree", "var(--ok)"),
    ("discrepancy", "conflicts", "var(--bad)"),
    ("definition", "different concepts", "var(--defi)"),
    ("method", "method difference", "var(--warn)"),
    ("source-tension", "source tension", "var(--ten)"),
    ("coverage-gap", "coverage gaps", "var(--gap)"),
]


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def esc(text: object) -> str:
    """Escape for an HTML text node or attribute value."""
    return html.escape(str(text), quote=True)


def hl_numbers(text: str) -> str:
    """Escape text, then emphasise the figures so a row can be scanned."""
    safe = html.escape(str(text), quote=False)
    safe = re.sub(r"(?<![\w#&])(\d[\d,]*(?:\.\d+)?)", r'<span class="v">\1</span>', safe)
    return safe.replace(" vs ", '<span class="vs">vs</span>')


def badge(kind: str) -> str:
    cls, label = VERDICT_STYLE[kind]
    return f'<span class="badge b-{cls}">{esc(label)}</span>'


def section(anchor: str, number: str, title: str, lede: str) -> str:
    return (
        f'<section class="sec" id="{anchor}">'
        f'<span class="num">{esc(number)}</span>'
        f"<h2>{esc(title)}</h2><p>{esc(lede)}</p></section>"
    )


def html_block(markup: str) -> None:
    st.markdown(f'<div class="hub">{markup}</div>', unsafe_allow_html=True)


def count_line(text: str) -> None:
    st.markdown(
        f'<div class="hub"><p class="count">{esc(text)}</p></div>',
        unsafe_allow_html=True,
    )


def load_css() -> str:
    """Read the stylesheet on every rerun, so edits show up without a restart."""
    return (APP_DIR / "style.css").read_text(encoding="utf-8")


def pct(part: int, whole: int) -> str:
    return f"{round(100 * part / whole)}%" if whole else "—"


# --------------------------------------------------------------------------- #
# sections
# --------------------------------------------------------------------------- #
def render_masthead(repos: list[dict], total_checks: int) -> None:
    html_block(
        '<header class="masthead">'
        '<p class="eyebrow">Metallurgy Insight Hub</p>'
        "<h1>Nine questions about metals — <em>one place to check the numbers</em></h1>"
        '<p class="lede">Nickel, batteries and steel across Indonesia, China and the '
        "world, from nine separate research repos. Every headline carries its source "
        "and year. Where those repos disagree, this hub shows the disagreement instead "
        "of quietly picking a side.</p>"
        '<div class="chips">'
        f'<span class="chip">{len(repos)} repos</span>'
        f'<span class="chip">{total_checks} comparisons</span>'
        '<span class="chip">USGS · IEA · worldsteel · BIR · IMF</span>'
        "</div>"
        '<p class="jump"><span class="jump-k">Jump to</span>'
        '<a href="#headlines">Headlines</a>'
        '<a href="#numbers">Shared numbers</a>'
        '<a href="#differences">Differences</a>'
        "</p>"
        "</header>"
    )


def render_overview(summary: dict[str, int], repos: list[dict], concepts: int) -> None:
    agreement = summary.get("agreement", 0)
    discrepancy = summary.get("discrepancy", 0)
    definition = summary.get("definition", 0)
    method = summary.get("method", 0)
    tension = summary.get("source-tension", 0)
    gaps = summary.get("coverage-gap", 0)
    total = sum(summary.values())
    flagged = discrepancy + definition + method + tension

    html_block(section(
        "overview",
        "01 — Overview",
        "What the nine repos add up to",
        f"{total} checks, one per shared number per pair of repos. {agreement} agree "
        f"outright; the other {total - agreement} stay visible below instead of being "
        "averaged away.",
    ))

    kpis = [
        (len(repos), "research repos", "nickel, batteries, steel", ""),
        (total, "comparisons run", f"{concepts} shared concepts", ""),
        (agreement, "clean agreements", f"{pct(agreement, total)} of all checks", ""),
        (flagged, "need a decision", f"{discrepancy} conflicts · {definition + method + tension} other", "is-bad"),
        (gaps, "coverage gaps", "only one repo reports it", ""),
    ]
    cards = "".join(
        f'<div class="kpi"><p class="kpi-n {cls}">{value}</p>'
        f'<p class="kpi-l">{esc(label)}</p><p class="kpi-s">{esc(sub)}</p></div>'
        for value, label, sub, cls in kpis
    )

    spans = "".join(
        f'<span style="flex:{summary.get(key, 0)};background:{colour}" '
        f'title="{esc(label)}: {summary.get(key, 0)}"></span>'
        for key, label, colour in BAR_SEGMENTS
        if summary.get(key, 0)
    )
    key_items = "".join(
        f'<li><span class="sw" style="background:{colour}"></span>'
        f"{summary.get(key, 0)} {esc(label)}</li>"
        for key, label, colour in BAR_SEGMENTS
        if summary.get(key, 0)
    )
    aria = ", ".join(f"{summary.get(k, 0)} {lab}" for k, lab, _ in BAR_SEGMENTS)
    html_block(
        f'<div class="kpis">{cards}</div>'
        '<div class="bar-card">'
        '<div class="bar-head"><p class="bar-title">Every comparison, by outcome</p>'
        f'<p class="bar-total">{total} checks</p></div>'
        f'<div class="bar" role="img" aria-label="Outcome of {total} comparisons: {esc(aria)}">'
        f"{spans}</div>"
        f'<ul class="bar-key">{key_items}</ul>'
        "</div>"
    )


def render_callout() -> None:
    html_block(
        '<aside class="callout">'
        '<p class="callout-k">Read before quoting a lithium price</p>'
        "<h3>IMF PLITH is lithium METAL, 99% — not lithium carbonate</h3>"
        '<p>Lithium metal traded around USD 132,771/t in October 2026. Battery-grade '
        "lithium carbonate spot in China was roughly USD 12,000/t in early December 2026. "
        "The two differ by an order of magnitude because they are different products, so "
        "<code>PLITH</code> must never be quoted as a carbonate price.</p>"
        "</aside>"
    )


def render_headlines(repos: list[dict]) -> None:
    html_block(section(
        "headlines",
        "02 — Headline dashboard",
        "What each repo found",
        "The first clause is the number to scan; the rest is context. Source and "
        "year sit under every card.",
    ))

    col_a, col_b = st.columns([1, 1], gap="medium")
    with col_a:
        query = st.text_input(
            "Search headlines",
            placeholder="nickel, graphite, export ban…",
            key="hl_query",
        )
    with col_b:
        theme = st.pills(
            "Theme",
            ["All", "Nickel", "Battery", "Steel", "Prices"],
            default="All",
            key="hl_theme",
        )

    needle = (query or "").strip().lower()
    shown = [
        r for r in repos
        if (theme in (None, "All") or r["theme"] == theme)
        and (
            not needle
            or needle in " ".join(
                [r["repo"], r["one_line_case"], r["headline"], r["headline_source"], r["theme"]]
            ).lower()
        )
    ]

    if not shown:
        html_block(
            '<div class="empty">No repo matches that. Clear the search or pick '
            "another theme.</div>"
        )
        return

    cards = []
    for repo in shown:
        supporting = "".join(f"<li>{esc(line)}</li>" for line in repo["supporting"])
        more = f'<ul class="card-more">{supporting}</ul>' if supporting else ""
        cards.append(
            '<article class="card">'
            '<div class="card-top">'
            f'<span class="theme">{esc(repo["theme"])}</span>'
            f'<span class="card-year">{esc(repo["headline_year"])}</span></div>'
            f'<h3><a href="{esc(repo["github_url"])}" target="_blank" rel="noopener">'
            f'{esc(repo["repo"])}</a></h3>'
            f'<p class="card-case">{esc(repo["one_line_case"])}</p>'
            f'<p class="card-lead">{esc(repo["lead"])}</p>'
            f"{more}"
            '<div class="card-foot">'
            f'<p class="card-src">{esc(repo["headline_source"])}</p>'
            f'<a class="card-link" href="{esc(repo["github_url"])}" target="_blank" '
            f'rel="noopener" aria-label="Open {esc(repo["repo"])} on GitHub, opens in a new tab">'
            'Repo <span aria-hidden="true">↗</span></a>'
            "</div></article>"
        )

    html_block(f'<div class="grid">{"".join(cards)}</div>')
    if len(shown) != len(repos):
        count_line(f"Showing {len(shown)} of {len(repos)} repos.")


def render_numbers(rows: list[dict]) -> None:
    html_block(section(
        "numbers",
        "03 — Shared numbers",
        "Do the repos agree?",
        "Every number the repos have in common, with each repo's value, the source "
        "vintage, and a verdict. Where they disagree, the note names the figure to use.",
    ))

    col_a, col_b = st.columns([1, 1], gap="medium")
    with col_a:
        query = st.text_input(
            "Search shared numbers",
            placeholder="nickel, refining, crude steel…",
            key="num_query",
        )
    with col_b:
        verdict = st.pills(
            "Verdict",
            ["All", "Needs attention", "Coverage gaps", "Agree"],
            default="All",
            key="num_verdict",
        )

    needle = (query or "").strip().lower()

    def keep(row: dict) -> bool:
        if needle and needle not in " ".join(
            [row["concept"], row["value_by_repo"], row["source_and_vintage"], row["note"], row["unit"]]
        ).lower():
            return False
        if verdict == "Needs attention":
            return row["verdict"] in ATTENTION
        if verdict == "Coverage gaps":
            return row["verdict"] in GAPS
        if verdict == "Agree":
            return row["verdict"] == "agreement"
        return True

    shown = sorted(
        [r for r in rows if keep(r)],
        key=lambda r: VERDICT_ORDER.index(r["verdict"])
        if r["verdict"] in VERDICT_ORDER
        else len(VERDICT_ORDER),
    )

    if not shown:
        html_block(
            '<div class="empty">Nothing matches that filter. Try “nickel”, '
            "“steel”, or clear the search.</div>"
        )
        return

    items = []
    for row in shown:
        meta = " · ".join(part for part in (row["unit"], row["year"]) if str(part).strip())
        note_text = row["note"].strip()
        note = ""
        if note_text and not TRIVIAL_NOTE.match(note_text):
            note = f'<p class="num-note">{esc(note_text)}</p>'
        items.append(
            '<li class="num">'
            '<div class="num-head">'
            f'<p class="num-concept">{esc(row["concept"])}'
            f'<span class="num-meta">{esc(meta)}</span></p>'
            f'{badge(row["verdict"])}</div>'
            f'<p class="num-values">{hl_numbers(row["value_by_repo"])}</p>'
            f'<p class="num-src">Source: {esc(row["source_and_vintage"])}</p>'
            f"{note}</li>"
        )

    html_block(f'<ul class="nums">{"".join(items)}</ul>')
    count_line(f"{len(shown)} of {len(rows)} shared numbers shown.")


def render_differences(findings: list[dict], agreements: list[dict]) -> None:
    html_block(section(
        "differences",
        "04 — Differences",
        "Where the repos disagree",
        "Each finding keeps every repo's value, the file it came from, and the "
        "vintage behind it, so whichever number you quote can be defended.",
    ))

    verdict = st.pills(
        "Show",
        ["All", "Needs attention", "Coverage gaps"],
        default="All",
        key="dif_verdict",
    )

    def keep(finding: dict) -> bool:
        if verdict == "Needs attention":
            return finding["kind"] in ATTENTION
        if verdict == "Coverage gaps":
            return finding["kind"] in GAPS
        return True

    shown = sorted(
        [f for f in findings if keep(f)],
        key=lambda f: VERDICT_ORDER.index(f["kind"]) if f["kind"] in VERDICT_ORDER else 99,
    )

    if shown:
        blocks = []
        for finding in shown:
            rows = "".join(
                "<tr>"
                f'<td>{esc(r["repo"])}</td>'
                f'<td>{esc(r["file"])}</td>'
                f'<td>{esc(r["value"])}</td>'
                f'<td>{esc(r["vintage"])}</td>'
                "</tr>"
                for r in finding["rows"]
            )
            body = ""
            if rows:
                body += (
                    '<div class="f-scroll"><table class="f-table"><thead><tr>'
                    "<th>Repo</th><th>File</th><th>Value</th><th>Vintage</th>"
                    f"</tr></thead><tbody>{rows}</tbody></table></div>"
                )
            if finding["verdict"]:
                body += (
                    f'<p class="f-verdict"><strong>Verdict.</strong> '
                    f'{esc(finding["verdict"])}</p>'
                )
            if finding["note"]:
                body += f'<p class="f-note">{esc(finding["note"])}</p>'
            body += f'<p class="f-id">{esc(finding["id"])}</p>'

            count = len(finding["rows"])
            meta = f"{count} repo{'s' if count != 1 else ''}" if count else ""
            blocks.append(
                '<details class="finding">'
                "<summary>"
                f'{badge(finding["kind"])}'
                f'<span class="f-title">{esc(finding["title"])}</span>'
                f'<span class="f-meta">{esc(meta)}</span>'
                '<span class="chev" aria-hidden="true"></span>'
                "</summary>"
                f'<div class="f-body">{body}</div>'
                "</details>"
            )
        html_block(f'<div class="findings">{"".join(blocks)}</div>')
        count_line(f"{len(shown)} of {len(findings)} findings shown.")
    else:
        html_block('<div class="empty">No finding in this bucket.</div>')

    if agreements:
        items = []
        for item in agreements:
            pairs = "".join(
                f'<span class="pair"><span class="pr">{esc(repo)}</span> '
                f'<span class="pv">{esc(value)}</span></span>'
                for repo, value in item["pairs"]
            )
            items.append(
                f'<li><span class="agree-id">{esc(item["id"])} · {esc(item["year"])}</span>'
                f'<span class="agree-vals">{pairs}</span></li>'
            )
        html_block(
            '<details class="agree">'
            "<summary>"
            f'{len(agreements)} agreements — checked, no action needed'
            '<span class="chev" aria-hidden="true"></span></summary>'
            f'<div class="agree-body"><ul>{"".join(items)}</ul></div>'
            "</details>"
        )


def render_footer(report_available: bool) -> None:
    raw = f"{GITHUB_BASE}/metallurgy-insight-hub/blob/main/outputs/consistency_report.md"
    heading = "Regenerate the check" if report_available else "No report found — run"
    html_block(
        '<footer class="foot">'
        f'<div><p class="foot-k">{esc(heading)}</p>'
        "<code>python src/check_consistency.py</code></div>"
        '<div><p class="foot-k">Full report</p>'
        f'<a href="{esc(raw)}" target="_blank" rel="noopener">'
        "outputs/consistency_report.md ↗</a></div>"
        '<div><p class="foot-k">Source</p>'
        f'<a href="{GITHUB_BASE}/metallurgy-insight-hub" target="_blank" rel="noopener">'
        "metallurgy-insight-hub ↗</a></div>"
        "</footer>"
    )


# --------------------------------------------------------------------------- #
# app
# --------------------------------------------------------------------------- #
def main() -> None:
    st.set_page_config(
        page_title="Metallurgy Insight Hub",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.markdown(f"<style>{load_css()}</style>", unsafe_allow_html=True)

    repos = load_headlines()
    dictionary = load_dictionary()
    report = load_report()
    summary = parse_summary(report)
    findings = parse_findings(report)
    agreements = parse_agreements(report)

    if not summary:  # report missing or unparseable — fall back to the dictionary
        summary = {
            key: sum(1 for d in dictionary if d["verdict"] == key)
            for key in VERDICT_STYLE
        }
        summary = {k: v for k, v in summary.items() if v}

    render_masthead(repos, sum(summary.values()))
    render_overview(summary, repos, len(dictionary))
    render_callout()
    render_headlines(repos)
    render_numbers(dictionary)
    render_differences(findings, agreements)
    render_footer(bool(report))

    if not report:
        st.warning(
            "No consistency report found. Run `python src/check_consistency.py` "
            "from the hub root to generate outputs/consistency_report.md."
        )


if __name__ == "__main__":
    main()
