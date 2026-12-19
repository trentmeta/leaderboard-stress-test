"""Exact total-variation threshold for changing a task-weighted winner."""
import argparse
from fractions import Fraction as F
import json
import sys
from stress import parse, unique_object, winners


def tipping(panel, relative_cap=None):
    models, groups = parse(panel)
    ns = {g: v[0] for g,v in groups.items()}
    total = sum(ns.values())
    weights = {g: F(n,total) for g,n in ns.items()}
    win = winners(models,[sum(v[1][i] for v in groups.values()) for i in range(len(models))])
    if len(win)!=1:
        return dict(status="baseline_tied",leaders=win)
    leader=win[0]
    i=models.index(leader)
    cases=[]
    for j,rival in enumerate(models):
        if i==j:
            continue
        gap={g:F(v[1][i]-v[1][j],v[0]) for g,v in groups.items()}
        cap = relative_cap
        supply = {g: weights[g] if cap is None else min(weights[g], cap * weights[g]) for g in groups}
        room = {g: 1-weights[g] if cap is None else min(1-weights[g], cap*weights[g]) for g in groups}
        source = sorted(gap,key=lambda g:(-gap[g],g))
        dest = sorted(gap,key=lambda g:(gap[g],g))
        moves=[]
        si=di=0
        while si<len(source) and di<len(dest):
            g,h=source[si],dest[di]
            if gap[g]<=gap[h]:
                break
            if not supply[g]:
                si+=1
                continue
            if not room[h]:
                di+=1
                continue
            x=min(supply[g],room[h])
            supply[g]-=x
            room[h]-=x
            moves.append((g,h,x,gap[g]-gap[h]))
        rem=sum(weights[g]*gap[g] for g in groups)
        max_gain=sum(x*d for g,h,x,d in moves)
        strict_possible=max_gain>rem
        record=dict(competitor=rival, minimum_group_gap=str(min(gap.values())),
                    strict_reversal_possible=strict_possible)
        if max_gain<rem:
            cases.append(dict(record,status="cannot_tie",tie_threshold_tv=None))
            continue
        tw=weights.copy()
        transfers=[]
        cost=F(0)
        for g,h,x,d in moves:
            if rem==0:
                break
            x=min(x,rem/d)
            rem-=x*d
            cost+=x
            tw[g]-=x
            tw[h]+=x
            transfers.append(dict(source=g,destination=h,mass=str(x)))
        assert rem==0
        assert all(w>=0 for w in tw.values()) and sum(tw.values())==1
        assert sum(tw[g]*gap[g] for g in groups)==0
        assert sum(abs(tw[g]-weights[g]) for g in groups)==2*cost
        assert cap is None or all(abs(tw[g]-weights[g]) <= cap*weights[g] for g in groups)
        cases.append(dict(record,status="tie_reachable",tie_threshold_tv=str(cost),
                          strict_reversal_infimum_tv=str(cost) if strict_possible else None,
                          witness_weights={g:str(w) for g,w in tw.items()},transfers=transfers,
                          receiving_group_size=ns[transfers[0]["destination"]]))
    viable=[r for r in cases if r["tie_threshold_tv"] is not None]
    strict=[r for r in viable if r["strict_reversal_possible"]]
    def best(rows):
        if not rows:
            return None
        return min(rows,key=lambda r:(F(r["tie_threshold_tv"]),r["competitor"]))
    return dict(status="tested",relative_cap=str(relative_cap) if relative_cap is not None else None,leader=leader,baseline_weights={g:str(w) for g,w in weights.items()},
                nearest_loss_of_unique_lead=best(viable),closest_strict_reversal_infimum=best(strict),
                per_competitor=cases,
                scope=("Relative per-group caps on observed weights. " if relative_cap is not None else "Arbitrary probability weights on observed groups; can concentrate mass on tiny groups. ") + "A pairwise strict reversal has an infimum, not a minimum; tied challenger need not be sole winner beyond threshold.")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("--relative-cap", help="maximum fractional change from each baseline group weight (e.g. 1/4)")
    a=p.parse_args()
    try:
        if a.input=="-":
            panel=json.load(sys.stdin,object_pairs_hook=unique_object)
        else:
            with open(a.input,encoding="utf-8") as f:
                panel=json.load(f,object_pairs_hook=unique_object)
        if not isinstance(panel,dict):
            raise ValueError("input must be an object")
        cap = F(a.relative_cap) if a.relative_cap is not None else None
        if cap is not None and cap < 0:
            raise ValueError("relative cap must be nonnegative")
        print(json.dumps(tipping(panel, cap),indent=2))
        return 0
    except (ValueError,OSError,RecursionError,ZeroDivisionError) as e:
        print(json.dumps(dict(status="unable_to_test",reason=str(e))))
        return 2


if __name__=="__main__":
    raise SystemExit(main())
