# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun competition](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/bigmaster959-new/road-networks/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/bigmaster959-new/road-networks/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

For each of up to 32 directed, weighted road maps, one multi-source
Dijkstra from all dispatch hubs at once reports how many nodes are
reachable and the sum of their shortest distances.

Speed is the score, so the program is built around it: the whole
input is parsed with `map(int, data.split())`, roads and heap
entries are packed into single integers (no tuple allocation per
push), and the reachable count and distance sum accumulate as nodes
settle, with no final scan. Degenerate maps (no roads, or every
node a hub) are answered directly.

Run `python3 main.py`; it reads the single `/input/<id>.in` file and
writes `/output/<id>.out`, one `count sum` line per map. With no
input directory it reads stdin and writes stdout instead.
