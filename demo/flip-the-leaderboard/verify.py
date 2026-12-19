from itertools import combinations
import json
from pathlib import Path

def winners(totals):
    return [i for i, n in enumerate(totals) if n == max(totals)]

panels = json.loads(Path(__file__).with_name('panels.json').read_text())
expected = {'multilingual': (1, 9, ('google__gson',)), 'verified': (2, 40, ('psf__requests','scikit-learn__scikit-learn'))}
for p in panels:
    data = p['groups']
    tasks, *counts = map(sum, zip(*data.values()))
    leader, = winners(counts)
    possibilities = []
    for k in (1, 2):
        for mask in combinations(sorted(data), k):
            deleted, *solves = map(sum, zip(*(data[name] for name in mask)))
            if deleted == tasks:
                continue
            winner = winners([s-d for s,d in zip(counts, solves)])
            if len(winner)==1 and winner[0]!=leader:
                possibilities.append((k, deleted, mask))
    result = min(possibilities)
    assert result == expected[p['panel']]
    print(f"{p['panel']}: {tasks} tasks; original winner {p['models'][leader]['id']}; min {result}; {len(possibilities)} strict flips across all single and double deletions")
