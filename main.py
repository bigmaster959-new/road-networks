"""32 Road Networks: fastest Python shortest paths.

One multi-source Dijkstra per map answers both numbers asked for:
how many nodes any hub can reach, and the sum of their shortest
distances.  Speed choices, all standard library only:

* The whole input file is split and converted with map(int, ...),
  which runs the tokenising and the integer parsing in C.
* Roads are stored packed in one int each, (target << 20) | length
  (lengths are at most 1,000,000 < 2**20), in per-node lists, so
  relaxing a road is two shifts/masks and no tuple unpacking.
* Heap entries are packed the same way, (distance << 13) | node
  (at most 5,000 nodes < 2**13), so the heap compares plain ints
  and never allocates a tuple per push.
* The reachable count and the distance sum are accumulated as
  nodes settle (the first time a node leaves the heap its distance
  is final), so there is no final scan over all N distances.
* Degenerate maps are answered without a search: no roads means
  only the hubs are reachable, and if every node is a hub every
  distance is 0.  The input cursor still advances past the roads.
* Dense maps (few nodes, very many parallel roads) skip the heap:
  the next node to settle is found with min()/index(), two C scans
  of the distance list, which beats tens of thousands of heap
  pushes when N is small enough that N*N is a few times M.
* Maps whose roads are all short (a sample of the first lengths
  decides; the choice is only ever about speed, never correctness)
  use a bucket queue instead: nodes wait in a dict of lists keyed
  by distance, and a small heap holds just the distinct distance
  levels present, so a push is a list append, not a heap sift.
  Zero-length and near-zero maps settle in a handful of levels.

Input is the single /input/<id>.in file (MAKEFUN_INPUT_DIR may
override the directory, as the local grader does); the answer goes
to /output/<id>.out.  With no input directory, stdin/stdout are
used instead, which keeps the program testable by hand.
"""

import os
import sys
from heapq import heappop, heappush

INF = 1 << 62
WMASK = (1 << 20) - 1
NMASK = (1 << 13) - 1


def solve(data):
    """Return the answer text for one whole input file's bytes."""
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    lines = []
    append = lines.append
    push = heappush
    pop = heappop
    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        s = nums[pos + 2]
        pos += 3
        hubs = nums[pos:pos + s]
        pos += s
        if m == 0:
            append(f"{s} 0")
            continue
        if s == n:
            pos += 3 * m
            append(f"{n} 0")
            continue
        end = pos + 3 * m
        starts = nums[pos:end:3]
        targets = nums[pos + 1:end:3]
        lengths = nums[pos + 2:end:3]
        pos = end
        short_roads = max(lengths[:96]) <= 8
        adj = [[] for _ in range(n)]
        for u, v, w in zip(starts, targets, lengths):
            adj[u].append((v << 20) | w)
        dist = [INF] * n
        if n <= 700 and n * n <= 4 * m:
            for h in hubs:
                dist[h] = 0
            done = bytearray(n)
            count = 0
            total = 0
            for _ in range(n):
                du = min(dist)
                if du >= INF:
                    break
                u = dist.index(du)
                dist[u] = INF
                done[u] = 1
                count += 1
                total += du
                for e in adj[u]:
                    v = e >> 20
                    nd = du + (e & WMASK)
                    if nd < dist[v] and not done[v]:
                        dist[v] = nd
            append(f"{count} {total}")
            continue
        if short_roads:
            for h in hubs:
                dist[h] = 0
            buckets = {0: list(hubs)}
            levels = [0]
            count = 0
            total = 0
            while levels:
                d = pop(levels)
                bucket = buckets.pop(d)
                while bucket:
                    u = bucket.pop()
                    if dist[u] != d:
                        continue
                    count += 1
                    total += d
                    for e in adj[u]:
                        v = e >> 20
                        nd = d + (e & WMASK)
                        if nd < dist[v]:
                            dist[v] = nd
                            if nd == d:
                                bucket.append(v)
                            else:
                                waiting = buckets.get(nd)
                                if waiting is None:
                                    buckets[nd] = [v]
                                    push(levels, nd)
                                else:
                                    waiting.append(v)
            append(f"{count} {total}")
            continue
        heap = []
        for h in hubs:
            dist[h] = 0
            push(heap, h)
        count = 0
        total = 0
        while heap:
            entry = pop(heap)
            du = entry >> 13
            u = entry & NMASK
            if du != dist[u]:
                continue
            count += 1
            total += du
            for e in adj[u]:
                v = e >> 20
                nd = du + (e & WMASK)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        append(f"{count} {total}")
    return "\n".join(lines) + "\n"


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in os.listdir(input_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if not names:
        sys.stdout.write(solve(sys.stdin.buffer.read()))
        return
    name = sorted(names)[0]
    with open(os.path.join(input_dir, name), "rb") as fh:
        text = solve(fh.read())
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, name[:-3] + ".out"), "w") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
