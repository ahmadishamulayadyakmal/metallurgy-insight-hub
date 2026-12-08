"""Data access and report parsing for the Metallurgy Insight Hub.

Everything the dashboard shows is read from files in this repo:

- ``data/headlines.csv`` — one row per business-insight repo.
- ``data/data_dictionary.csv`` — every number the repos share, with a verdict.
- ``outputs/consistency_report.md`` — the generated cross-repo check.

Nothing here harmonises numbers. Where the repos disagree, the disagreement is
returned as a finding, not resolved.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

HUB_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = HUB_DIR / "data"
REPORT_PATH = HUB_DIR / "outputs" / "consistency_report.md"

GITHUB_BASE = "https://github.com/ahmadishamulayadyakmal"

# Theme is assigned by hand from each repo's subject matter — the repos share
# no metadata field for it, so guessing from the slug would be worse.
THEME_BY_REPO: dict[str, str] = {
    "indonesia-nickel-downstream": "Nickel",
    "indonesia-mining-smelter-map": "Nickel",
    "battery-supply-chain-map": "Battery",
    "battery-metals-market": "Battery",
    "ev-battery-demand-forecast": "Battery",
    "china-steel-overview": "Steel",
    "steel-demand-forecast": "Steel",
    "steel-circular-carbon": "Steel",
    "commodity-price-forecasting": "Prices",
}

# verdict key -> (badge class, human label). The badge class maps to the
# colour pair defined in theme.py.
VERDICT_STYLE: dict[str, tuple[str, str]] = {
    "agreement": ("ok", "Agreement"),
    "discrepancy": ("bad", "Discrepancy"),
    "method": ("warn", "Method difference"),
    "definition": ("defi", "Different concepts"),
    "products": ("tension", "Different products"),
    "coverage-gap": ("gap", "Coverage gap"),
    "single-source": ("gap", "Single source"),
    "source-tension": ("tension", "Source tension"),
}

# The dictionary spells its verdicts out; the report uses short keys.
DICTIONARY_VERDICT: dict[str, str] = {
    "Yes": "agreement",
    "No": "discrepancy",
    "Method difference": "method",
    "Different concepts": "definition",
    "Different products": "products",
    "Single source": "single-source",
    "Source tension": "source-tension",
}

# Order shown in the UI: things that could make you quote a wrong number first.
VERDICT_ORDER = [
    "discrepancy",
    "source-tension",
    "method",
    "definition",
    "products",
    "coverage-gap",
    "single-source",
]

FINDING_RE = re.compile(r"^###\s+(?P<rest>.+?)\s*$")
SUMMARY_RE = re.compile(r"^-\s+(?P<key>[\w-]+):\s+\*\*(?P<count>\d+)\*\*", re.M)
AGREEMENT_RE = re.compile(r"^-\s+(?P<id>[^:]+?)\s+\((?P<year>[^)]*)\):\s+(?P<body>.+)$")


def _read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_headlines() -> list[dict]:
    rows = _read_csv(DATA_DIR / "headlines.csv")
    for row in rows:
        row["theme"] = THEME_BY_REPO.get(row["repo"], "Other")
        row["lead"], row["supporting"] = split_headline(row["headline"])
    return rows


def split_headline(headline: str) -> tuple[str, list[str]]:
    """Split a headline into one lead clause and the supporting clauses.

    The repos write their headline as ``fact; fact; fact``. The first clause is
    the number worth scanning for, the rest is context. No numbers are invented
    or re-typed — the clauses are shown exactly as the repo wrote them.
    """
    clauses = [c.strip() for c in headline.split(";") if c.strip()]
    if not clauses:
        return headline.strip(), []
    lead = clauses[0].rstrip(".")
    supporting = [c.rstrip(".") for c in clauses[1:]]
    return lead, supporting


def load_dictionary() -> list[dict]:
    rows = _read_csv(DATA_DIR / "data_dictionary.csv")
    for row in rows:
        row["verdict"] = DICTIONARY_VERDICT.get(row["agree"].strip(), "discrepancy")
        row["verdict_class"], row["verdict_label"] = VERDICT_STYLE[row["verdict"]]
    return rows


def load_report() -> str | None:
    if REPORT_PATH.exists():
        return REPORT_PATH.read_text(encoding="utf-8")
    return None


def parse_summary(text: str | None) -> dict[str, int]:
    """Counts from the report's Summary block (empty dict if unavailable)."""
    if not text:
        return {}
    head = text.split("## Flagged findings")[0]
    return {m.group("key"): int(m.group("count")) for m in SUMMARY_RE.finditer(head)}


def parse_findings(text: str | None) -> list[dict]:
    """One dict per ``### id — title — kind`` block in the report."""
    if not text:
        return []
    flagged = text.split("## Agreements")[0]
    findings: list[dict] = []
    current: dict | None = None

    for raw in flagged.splitlines():
        line = raw.strip()
        heading = FINDING_RE.match(line)
        if heading:
            parts = [p.strip() for p in heading.group("rest").split(" — ")]
            if len(parts) >= 3:
                finding_id, kind = parts[0], parts[-1]
                title = " — ".join(parts[1:-1])
            else:  # unexpected shape — keep the text rather than drop the row
                finding_id, kind, title = line, "discrepancy", heading.group("rest")
            kind = kind if kind in VERDICT_STYLE else "discrepancy"
            current = {
                "id": finding_id,
                "title": title,
                "kind": kind,
                "rows": [],
                "verdict": "",
                "note": "",
            }
            findings.append(current)
            continue

        if current is None or not line:
            continue

        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 4 and cells[0] != "Repo" and not set(cells[0]) <= {"-", ":"}:
                current["rows"].append(
                    {
                        "repo": cells[0],
                        "file": cells[1].strip("`"),
                        "value": cells[2],
                        "vintage": cells[3],
                    }
                )
        elif line.startswith("**Verdict:**"):
            current["verdict"] = line.replace("**Verdict:**", "").strip()
        elif line.startswith("Note:"):
            current["note"] = line[len("Note:"):].strip()

    for finding in findings:
        finding["badge_class"], finding["badge_label"] = VERDICT_STYLE[finding["kind"]]
    return findings


def parse_agreements(text: str | None) -> list[dict]:
    """The report's 'Agreements' bullets, split into repo/value pairs."""
    if not text or "## Agreements" not in text:
        return []
    section = text.split("## Agreements", 1)[1]
    agreements: list[dict] = []
    for raw in section.splitlines():
        match = AGREEMENT_RE.match(raw.strip())
        if not match:
            continue
        pairs = []
        for chunk in match.group("body").split(";"):
            chunk = chunk.strip()
            if ":" in chunk:
                repo, _, value = chunk.partition(":")
                pairs.append((repo.strip(), value.strip()))
        agreements.append(
            {"id": match.group("id").strip(), "year": match.group("year").strip(), "pairs": pairs}
        )
    return agreements
