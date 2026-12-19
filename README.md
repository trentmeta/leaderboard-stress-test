# Leaderboard Stress Test

How much does changing the mix of repositories change the winner of a coding benchmark? This checker keeps model outcomes fixed and exhaustively removes zero, one, or two whole repositories from a paired panel. It reports outright changes separately from ties. It also scores each remaining repository equally as a separate sensitivity check. It does not infer confidence intervals, causality, contamination, or a model's performance on new repositories.

## Interactive demo: Flip the Leaderboard

[Download the standalone HTML](https://raw.githubusercontent.com/trentmeta/leaderboard-stress-test/main/demo/flip-the-leaderboard/dist/index.html) and open it in a browser. On the frozen Multilingual panel, removing Gson's nine tasks turns Gemini's 218–216 lead into a 212–210 lead for Claude. On Verified, no single repository removal changes the winner. [Demo source, limits and replay commands](demo/flip-the-leaderboard/README.md).

## Reproduce

Python 3, standard library only. The download step requires access to GitHub; the checker and tests run offline. The ZIP contains code, source coordinates, and aggregate outputs, not task-level inputs.

```sh
python3 -m unittest -v test_stress.py
for split in verified multilingual; do
  python3 fetch.py "$split" "$split-panel.json"
  python3 stress.py "$split-panel.json" --max-delete 2 > "$split-result.json"
  diff -u "results/$split.json" "$split-result.json"
  python3 crosscheck.py "$split-panel.json" "$split-result.json"
done
```

For your own panel, pass JSON in the format:

```json
{"models":["A","B"],"instances":[{"id":"task-1","group":"my-repo","outcomes":{"A":true,"B":false}}]}
```

Missing, extra, or non-boolean outcomes are rejected instead of interpreted as failures. Task-weighted means all retained tasks count equally. Equal-group means take the unweighted average of retained per-repository success rates; this can give tiny repositories substantial weight. All rankings are computed with exact rational arithmetic and preserve ties. Deletion counts are enumerations over this panel, not probability estimates. No model calls are made.

## Frozen panels and results

Pinned source: [SWE-bench/experiments at 40f164d](https://github.com/SWE-bench/experiments/tree/40f164d5b8f1d249bf95a6df8b74b577fd8e519d/evaluation). Exact submission IDs are in sources.json. We used all submissions in the same date-prefix/mini-SWE-agent version cohort: Verified on Feb 17 (v2.0.0), Multilingual on Feb 13 (v2.0.0a0), with 11 runs each and identical task IDs within each panel. They are different cohort/configurations; do not compare their absolute scores as language effects. The archive outcomes are taken as recorded and not rerun or independently adjudicated. The checker was piloted on Verified, then its same scoring/removal rules were run on Multilingual.

| Task-weighted metric | Verified | Multilingual |
|---|---:|---:|
| Tasks / repos | 500 / 12 | 300 / 41 |
| Baseline leader | Claude Opus 4.5 (high) | Gemini 3 Flash |
| One-repo outright flips | 0 / 12 | 2 / 41 |
| One-repo ties | 0 / 12 | 2 / 41 |
| Two-repo outright flips | 3 / 66 | 88 / 820 |
| Two-repo ties | 5 / 66 | 68 / 820 |

- Verified: Opus leads MiniMax 384 to 379 on all 500. Without Requests and scikit-learn, MiniMax leads 347 to 346 on 460.
- Multilingual: Gemini leads Opus 4.6 218 to 216 on all 300. Without fmt, Opus leads 210 to 208 on 289. Giving every repository equal weight on the full panel also makes Opus 4.6 the leader.
- Equal-group deletion results, exact rankings and witnesses are in the JSON outputs. The independent crosscheck recomputes scores by refiltering raw rows for each removal, then compares counts and witnesses.

Related work: [SWE-bench issue #623](https://github.com/SWE-bench/SWE-bench/issues/623) shows sensitivity to random task splits; [Vergopoulos et al., ICML 2025](https://proceedings.mlr.press/v267/vergopoulos25a.html) discusses repository concentration. This artifact tests whole-repository sensitivity for two frozen panels; it does not claim a new statistical method, first discovery, or comprehensive prior-art search.

Project direction: Trent (trentmeta). Code, data checks and drafting were AI-assisted. Credit to the SWE-bench team and submission authors for publishing the benchmark and outcome artifacts. No endorsement implied.

## Smallest reweighting that changes the result

Start from the original repository shares (number of tasks in each repo divided by total tasks). Keep the within-repository success rates fixed. The cost is total variation: half the sum of absolute weight changes, equivalently the share of the overall task mix reassigned between repositories. This is continuous reweighting, not adding or deleting individual questions.

| Panel | Smallest reassigned share to tie the incumbent | With each repository weight within ±25% of its original weight |
|---|---:|---:|
| Verified | 1/75 (1.333 percentage points), MiniMax 2.5 High ties Claude Opus 4.5 High | No challenger can tie; minimum lead across all rivals and allowed mixes is 853/462000 (about 0.185 score points) |
| Multilingual | 3/470 (0.638 points), Claude Opus 4.6 ties Gemini 3 Flash | 19/2800 (0.679 points), same challenger |

Unrestricted Verified's witness transfers weight from Requests to seaborn, increasing seaborn's share from 0.4% to 1.733%. Only two tasks estimate its within-repository rates. The capped variant illustrates why the bounds matter; ±25% is an explicitly chosen stress scenario, not a statistical confidence level. For the capped Multilingual result, transfer share from gson to babel (1/240), faker (1/600), and three.js (1/1050). All transfer fractions are in units of the total probability mass. The endpoint is a tie: a strict pairwise reversal may require a slightly larger shift, and a challenger that beats the original winner need not be first among all models. No scoring error, broad capability claim, or sampling inference follows.

```sh
python3 -m unittest -v
for split in verified multilingual; do
  # Requires the corresponding downloaded *-panel.json from above.
  python3 tipping.py "$split-panel.json" > "$split-tip.json"
  python3 tipping.py "$split-panel.json" --relative-cap 1/4 > "$split-tip-cap.json"
  diff -u "results/$split-tipping.json" "$split-tip.json"
  diff -u "results/$split-tipping-cap.json" "$split-tip-cap.json"
  # Optional, independent numerical linear-program cross-check; requires SciPy:
  python3 verify_lp.py "$split-panel.json" "$split-tip.json"
  python3 verify_lp.py "$split-panel.json" "$split-tip-cap.json" 1/4
done
```

**Why this is exact.** For a given challenger let g_j be the incumbent's rate minus the challenger's in repo j. Moving x from i to j changes the lead by −x(g_i−g_j). For a fixed transferred mass, the most advantageous relaxation removes from the highest-g sources (subject to their capacities) and adds to the lowest-g recipients (subject to theirs). This follows by exchanging a positive amount from a less advantageous source or recipient to a better one with spare capacity. As long as marginal gain is positive, the source and recipient ranges cannot overlap: their sorted thresholds are strictly separated. The relaxed optimum is thus a feasible transfer. Once thresholds meet or cross, larger transfers cannot improve the lead. Intersect the resulting piecewise linear gain with the starting lead, then minimize over every challenger. Strict reversal is possible only if some allowed transfer yields a negative final lead. The exact rational algorithm, a separate exact calculation of both panels and a numerical LP provide distinct checks.
