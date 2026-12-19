"""Optional independent floating-point LP verification (requires SciPy).

Gains and first thresholds are read independently from raw paired outcomes.
Production CLI uses exact Fraction arithmetic; no SciPy runtime dependency.
"""
import json
from fractions import Fraction
from pathlib import Path
import sys
from scipy.optimize import linprog
import numpy as np

def verify(panel, cert, relative_cap):
    grouped = {}
    for row in panel['instances']:
        grouped.setdefault(row['group'], []).append(row['outcomes'])
    models = panel['models']
    sizes = np.array([len(rs) for rs in grouped.values()])
    weights = sizes / sum(sizes)
    rates = {m: np.array([sum(r[m] for r in rs)/len(rs) for rs in grouped.values()]) for m in models}
    n = len(sizes)
    incumbent = max(models, key=lambda m: weights @ rates[m])
    assert incumbent == cert['leader']
    low = weights * (max(0, 1-relative_cap) if relative_cap is not None else 0)
    high = np.minimum(1, weights * (1+relative_cap)) if relative_cap is not None else np.ones(n)
    bounds = list(zip(np.zeros(n), high-weights)) + list(zip(np.zeros(n), weights-low))
    comparisons = 0
    for rec in cert['per_competitor']:
        d = rates[incumbent] - rates[rec['competitor']]
        signed = np.r_[d,-d]
        mass = np.r_[np.ones(n),-np.ones(n)][None,:]
        worst = linprog(signed, A_eq=mass,b_eq=[0],bounds=bounds,method='highs')
        assert worst.success and (weights @ d + worst.fun < -1e-8) == rec['strict_reversal_possible']
        check = linprog(np.ones(2*n)/2, A_ub=signed[None,:], b_ub=[-(weights @ d)], A_eq=mass, b_eq=[0],bounds=bounds,method='highs')
        claimed = rec['tie_threshold_tv']
        if claimed is None:
            assert check.status==2, (rec['competitor'],check.message)
        else:
            assert check.success and abs(check.fun-float(Fraction(claimed))) < 1e-8, (rec['competitor'],check.message)
        comparisons += 1
    print(f"Independent numerical LP agrees for {comparisons} pairs; relative_cap={relative_cap}")

if __name__ == '__main__':
    panel, cert = [json.loads(Path(p).read_text()) for p in sys.argv[1:3]]
    verify(panel, cert, float(Fraction(sys.argv[3])) if len(sys.argv)>3 else None)
