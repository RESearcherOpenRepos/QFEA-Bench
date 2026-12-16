"""Verify the two temporal comparisons against the published task outcomes."""
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def verify():
    samples = json.loads((ROOT / "benchmark/dataset/samples/index.json").read_text())["samples"]
    ids = {s["sample_id"]: (s["id"], s["repo"]) for s in samples}
    dates = read(HERE / "task_membership.csv")
    assert len(dates) == len(ids) == 117
    assert {r["sample_id"]: (int(r["id"]), r["repo"]) for r in dates} == ids
    merged = {r["sample_id"]: datetime.fromisoformat(r["pr_merged"].replace("Z", "+00:00"))
              for r in dates}
    outcomes = defaultdict(dict)
    for row in read(ROOT / "rq/rq2/results/current/regression_data.csv"):
        task, setting = row["sample_id"], row["setting"]
        assert setting not in outcomes[task] and row["resolved"] in ("0", "1")
        outcomes[task][setting] = int(row["resolved"])
    assert set(outcomes) == set(ids)
    settings = set(next(iter(outcomes.values())))
    assert len(settings) == 15 and all(set(v) == settings for v in outcomes.values())
    for row in dates:
        sid = row["sample_id"]
        assert sum(outcomes[sid].values()) == int(row["resolved_of_15"])
        for year in (2024, 2025):
            cutoff = datetime(year, 1, 1, tzinfo=timezone.utc)
            assert row[f"from_{year}"] == str(merged[sid] >= cutoff)
    results = read(HERE / "resolution_by_time.csv")
    agents = {"pooled", "mini-swe", "openhands", "autocoderover"}
    assert len(results) == 8 and {(int(r["year"]), r["agent"]) for r in results} == {
        (year, a) for a in agents for year in (2024, 2025)}
    for r in results:
        year, agent = int(r["year"]), r["agent"]
        cutoff = datetime(year, 1, 1, tzinfo=timezone.utc)
        chosen = [s for s in settings if agent == "pooled" or s.startswith(agent + "_")]
        assert len(chosen) == (15 if agent == "pooled" else 5)
        groups = {True: [], False: []}
        for sid in sorted(ids):
            groups[merged[sid] >= cutoff].append(sum(outcomes[sid][s] for s in chosen) / len(chosen))
        recent, early = np.array(groups[True]), np.array(groups[False])
        assert (len(recent), len(early)) == (int(r["recent_tasks"]), int(r["early_tasks"]))
        rng = np.random.default_rng(20260925)
        def draws(values):
            return rng.choice(values, (20_000, len(values)), replace=True).mean(axis=1)
        lo, hi = np.quantile(100 * (draws(recent) - draws(early)), [.025, .975], method="lower")
        expected = [float(r[k]) for k in ("recent_rate", "early_rate", "diff_pp", "ci_low_pp", "ci_high_pp")]
        np.testing.assert_allclose([recent.mean(), early.mean(), 100*(recent.mean()-early.mean()), lo, hi],
                                   expected, atol=1e-10, rtol=0)
        if agent == "pooled":
            print(f"{year}: {early.mean():.1%} to {recent.mean():.1%}, 95% CI [{lo:+.1f}, {hi:+.1f}] pp")
    print("Verified all eight temporal comparisons.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable validation.")
    verify()
