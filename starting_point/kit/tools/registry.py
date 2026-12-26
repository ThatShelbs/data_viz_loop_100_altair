"""results/REGISTRY.md: every chart type and insight used so far, generated from the ledger."""

from collections import Counter

from tools.common import FAMILIES, LEDGER, RESULTS, read_csv


def build() -> None:
    rows = read_csv(LEDGER)
    count = Counter(r["chart_family"] for r in rows)
    text = [
        "# Registry",
        "",
        "Generated from `ledger.csv`. Every chart type and insight here is retired.",
        "",
    ]
    votes = {
        k: Counter(r[k] for r in rows if r[k]) for k in ("best_prior_insight", "best_prior_chart")
    }
    for k, v in votes.items():
        top = ", ".join(f"{int(n):03d} ({c})" for n, c in v.most_common(6)) or "none yet"
        text += [f"Named {k.replace('_', ' ')} by later competitors (votes): {top}.", ""]
    text += ["Families so far: " + ", ".join(f"{f} {count[f]}" for f in FAMILIES) + ".", ""]
    for r in rows:
        text += [
            f"## {int(r['round']):03d} {r['chart_type']}",
            "",
            f"- Family: {r['chart_family']}",
            f"- Form: {r['signature']}",
            f"- Insight: {r['insight_headline']}",
            f"- Builds on: {r['builds_on'].replace(';', ', ') or 'nothing'}",
            "",
        ]
    (RESULTS / "REGISTRY.md").write_text("\n".join(text), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    build()
