"""Independent, deliberately slow reference: re-filter original rows for every removal."""
import itertools
import json
from pathlib import Path
from fractions import Fraction
import sys

def check(panel, output):
    models = panel['models']
    rows = panel['instances']
    groups = sorted({r['group'] for r in rows})
    for method, report in output['methods'].items():
        initial = None
        for k, level in enumerate(report['deletion_levels']):
            if level['status'] != 'tested':
                continue
            total = flips = ties = preserved = new_unique = 0
            examples = {}
            for removed in itertools.combinations(groups, k):
                retained = [r for r in rows if r['group'] not in removed]
                slices = ([retained] if method == 'task_weighted' else
                          [[r for r in retained if r['group'] == g] for g in groups if g not in removed])
                scores = {m: sum(Fraction(sum(r['outcomes'][m] for r in s), len(s)) for s in slices)/len(slices) for m in models}
                leaders = tuple(sorted(m for m in models if scores[m] == max(scores.values())))
                if initial is None:
                    initial = leaders
                    assert leaders == tuple(sorted(report['baseline']['leaders']))
                total += 1
                if len(leaders) > 1:
                    tag = 'tie'
                    ties += 1
                elif len(initial) > 1:
                    tag = 'unique_after_baseline_tie'
                    new_unique += 1
                elif leaders != initial:
                    tag = 'unique_flip'
                    flips += 1
                else:
                    tag = 'unique_preserved'
                    preserved += 1
                examples[removed] = (tag, leaders)
            c = level['counts']
            assert (c['tested'], c['unique_flip'], c['tie'], c['unique_preserved'], c['unique_after_baseline_tie']) == (
                total, flips if len(initial)==1 else None, ties, preserved if len(initial)==1 else None,
                new_unique if len(initial)>1 else None)
            for tag, witness in level['witnesses'].items():
                if witness:
                    assert examples[tuple(witness['removed'])] == (tag, tuple(sorted(witness['leaders'])))
    print(f"Independent raw-row check passed: {len(rows)} tasks, {len(groups)} groups")

if __name__ == '__main__':
    check(*(json.loads(Path(f).read_text()) for f in sys.argv[1:]))
