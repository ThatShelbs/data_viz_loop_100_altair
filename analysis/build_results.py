"""Write results/RESULTS.md and README.md from the ledger, the scores and Agent 101's essay.

uv run python -m analysis.build_results
"""

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"


def image(n: int) -> str:
    return next((ROOT / "charts").glob(f"{n:03d}_*.png")).name


def cell(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def table(rows: list[dict], score: str) -> str:
    out = ["| Rank | Round | Chart type | Insight | Score |", "|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        n = r["round"]
        out.append(
            f"| {i} | [{n:03d}](../charts/{image(n)}) | {cell(r['chart_type'])} | {cell(r['insight_headline'])} | {r[score]:.2f} |"
        )
    return "\n".join(out)


def gallery(d: pd.DataFrame) -> str:
    out = []
    for i in range(0, len(d), 2):
        pair = [r for _, r in d.iloc[i : i + 2].iterrows()]
        cells = [
            f'<td width="50%" valign="top"><a href="../rounds/round_{r["round"]:03d}/"><img src="../charts/{image(r["round"])}" alt="{r["chart_type"]}"></a><br><b>{r["round"]:03d} {r["chart_type"]}</b><br>{r["insight_headline"]}</td>'
            for r in pair
        ]
        out.append("<tr>" + "".join(cells) + "</tr>")
    return "<table>\n" + "\n".join(out) + "\n</table>"


def main() -> None:
    d = pd.read_csv(RES / "scores" / "merged.csv").sort_values("round")
    s = json.loads((RES / "analysis" / "stats.json").read_text(encoding="utf-8"))
    part = lambda name: (ROOT / "analysis" / "text" / name).read_text(encoding="utf-8").strip()  # noqa: E731
    essay = (RES / "AGENT_101.md").read_text(encoding="utf-8").strip()
    essay = "\n".join(("##" + x) if x.startswith("#") else x for x in essay.splitlines())
    boards = {k: table(s[f"top_{k}"], k) for k in ("overall", "insight", "chart")}
    doc = f"""# Results: 100 agents, one dataset, 100 charts

{part("intro.md")}

## Gallery

Click a chart for its folder: script, insight, facts and recreation prompt. Flat image files are in [`charts/`](../charts/).

{gallery(d)}

## Leaderboards

Mean of three blind judges per round. Each score averages four criteria from 1 to 5; overall is the mean of insight and chart.

### Overall

{boards["overall"]}

### Best insights

{boards["insight"]}

### Best charts

{boards["chart"]}

## How the chain evolved

{part("trends.md")}

## Agent 101's essay

{essay}

## Method and limits

{part("method.md")}

## Reproduce

```powershell
uv sync
```

```powershell
uv run python run_all.py
```

This rebuilds the data from `data/raw/`, re-runs all 100 charts and compares each with the committed SVG, recomputes the metrics and the analysis, and rewrites this page. It stops with an error if any round no longer reproduces. To play the game again from the same starting point, see [`starting_point/`](../starting_point/README.md).
"""
    (RES / "RESULTS.md").write_text(doc, encoding="utf-8", newline="\n")
    rows = ["| # | Chart | Insight | Family | Overall |", "|---|---|---|---|---|"]
    for r in d.itertuples():
        rows.append(
            f"| [{r.round:03d}](rounds/round_{r.round:03d}/) | [{cell(r.chart_type)}](charts/{image(r.round)}) | {cell(r.insight_headline)} | {r.chart_family} | {r.overall:.2f} |"
        )
    readme = part("readme.md").replace("{{ROUNDS}}", "\n".join(rows))
    (ROOT / "README.md").write_text(readme + "\n", encoding="utf-8", newline="\n")
    print(f"RESULTS.md and README.md written, {len(d)} rounds")


if __name__ == "__main__":
    main()
