"""Minimum Spanning Tree Blitz — fastest solver.

Reads one undirected weighted graph from /input/<id>.in (the only file in
/input) and writes the total weight of a minimum spanning tree — or -1 when
the graph is not connected — as a single line to /output/<id>.out.

Algorithm: Kruskal. Edges are packed into single integers
``(weight << 32) | (u << 16) | v`` — the weight occupies the high bits, so
sorting the integers sorts by weight first (n <= 50,000 < 2**16, so both
endpoints fit in 16 bits each; weights reach 2**62 - 1 and the answer can
pass 2**63, so no float is used anywhere and Python ints stay exact).
The packed form sorts measurably faster than (weight, u, v) tuples and
avoids one tuple allocation per edge.

Two orderings, chosen by shape:
- Sparse / typical (m <= 20*n): sort the packed edges once (C-speed
  Timsort on ints) and scan them in order.
- Dense (m > 20*n): heapify the packed edges and pop cheapest-first;
  a dense graph's tree is found after far fewer pops than m, so most edges
  are never even looked at. A pop budget (4*(n-1)) guards the adversarial
  shape: if it is ever hit, the remaining heap is sorted and the scan
  continues linearly — correctness never depends on the budget.

Union-find is iterative with path halving + union by size (no recursion,
so a 49,800-vertex chain can never blow Python's recursion limit). Loops
are dropped while building the edge list, duplicate edges are kept (the
cheapest copy can be in the tree), and the scan stops as soon as n - 1
edges are taken. A graph of one vertex answers 0; a graph whose scan takes
fewer than n - 1 edges is disconnected and answers -1.

Python 3.13, standard library only.
"""

import heapq
import os

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"


def main():
    names = os.listdir(INPUT_DIR)
    in_name = None
    for name in names:
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is None:
        raise SystemExit("no .in file in /input")

    with open(os.path.join(INPUT_DIR, in_name), "rb") as f:
        data = f.read()

    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    need = n - 1

    # Triples are (u, v, w) repeating from index 2; regroup into packed
    # ints (w << 32) | (u << 16) | v with C-speed slicing + zip.
    edges = [
        (w << 32) | (u << 16) | v
        for w, u, v in zip(nums[4::3], nums[2::3], nums[3::3])
        if u != v
    ]

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0

    if m > 20 * n:
        # Dense: pop cheapest-first from a heap; the tree is found after
        # far fewer pops than m. Budget guards adversarial shapes.
        heapq.heapify(edges)
        budget = 4 * need
        pops = 0
        pop = heapq.heappop
        while taken < need and edges and pops < budget:
            p = pop(edges)
            pops += 1
            w = p >> 32
            code = p & 0xFFFFFFFF
            u = code >> 16
            v = code & 0xFFFF
            while parent[u] != u:
                parent[u] = parent[parent[u]]
                u = parent[u]
            ru = u
            while parent[v] != v:
                parent[v] = parent[parent[v]]
                v = parent[v]
            rv = v
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += w
                taken += 1
        if taken < need and edges:
            edges.sort()
            for p in edges:
                w = p >> 32
                code = p & 0xFFFFFFFF
                u = code >> 16
                v = code & 0xFFFF
                while parent[u] != u:
                    parent[u] = parent[parent[u]]
                    u = parent[u]
                ru = u
                while parent[v] != v:
                    parent[v] = parent[parent[v]]
                    v = parent[v]
                rv = v
                if ru != rv:
                    if size[ru] < size[rv]:
                        ru, rv = rv, ru
                    parent[rv] = ru
                    size[ru] += size[rv]
                    total += w
                    taken += 1
                    if taken == need:
                        break
    else:
        edges.sort()
        for p in edges:
            w = p >> 32
            code = p & 0xFFFFFFFF
            u = code >> 16
            v = code & 0xFFFF
            while parent[u] != u:
                parent[u] = parent[parent[u]]
                u = parent[u]
            ru = u
            while parent[v] != v:
                parent[v] = parent[parent[v]]
                v = parent[v]
            rv = v
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += w
                taken += 1
                if taken == need:
                    break

    answer = total if taken == need else -1

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_name = in_name[:-3] + ".out"
    with open(os.path.join(OUTPUT_DIR, out_name), "w") as f:
        f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
