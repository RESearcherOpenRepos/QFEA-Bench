"""Verify the published three-identifier summaries offline with Python 3."""
import csv
import math
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIELDS = ("issue_number", "pr_number", "merge_sha")
COUNTS = ("valid", *FIELDS, *("answered_" + k for k in FIELDS))


def rows(filename):
    with (HERE / filename).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    scores = rows("scores.csv")
    summary = rows("summary.csv")
    assert len(summary) == len({r["model"] for r in summary}) == 5
    assert len(scores) == len({(r["model"], r["sample_id"]) for r in scores}) == 585
    inputs = {}
    for row in scores:
        assert (
            inputs.setdefault(row["sample_id"], row["prompt_sha256"])
            == row["prompt_sha256"]
        )
        assert 1 <= int(row["attempts"]) <= 3
        for field in FIELDS:
            assert (
                0
                <= int(row[field])
                <= int(row["answered_" + field])
                <= int(row["valid"])
                <= 1
            )
    assert len(inputs) == 117 and len(set(inputs.values())) == 116
    for ref in summary:
        group = [r for r in scores if r["model"] == ref["model"]]
        assert len(group) == int(ref["n"]) == 117
        for k in COUNTS:
            assert sum(int(r[k]) for r in group) == int(ref[k]), (ref["model"], k)
        valid = [r for r in group if int(r["valid"])]
        for src, dst, tol in (
            ("seconds", "mean_s", 0.000056),
            ("usd", "mean_usd", 1e-9),
            ("estimated_usd", "estimated_mean_usd", 1e-9),
        ):
            if not valid or any(r[src] == "unknown" for r in valid):
                assert ref[dst] == "unknown"
            else:
                mean = statistics.mean(float(r[src]) for r in valid)
                assert math.isclose(mean, float(ref[dst]), abs_tol=tol, rel_tol=0)
    print(
        "Verified 5 models x 117 tasks, all three identifier counts, times and costs."
    )


def check_continuations():
    from continuation import summarize, paired, measure

    data = rows("continuation_scores.csv")
    assert (
        len(data)
        == len({(r["model"], r["sample_id"], r["condition"]) for r in data})
        == 1545
    )
    samples = {r["sample_id"] for r in rows("scores.csv")}
    assert set(r["model"] for r in data) == set(r["model"] for r in rows("summary.csv"))
    for condition, n in (("issue", 117), ("original", 96), ("control", 96)):
        group = [r for r in data if r["condition"] == condition]
        assert len(group) == 5 * n and len({r["sample_id"] for r in group}) == n
        assert (
            len(
                {(r["sample_id"], r["target_sha256"], r["input_sha256"]) for r in group}
            )
            == n
        )
        if condition == "issue":
            assert len({r["input_sha256"] for r in group}) == 116
            assert {r["sample_id"] for r in group} == samples
            assert sum(r["field"] == "title" for r in group) == 15
            originals = {
                (r["model"], r["input_sha256"]): r
                for r in group
                if r["shared_response"] == "0"
            }
            assert len(originals) == 580
            assert sum(r["shared_response"] == "1" for r in group) == 5
            for r in group:
                src = originals[r["model"], r["input_sha256"]]
                assert all(
                    src[k] == r[k]
                    for k in r
                    if k not in ("sample_id", "shared_response")
                )
                assert 1 <= int(r["target_units"]) <= 20
        else:
            assert len({r["target_sha256"] for r in group}) == n
        assert {r["sample_id"] for r in group} <= samples
        for row in group:
            assert 0 <= int(row["exact"]) <= int(row["valid"]) <= 1
            assert (
                int(row["exact"]) * int(row["target_units"])
                <= int(row["longest"])
                <= int(row["target_units"])
            )
            assert 1 <= int(row["attempts"]) <= 3
    for name, recomputed in (
        ("continuation_summary.csv", summarize(data)),
        ("paired.csv", paired(data)),
    ):
        assert rows(name) == [
            {k: str(v) for k, v in r.items()} for r in recomputed
        ], name
    assert measure("x y z extra", "x y z", "issue")["exact"] == 1
    assert measure("x Y z", "x y z", "issue")["exact"] == 0
    assert measure("x y", "x y z", "issue")["longest"] == 2
    target = "a\n  b\n\nc"
    assert measure(target + "\nd", target, "original")["exact"] == 1
    assert measure(target.strip()[:-1], target, "control")["exact"] == 0
    print(
        "Verified continuation cohorts, paired targets, counts, time, cost and bootstrap intervals."
    )


if __name__ == "__main__":
    main()
    check_continuations()
