"""Phase 3: open the brief and build the blind pack.  uv run python -m tools.blind_pack

judging/brief.md                      the brief, now open
judging/blind/<id>/chart.png, insight.md   no round numbers, no "Builds on"
judging/batches/pass_K_batch_BB.json  ten ids each; three random partitions of the 100
judging/recreate/<id>/prompt.md       ten rounds drawn for the recreation audit
sealed/blind_key.csv                  id -> round; judges never see it
"""

import csv
import json
import random
import re
import shutil

from tools.common import LEDGER, ROOT, load_json, read_csv, round_dir

SEED = 20261223
OUT = ROOT / "judging"


def blind(text: str) -> tuple[str, bool]:
    """Drop the lineage section, then any sentence that still mentions a round."""
    text = re.sub(r"(?ims)^#+\s*builds on\b.*?(?=^#+\s|\Z)", "", text)
    mention = r"\brounds?\s+\d|\bround_\d|\b(?:earlier|previous|prior) (?:round|chart|competitor)"
    hit = bool(re.search(mention, text, re.I))
    if hit:
        lines = []
        for line in text.splitlines():
            parts = re.split(r"(?<=[.;!?])\s+", line)
            lines.append(" ".join(p for p in parts if not re.search(mention, p, re.I)))
        text = "\n".join(lines)
    return text.strip() + "\n", hit


def main() -> None:
    rng = random.Random(SEED)
    rounds = [int(r["round"]) for r in read_csv(LEDGER)]
    assert len(rounds) == 100, f"{len(rounds)} rounds accepted, not 100"
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "batches").mkdir(parents=True)
    shutil.copyfile(ROOT / "sealed" / "judging_brief.md", OUT / "brief.md")
    ids = [f"{v:04x}" for v in rng.sample(range(0x1000, 0xFFFF), 100)]
    key = dict(zip(ids, rounds))
    edited = 0
    for i, n in key.items():
        target = OUT / "blind" / i
        target.mkdir(parents=True)
        shutil.copyfile(round_dir(n) / "chart.png", target / "chart.png")
        text, hit = blind((round_dir(n) / "insight.md").read_text(encoding="utf-8"))
        edited += hit
        (target / "insight.md").write_text(text, encoding="utf-8", newline="\n")
    for k in (1, 2, 3):
        order = rng.sample(ids, 100)
        for b in range(10):
            path = OUT / "batches" / f"pass_{k}_batch_{b + 1:02d}.json"
            path.write_text(json.dumps(order[b * 10 : b * 10 + 10]), encoding="utf-8")
    audit = rng.sample(ids, 10)
    for i in audit:
        target = OUT / "recreate" / i
        target.mkdir(parents=True)
        shutil.copyfile(round_dir(key[i]) / "prompt.md", target / "prompt.md")
    with (ROOT / "sealed" / "blind_key.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["id", "round", "recreated"])
        writer.writerows([i, n, i in audit] for i, n in key.items())
    print(json.dumps({"seed": SEED, "recreate": audit, "insights_with_round_mentions_cut": edited}))
    assert load_json(OUT / "batches" / "pass_1_batch_01.json")


if __name__ == "__main__":
    main()
