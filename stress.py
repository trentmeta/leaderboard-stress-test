#!/usr/bin/env python3
"""Audit leaderboard sensitivity with complete paired binary outcome data."""
import argparse
from fractions import Fraction
from itertools import combinations
import json
from math import lcm
import sys


def parse(data):
    models, rows = data.get("models"), data.get("instances")
    valid_name = lambda x: isinstance(x, str) and bool(x.strip())
    if (not isinstance(models, list) or len(models) < 2
            or not all(map(valid_name, models)) or len(set(models)) != len(models)):
        raise ValueError("need two or more distinct model names")
    if not isinstance(rows, list) or not rows:
        raise ValueError("no instance rows")
    groups, seen = {}, set()
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError(f"invalid row {i}")
        ident, group, out = (row.get(k) for k in ("id", "group", "outcomes"))
        if not valid_name(ident) or ident in seen or not valid_name(group):
            raise ValueError(f"row {i}: need unique task ID and explicit group")
        seen.add(ident)
        if (not isinstance(out, dict) or set(out) != set(models)
                or any(type(v) is not bool for v in out.values())):
            raise ValueError(f"row {i}: incomplete paired boolean outcomes")
        n, wins = groups.setdefault(group, [0, [0] * len(models)])
        groups[group][0] = n + 1
        for j, model in enumerate(models):
            wins[j] += out[model]
    return models, groups


def winners(models, scores):
    top = max(scores)
    return [m for m, s in zip(models, scores) if s == top]


def analyze(data, bound=2):
    if type(bound) is not int or bound not in (0, 1, 2):
        raise ValueError("max-delete must be 0, 1 or 2")
    if not isinstance(data, dict):
        raise ValueError("input must be an object")
    models, groups = parse(data)
    labels = sorted(groups)
    units = lcm(*(g[0] for g in groups.values()))
    n = sum(g[0] for g in groups.values())
    weights = {"task_weighted": {k: groups[k][1] for k in labels},
               "equal_group": {k: [i * (units // groups[k][0]) for i in groups[k][1]]
                               for k in labels}}
    results = {}
    for mode, weight in weights.items():
        totals = [sum(v[j] for v in weight.values()) for j in range(len(models))]
        den = n if mode == "task_weighted" else units * len(labels)
        base = winners(models, totals)
        baseline = {"leaders": base, "scores": {
            model: {"score": str(Fraction(s, den)), "rank": 1 + sum(z > s for z in totals)}
            for model, s in zip(models, totals)}}
        levels, minflip = [], None
        for d in range(bound + 1):
            counts = {"tested": 0, "unique_flip": 0 if len(base) == 1 else None,
                      "tie": 0, "unique_preserved": 0 if len(base) == 1 else None,
                      "unique_after_baseline_tie": 0 if len(base) > 1 else None}
            evidence = {"unique_flip": None, "tie": None,
                        "unique_after_baseline_tie": None}
            if d < len(labels):
                for drops in combinations(labels, d):
                    top = winners(models, [s - sum(weight[k][i] for k in drops)
                                          for i, s in enumerate(totals)])
                    counts["tested"] += 1
                    if len(top) > 1:
                        outcome = "tie"
                    elif len(base) > 1:
                        outcome = "unique_after_baseline_tie"
                    elif top == base:
                        outcome = "unique_preserved"
                    else:
                        outcome = "unique_flip"
                        if minflip is None:
                            minflip = d
                    counts[outcome] += 1
                    if outcome in evidence and evidence[outcome] is None:
                        evidence[outcome] = {"removed": list(drops), "leaders": top}
            levels.append({"deletions": d, "status": "tested" if counts["tested"] else "unable_to_test_empty_remainder",
                           "counts": counts, "witnesses": evidence})
        results[mode] = {"baseline": baseline, "deletion_levels": levels,
                         "minimum_unique_flip_deletions": minflip,
                         "unique_flip_defined": len(base) == 1}
    return {"status": "tested", "instances": n, "groups": len(labels), "models": models,
            "max_delete": bound, "methods": results}


def unique_object(items):
    output = {}
    for k, v in items:
        if k in output:
            raise ValueError(f"duplicate JSON key: {k}")
        output[k] = v
    return output


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("--max-delete", type=int, choices=(0, 1, 2), default=2)
    a = p.parse_args()
    try:
        if a.input == "-":
            panel = json.load(sys.stdin, object_pairs_hook=unique_object)
        else:
            with open(a.input, encoding="utf-8") as f:
                panel = json.load(f, object_pairs_hook=unique_object)
        r = analyze(panel, a.max_delete)
    except (ValueError, OSError, RecursionError) as error:
        print(json.dumps({"status": "unable_to_test", "reason": str(error)}))
        return 2
    print(json.dumps(r, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
