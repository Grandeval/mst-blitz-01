# Minimum Spanning Tree Blitz — Fastest Solver

[![Minimum Spanning Tree Blitz](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Grandeval/mst-blitz-01/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/Grandeval/mst-blitz-01/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for the [Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) bounty on make.fun — a Python program that reads one weighted graph and writes the exact total weight of its minimum spanning tree (or `-1` when the graph is not connected), as fast as possible.

## How it works

**Kruskal with an iterative union-find, on packed integer edges** — each
edge is one integer, `(weight << 32) | (u << 16) | v`, so sorting the edges
sorts by weight first, with no tuple allocated per edge and a cheaper
comparison. Exact integers throughout: weights reach `2**62 - 1` and the
answer can pass `2**63`, so no float is used anywhere.

Two orderings, chosen by the graph's shape:

- **Typical / sparse graphs** (`m <= 20n`): sort the packed edges once
  (C-speed Timsort on ints) and scan them in order, stopping as soon as
  `n - 1` edges are taken.
- **Dense graphs** (`m > 20n`, like the hidden dense test at ~200 edges per
  vertex): heapify the packed edges and pop cheapest-first — the tree is
  found after far fewer pops than `m`, so most edges are never looked at.
  A pop budget (`4(n-1)`, then sort the remainder and keep scanning)
  guards adversarial shapes; correctness never depends on the budget.

Engineering details:

- One `bytes.split()` + `map(int, ...)` pass parses the whole file; edges
  are regrouped with C-speed slicing + `zip`, loops dropped while building
  the list, duplicate edges kept (the cheapest copy can be in the tree).
- Union-find is iterative with path halving + union by size — no recursion,
  so a 49,800-vertex chain can never blow Python's recursion limit.
- Reads `/input/<id>.in` (the only file in `/input`, name discovered at run
  time, never hard-coded) and writes one line to `/output/<id>.out`.
- Python 3.13, standard library only, no network.

## Verified locally

- All 7 public examples pass with **byte-exact** output (practice test
  17,600 vertices / 50,600 edges included).
- 12 extra stress cases pass: dense graph at hidden scale (390 vertices /
  77,865 edges), long chain, star, disconnected (isolated vertex; two
  components), loops + duplicate edges, weights 0 and `2**62 - 1` (answer
  past `2**63`), all-equal weights, `n = 1`, `n = 2` with no edges, a random
  graph, and an adversarial dense case that forces the heap pop-budget
  fallback — every answer cross-checked against an independent
  Prim-with-heap reference, plus 6 extra cases from a fresh adversarial
  review (exact `2**63` answers, `n = 50000, m = 0`, all-loop graph).
- Speed — interleaved A/B against a plain Kruskal baseline (8 rounds,
  alternating order, wall time incl. interpreter start, median):
  practice test **0.19 s vs 0.22 s (−14%)**, synthetic 50,000-vertex /
  100,000-edge graph **0.34 s vs 0.42 s (−19%)**, dense hidden-scale graph
  **0.17 s vs 0.25 s (−32%)**. Practice cap is 1.5 s, tightest hidden cap
  1.05 s. Absolute times move with VM load (shared CPU); the speedup ratio
  is the stable claim. The grader runs Python 3.13, faster than the local
  3.12 used here.

## Layout

- `main.py` — the whole solver (entrypoint).
- `LICENSE` — MIT.
- `.makefun/owner.json` — payout wallet claim file.
