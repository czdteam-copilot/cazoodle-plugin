#!/usr/bin/env python3
"""Key-connection metrics for an AOL `get_collaboration_graph` result.

Usage:
    python network_metrics.py graph.json [--top 10] [--diagram-nodes 15] [--weighted]
    cat graph.json | python network_metrics.py -

Input: the tool's object ({"nodes": [...], "edges": [...]}), that object wrapped as
{"result": {...}}, or a list of MCP content blocks whose text is that JSON.

Reports per node: degree, strength (sum of edge weights = joint-publication weight),
betweenness (brokerage), and whether the node is a cut vertex (its removal splits the
network). Also lists bridge edges, strongest ties, and prints a Mermaid diagram of the top
nodes with brokers and connectors highlighted. Edge weights from AOL are all-time.
Standard library only.
"""

import argparse
import heapq
import json
import sys
from collections import defaultdict, deque


def load(path: str) -> dict:
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    data = json.loads(raw)
    if isinstance(data, list):
        for block in data:
            text = block.get("text") if isinstance(block, dict) else None
            if text:
                try:
                    data = json.loads(text)
                    break
                except ValueError:
                    continue
    if isinstance(data, dict) and "result" in data and "nodes" not in data:
        data = data["result"]
    if not isinstance(data, dict) or "nodes" not in data or "edges" not in data:
        sys.exit("Input is not a get_collaboration_graph result (needs 'nodes' and 'edges').")
    return data


def label(node: dict) -> str:
    name = node.get("name") or node.get("id") or "?"
    for key in ("researcher", "unit", "institution"):
        card = node.get(key) or {}
        inst = card.get("institution_name") or (card.get("institution") or {}).get("name")
        if inst and inst != name:
            return f"{name} ({inst})"
    if node.get("country_code"):
        return f"{name} [{node['country_code']}]"
    return name


def betweenness(adj, nodes, weighted):
    """Brandes' algorithm; weighted mode uses distance = 1/weight (stronger tie = closer)."""
    score = dict.fromkeys(nodes, 0.0)
    for s in nodes:
        stack, preds = [], defaultdict(list)
        sigma = dict.fromkeys(nodes, 0.0)
        sigma[s] = 1.0
        dist = {s: 0.0}
        if weighted:
            heap, seen = [(0.0, s, s)], {}
            while heap:
                d, v, p = heapq.heappop(heap)
                if v in seen:
                    continue
                seen[v] = d
                stack.append(v)
                for w, weight in adj[v].items():
                    nd = d + 1.0 / max(weight, 1e-9)
                    if w not in seen and (w not in dist or nd < dist[w] - 1e-12):
                        dist[w], sigma[w], preds[w] = nd, sigma[v], [v]
                        heapq.heappush(heap, (nd, w, v))
                    elif w not in seen and abs(nd - dist[w]) <= 1e-12:
                        sigma[w] += sigma[v]
                        preds[w].append(v)
        else:
            queue = deque([s])
            while queue:
                v = queue.popleft()
                stack.append(v)
                for w in adj[v]:
                    if w not in dist:
                        dist[w] = dist[v] + 1
                        queue.append(w)
                    if dist[w] == dist[v] + 1:
                        sigma[w] += sigma[v]
                        preds[w].append(v)
        delta = dict.fromkeys(nodes, 0.0)
        while stack:
            w = stack.pop()
            for v in preds[w]:
                if sigma[w]:
                    delta[v] += sigma[v] / sigma[w] * (1 + delta[w])
            if w != s:
                score[w] += delta[w]
    n = len(nodes)
    norm = (n - 1) * (n - 2) if n > 2 else 1
    return {k: v / norm for k, v in score.items()}  # undirected: each pair counted twice


def cut_vertices_and_bridges(adj, nodes):
    index, low, parent = {}, {}, {}
    cuts, bridges, counter = set(), [], [0]

    def visit(root):
        stack = [(root, iter(adj[root]))]
        index[root] = low[root] = counter[0]
        counter[0] += 1
        children = defaultdict(int)
        while stack:
            v, it = stack[-1]
            advanced = False
            for w in it:
                if w not in index:
                    parent[w] = v
                    children[v] += 1
                    index[w] = low[w] = counter[0]
                    counter[0] += 1
                    stack.append((w, iter(adj[w])))
                    advanced = True
                    break
                if w != parent.get(v):
                    low[v] = min(low[v], index[w])
            if advanced:
                continue
            stack.pop()
            if stack:
                p = stack[-1][0]
                low[p] = min(low[p], low[v])
                if low[v] > index[p]:
                    bridges.append((p, v))
                if parent.get(p) is not None and low[v] >= index[p]:
                    cuts.add(p)
        if children[root] > 1:
            cuts.add(root)

    components = 0
    for node in nodes:
        if node not in index:
            components += 1
            parent[node] = None
            visit(node)
    return cuts, bridges, components


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path", help="JSON file, or - for stdin")
    parser.add_argument("--top", type=int, default=10)
    parser.add_argument("--diagram-nodes", type=int, default=15)
    parser.add_argument("--weighted", action="store_true",
                        help="betweenness over 1/weight distances instead of hop counts")
    args = parser.parse_args()

    data = load(args.path)
    nodes = {str(n.get("id")): n for n in data["nodes"] if n.get("id") is not None}
    adj = {k: {} for k in nodes}
    edges = []
    for e in data["edges"]:
        s, t = str(e.get("source")), str(e.get("target"))
        if s not in nodes or t not in nodes or s == t:
            continue
        w = float(e.get("weight") or 1.0)
        adj[s][t] = adj[t][s] = max(w, adj[s].get(t, 0.0))
        edges.append((s, t, w, e.get("common_keywords") or []))

    names = {k: label(v) for k, v in nodes.items()}
    degree = {k: len(adj[k]) for k in nodes}
    strength = {k: sum(adj[k].values()) for k in nodes}
    btw = betweenness(adj, list(nodes), args.weighted)
    cuts, bridges, components = cut_vertices_and_bridges(adj, list(nodes))
    total = sum(w for _, _, w, _ in edges) or 1.0

    print(f"Graph: {len(nodes)} nodes, {len(edges)} edges, {components} connected component(s); "
          f"edge weights are all-time ({data.get('edge_time_filter', 'all')}).\n")
    print(f"## Top {args.top} nodes by strength (sum of tie weights)\n")
    print("| Node | Degree | Strength | Share of tie weight touching node | Betweenness | Cut vertex |")
    print("|---|---|---|---|---|---|")
    for k in sorted(nodes, key=lambda x: -strength[x])[: args.top]:
        print(f"| {names[k]} | {degree[k]} | {strength[k]:g} | {strength[k] / total:.0%} | "
              f"{btw[k]:.3f} | {'yes' if k in cuts else ''} |")

    print(f"\n## Top brokers by betweenness ({'weighted' if args.weighted else 'hop-count'})\n")
    for k in sorted(nodes, key=lambda x: -btw[x])[: min(5, len(nodes))]:
        if btw[k] > 0:
            print(f"- {names[k]}: betweenness {btw[k]:.3f}"
                  f"{' (cut vertex: removing it splits the network)' if k in cuts else ''}")

    print("\n## Strongest ties\n")
    for s, t, w, kws in sorted(edges, key=lambda e: -e[2])[: args.top]:
        topics = f" | topics: {', '.join(kws[:4])}" if kws else ""
        print(f"- {names[s]} -- {names[t]}: {w:g}{topics}")

    if bridges:
        print("\n## Bridge ties (only link between parts of the network)\n")
        for s, t in bridges[: args.top]:
            print(f"- {names[s]} -- {names[t]} (weight {adj[s][t]:g})")

    keep = sorted(nodes, key=lambda x: -strength[x])[: args.diagram_nodes]
    brokers = {k for k in sorted(nodes, key=lambda x: -btw[x])[:3] if btw[k] > 0}
    connectors = set(sorted(nodes, key=lambda x: -strength[x])[:3])
    ids = {k: f"n{i}" for i, k in enumerate(keep)}
    weights = sorted(e[2] for e in edges)
    thick = weights[-max(1, len(weights) // 5)] if weights else float("inf")
    print("\n## Mermaid diagram (top nodes; edge labels = tie weight)\n")
    print("```mermaid\ngraph LR")
    for k in keep:
        text = names[k].replace('"', "'")
        print(f'    {ids[k]}["{text}"]')
    for s, t, w, _ in sorted(edges, key=lambda e: -e[2]):
        if s in ids and t in ids:
            arrow = "===" if w >= thick else "---"
            print(f"    {ids[s]} {arrow}|{w:g}| {ids[t]}")
    for k in keep:
        if k in brokers:
            print(f"    style {ids[k]} fill:#ffd54f,stroke:#e65100,stroke-width:3px")
        elif k in connectors:
            print(f"    style {ids[k]} fill:#bbdefb,stroke:#0d47a1,stroke-width:2px")
    print("```")
    print("\nLegend: orange = top brokers (betweenness); blue = strongest connectors; "
          "thick links = top 20% of tie weights.")


if __name__ == "__main__":
    main()
