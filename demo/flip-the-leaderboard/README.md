# Flip the Leaderboard

A browser demo for the two frozen SWE-bench panels in this repository. Download [the standalone HTML](https://raw.githubusercontent.com/trentmeta/leaderboard-stress-test/main/demo/flip-the-leaderboard/dist/index.html) and open it locally. The demo runs offline and does not call models.

| Frozen panel | Original leader | Smallest outright flip |
|---|---|---|
| Multilingual | Gemini 3 Flash, 218/300 vs. Claude Opus 4.6 at 216/300 | Remove Gson (9 tasks): Claude 212/291, Gemini 210/291 |
| Verified | Claude Opus 4.5 (high), 384/500 vs. MiniMax 2.5 (high) and Gemini 3 Flash (high) at 379/500 each | No single repo flips the winner. Remove Requests and scikit-learn (40 tasks): MiniMax 347/460, Claude 346/460 |

**Find the smallest flip** searches one whole repository first, then two if needed. It minimizes repository count, then number of tasks removed; exact ties in those criteria are broken by lexicographic repository IDs. A flip requires a different unique leader. **Download receipt** records the selections, counts, run paths, and Git blob IDs. The manual controls let you try other subsets.

## Replay

From this directory:

```sh
node test.cjs       # scoring and search tests, no npm install
python3 verify.py   # independent exhaustive check against the aggregates
python3 build.py    # regenerate dist/index.html
```

The independent check reports 90 outright flips (2 single-repo and 88 two-repo) for Multilingual, and 3 (all two-repo) for Verified. To check against the original task outcomes rather than these bundled aggregates, see [the root replay instructions](../../README.md#reproduce).

Both panels are fixed February 2026 cohorts from [SWE-bench/experiments at 40f164d](https://github.com/SWE-bench/experiments/tree/40f164d5b8f1d249bf95a6df8b74b577fd8e519d/evaluation), with 11 model runs on identical task IDs within each panel. Retained tasks count equally. No answers were changed or rerun. This is a sensitivity check on those archives, not a current ranking, a statistical confidence claim, or a minimum over arbitrary task removals.

Project direction: Trent (trentmeta). Analysis, implementation, and writing were AI-assisted. Thanks to the SWE-bench team and submission authors for the public benchmark artifacts. The demo does not imply their endorsement.
