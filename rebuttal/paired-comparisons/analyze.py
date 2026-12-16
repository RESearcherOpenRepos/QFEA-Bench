"""Rebuild the RQ1 resolution comparisons from the 117-task release (stdlib only)."""
import csv
import hashlib
import json
import time
from datetime import datetime, timezone
from itertools import combinations
from math import comb, exp
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
DATA = ROOT / "rq/rq1/results/current"
N = 117
AGENTS = ("mini-swe", "openhands", "autocoderover")
MODELS = ("gpt-5.5", "glm-5.2", "gemini-3-flash-preview", "deepseek-v4-pro", "deepseek-v4-flash")
OVERHEAD = dict(avg_valid_attempt_seconds="unknown", avg_valid_attempt_usd="unknown")


def write_csv(name, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def exact_mcnemar(b, c):
    """Two-sided conditional binomial test on discordant pairs."""
    d = b + c
    return min(1., 2 * sum(comb(d, i) for i in range(min(b, c) + 1)) / 2**d)


def holm(rows, key="p_exact"):
    upper = 0.
    for i, row in enumerate(sorted(rows, key=lambda r: r[key])):
        upper = max(upper, min(1., (len(rows) - i) * row[key]))
        row.update(p_holm=upper, significant_holm=upper <= .05)


def model_omnibus(solved, agent):
    """Cochran's Q for five matched model outcomes per task, Table 2 main column."""
    groups = [solved[agent, m, 100] for m in MODELS]
    k = len(groups)
    assert k == 5  # The chi-square survival function below uses four df.
    totals = list(map(len, groups))
    # Tasks unresolved by every model contribute zero to the denominator.
    counts = [sum(sid in g for g in groups) for sid in set.union(*groups)]
    denom = sum(x * (k - x) for x in counts)
    if not denom:
        raise ValueError("Cochran's Q requires at least one discordant task")
    q = (k - 1) * (k * sum(x*x for x in totals) - sum(totals)**2) / denom
    return dict(agent=agent, cap=100, tasks=N, models=k,
                discordant_tasks=sum(0 < x < k for x in counts),
                **{"resolved_" + m: x for m, x in zip(MODELS, totals)},
                q=q, df=k-1, p_chi2=exp(-q/2) * (1+q/2), **OVERHEAD)


def bootstrap_ci(b, c, n=N):
    """Percentiles of paired differences, enumerated without Monte Carlo error."""
    # Each draw contributes -1 (c), 0 (ties) or +1 (b).
    mass = [1]
    for _ in range(n):
        next_mass = [0] * (len(mass) + 2)
        for i, weight in enumerate(mass):
            next_mass[i] += c * weight
            next_mass[i + 1] += (n - b - c) * weight
            next_mass[i + 2] += b * weight
        mass = next_mass
    total = n**n
    assert sum(mass) == total
    assert sum(i*w for i, w in enumerate(mass, -n)) == (b-c)*total
    def quantile(k):
        acc = 0
        for value, weight in enumerate(mass, -n):
            acc += weight
            if acc * 40 >= k * total:
                return 100 * value / n
    return quantile(1), quantile(39)


def exact_gain_ci(k, n=N):
    """Clopper-Pearson interval for the share resolved only after step 30."""
    def lower(x):
        if x == 0:
            return 0.
        lo, hi = 0., 1.
        for _ in range(60):
            p = (lo + hi) / 2
            tail = sum(comb(n, j)*p**j*(1-p)**(n-j) for j in range(x, n+1))
            if tail < .025:
                lo = p
            else:
                hi = p
        return (lo + hi) / 2
    return 100*lower(k), 100*(1-lower(n-k))


def load(hashes):
    def read(path):
        raw = path.read_bytes()
        hashes[str(path.relative_to(ROOT))] = hashlib.sha256(raw).hexdigest()
        return raw.decode("utf-8")
    metrics = json.loads(read(DATA / "recorded_agent_metrics.json"))["settings"]
    table = list(csv.DictReader(read(DATA / "rq1_step_cap_main_table.csv").splitlines()))
    assert len(table) == 15
    ids, solved, outcomes = None, {}, []
    for row in table:
        a, m, run = (row[key] for key in ("agent", "model", "run_id"))
        records = json.loads(read(DATA / "evaluations" / f"{a}_{run}.json"))["results"]
        tasks = {r["instance_id"]:r for r in records}
        logs = metrics[f"{a}/{run}"]
        if ids is None:
            ids = set(tasks)
        assert len(records) == len(ids) == int(row["total"]) == N
        assert set(tasks) == ids == set(logs)
        for cap in (100, 30):
            solved[a,m,cap] = set()
        for sid in sorted(ids):
            r, log = tasks[sid], logs[sid]
            assert isinstance(r["resolved"], bool)
            if r["resolved"]:
                assert r["agent_submitted"] and 0 < log["steps"] <= 100
                solved[a,m,100].add(sid)
                if log["steps"] <= 30:
                    solved[a,m,30].add(sid)
            outcomes.append(dict(instance_id=sid, agent=a, model=m,
                                 resolved_100=int(sid in solved[a,m,100]),
                                 resolved_30=int(sid in solved[a,m,30])))
        for cap in (100, 30):
            count = len(solved[a,m,cap])
            assert count == int(row[f"{cap}_resolved"])
            assert abs(count/N - float(row[f"{cap}_resolved_rate"])) < 1e-12
    assert len(solved) == 30 and len(outcomes) == 1755
    return solved, outcomes


def compare(solved, left, right):
    a, b = solved[left], solved[right]
    wins, losses = len(a-b), len(b-a)
    low, high = bootstrap_ci(wins, losses)
    return dict(contrast="agent" if left[0] != right[0] else "model",
                cap=left[2], agent_a=left[0], model_a=left[1], agent_b=right[0], model_b=right[1],
                tasks=N, resolved_a=len(a), resolved_b=len(b), both=len(a & b),
                a_only=wins, b_only=losses, neither=N-len(a | b),
                difference_pp=100*(wins-losses)/N, ci95_low_pp=low, ci95_high_pp=high,
                p_exact=exact_mcnemar(wins, losses), **OVERHEAD)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O to keep the input checks enabled.")
    start = time.monotonic()
    begin = datetime.now(timezone.utc).isoformat()
    hashes = {}
    solved, outcomes = load(hashes)
    comparisons, gains = [], []
    for cap, agents in ((100, AGENTS), (30, AGENTS[:2])):
        for a,b in combinations(agents, 2):
            for m in MODELS:
                comparisons.append(compare(solved, (a,m,cap), (b,m,cap)))
        for a in agents:
            for m,l in combinations(MODELS, 2):
                comparisons.append(compare(solved, (a,m,cap), (a,l,cap)))
    assert len(comparisons) == 70
    holm(comparisons)
    omnibus = [model_omnibus(solved, a) for a in AGENTS]
    holm(omnibus, "p_chi2")
    # Retain the original all-pairs Holm adjustment even in the focused tables.
    vs_acr = [r for r in comparisons if r["cap"] == 100 and
              r["contrast"] == "agent" and r["agent_b"] == "autocoderover"]
    by_model = [r for r in comparisons if r["cap"] == 100 and r["contrast"] == "model"]
    assert len(vs_acr) == 10 and len(by_model) == 30
    write_csv("agents_vs_acr.csv", vs_acr)
    write_csv("models_within_agent.csv", by_model)
    write_csv("cochran_q.csv", omnibus)
    for a in AGENTS[:2]:
        for m in MODELS:
            full, early = solved[a,m,100], solved[a,m,30]
            assert early <= full
            k = len(full - early)
            low, high = exact_gain_ci(k)
            gains.append(dict(agent=a, model=m, tasks=N, resolved_30=len(early),
                              resolved_100=len(full), gained=k, lost=0, gain_pp=100*k/N,
                              ci95_low_pp=low, ci95_high_pp=high, **OVERHEAD))
    write_csv("task_outcomes.csv", outcomes)
    write_csv("contrasts.csv", comparisons)
    write_csv("budget_gains.csv", gains)
    audit = dict(input_sha256=hashes, tasks=N, historical_task_settings=len(outcomes),
                 table2_resolution_cells_verified=30, paired_tests=len(comparisons),
                 pairwise_holm_family_size=len(comparisons), alpha=.05,
                 omnibus_holm_family_size=len(omnibus), nested_cap_contrasts=len(gains),
                 historical=dict(elapsed_seconds="unknown", concurrency="unknown",
                     model_calls="unknown", retries="unknown", failed_attempts="unknown",
                     total_usd="unknown", **OVERHEAD),
                 local=dict(start_utc=begin, end_utc=datetime.now(timezone.utc).isoformat(),
                     elapsed_seconds=time.monotonic()-start, concurrency=1,
                     model_calls=0, failed_model_calls=0, retries=0, model_cost_usd=0))
    (OUT / "audit.json").write_text(json.dumps(audit, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
