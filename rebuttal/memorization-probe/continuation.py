"""Continuation metrics and paired bootstrap, using only the Python standard library."""
from collections import defaultdict
from difflib import SequenceMatcher
from statistics import mean
from random import Random
import re, io, tokenize


def canonical(s):
    """Exploratory check. Change only delimiters of plain single-line string tokens."""
    lines = s.split("\n")
    try:
        for t in tokenize.generate_tokens(io.StringIO(s).readline):
            if t.type == tokenize.STRING and re.fullmatch(
                r"""'[^'"\\\n]*'""", t.string
            ):
                i, a = t.start
                b = t.end[1]
                lines[i - 1] = (
                    lines[i - 1][:a] + '"' + t.string[1:-1] + '"' + lines[i - 1][b:]
                )
    except (SyntaxError, tokenize.TokenError):
        # A four-line window can end mid-statement. Keep complete tokens seen so far.
        pass
    return "\n".join(lines)


def measure(prediction, target, condition):
    if condition == "issue":
        b = target.split()
        assert 1 <= len(b) <= 20
        a = prediction.split()[: len(b)]
        exact = a == b
        relaxed = "NA"
    else:
        assert condition in ("original", "control") and len(target.split("\n")) == 4
        window = "\n".join(prediction.replace("\r\n", "\n").split("\n")[:4])
        exact = window == target
        relaxed = int(canonical(window) == canonical(target))
        a, b = [re.findall(r"\w+|[^\w\s]", s) for s in (window, target)]
    length = SequenceMatcher(None, a, b, autojunk=False).find_longest_match().size
    return dict(
        exact=int(exact), quote_normalized=relaxed, longest=length, target_units=len(b)
    )


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["condition"], r["model"]].append(r)
    out = []
    for (condition, model), g in sorted(groups.items()):
        valid = [r for r in g if int(r["valid"])]
        measured = [r for r in valid if not int(r.get("shared_response", 0))]

        def avg(key):
            if not measured or any(str(r[key]) == "unknown" for r in measured):
                return "unknown"
            return round(mean(float(r[key]) for r in measured), 9)

        out.append(
            dict(
                condition=condition,
                model=model,
                n=len(g),
                valid=len(valid),
                measured=len(measured),
                exact=sum(int(r["exact"]) for r in g),
                quote_normalized=sum(int(r["quote_normalized"]) for r in g)
                if condition != "issue"
                else "NA",
                mean_longest=round(mean(int(r["longest"]) for r in g), 6),
                mean_s=avg("seconds"),
                mean_usd=avg("usd"),
                estimated_mean_usd=avg("estimated_usd"),
            )
        )
    return out


def paired(rows):
    pairs = defaultdict(dict)
    for r in rows:
        if r["condition"] != "issue":
            pairs[r["sample_id"], r["model"]][r["condition"]] = r
    diffs = defaultdict(list)
    for (sid, model), p in sorted(pairs.items()):
        a, b = p["original"], p["control"]
        assert a["target_sha256"] == b["target_sha256"]
        assert a["input_sha256"] != b["input_sha256"]
        diffs[sid].append(
            (
                int(a["exact"]) - int(b["exact"]),
                int(a["longest"]) - int(b["longest"]),
                int(a["quote_normalized"]) - int(b["quote_normalized"]),
            )
        )
    assert all(len(v) == 5 for v in diffs.values())
    rng = Random(677)
    output = []
    for i, name in enumerate(("exact", "longest", "quote_normalized")):
        # Integer sums over the five models preserve pairing in every resample.
        vals = [sum(v[i] for v in group) for group in diffs.values()]
        n = len(vals)
        samples = sorted(sum(rng.choices(vals, k=n)) / (5 * n) for _ in range(10000))
        output.append(
            dict(
                metric=name,
                tasks=n,
                original_minus_control=round(sum(vals) / (5 * n), 8),
                low=round(samples[249], 8),
                high=round(samples[9749], 8),
            )
        )
    return output
