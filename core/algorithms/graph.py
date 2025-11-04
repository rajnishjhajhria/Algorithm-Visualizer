import random
import heapq
import networkx as nx
from collections import deque

def make_graph(n, p, weighted=True):
    G = nx.erdos_renyi_graph(n=n, p=p, seed=random.randint(0, 999999))
    if len(G) == 0:
        G.add_node(0)
    if weighted:
        for u, v in G.edges():
            G[u][v]["weight"] = random.randint(1, 9)
    else:
        for u, v in G.edges():
            G[u][v]["weight"] = 1
    pos = nx.spring_layout(G, seed=42)
    return G, pos

def undirected_to_dag(G):
    """Orient undirected edges by node id to guarantee a DAG."""
    D = nx.DiGraph()
    D.add_nodes_from(G.nodes())
    for u, v in G.edges():
        if u < v:
            D.add_edge(u, v)
        else:
            D.add_edge(v, u)
    return D

def reconstruct_path(parent, start, target):
    path = []
    cur = target
    while cur is not None:
        path.append(cur)
        if cur == start:
            break
        cur = parent.get(cur)
    path.reverse()
    if path and path[0] == start and path[-1] == target:
        return path
    return []

def bfs_steps(G, start, target=None):
    steps = []
    if start not in G: return steps
    visited = {start}
    parent = {start: None}
    q = deque([start])
    steps.append({"visited": set(visited), "frontier": list(q), "parent": dict(parent), "current": None, "path": []})
    found = False
    while q:
        u = q.popleft()
        steps.append({"visited": set(visited), "frontier": list(q), "parent": dict(parent), "current": u, "path": []})
        if target is not None and u == target:
            found = True
            break
        for v in G.neighbors(u):
            if v not in visited:
                visited.add(v)
                parent[v] = u
                q.append(v)
                steps.append({"visited": set(visited), "frontier": list(q), "parent": dict(parent), "current": u, "path": []})
    if target is not None and found:
        path = reconstruct_path(parent, start, target)
        steps.append({"visited": set(visited), "frontier": [], "parent": dict(parent), "current": target, "path": path})
    return steps

def dfs_steps(G, start, target=None):
    steps = []
    if start not in G: return steps
    visited = set()
    parent = {}
    stack = [start]; parent[start] = None
    steps.append({"visited": set(visited), "frontier": list(stack), "parent": dict(parent), "current": None, "path": []})
    found = False
    while stack:
        u = stack.pop()
        if u in visited:
            continue
        visited.add(u)
        steps.append({"visited": set(visited), "frontier": list(stack), "parent": dict(parent), "current": u, "path": []})
        if target is not None and u == target:
            found = True
            break
        for v in G.neighbors(u):
            if v not in visited:
                parent[v] = u
                stack.append(v)
                steps.append({"visited": set(visited), "frontier": list(stack), "parent": dict(parent), "current": u, "path": []})
    if target is not None and found:
        path = reconstruct_path(parent, start, target)
        steps.append({"visited": set(visited), "frontier": [], "parent": dict(parent), "current": target, "path": path})
    return steps

def dijkstra_steps(G, start, target=None):
    steps = []
    if start not in G: return steps
    dist = {n: float('inf') for n in G.nodes()}
    dist[start] = 0
    parent = {start: None}
    pq = [(0, start)]
    settled = set()
    steps.append({"dist": dict(dist), "parent": dict(parent), "frontier": [start], "settled": set(), "current": None, "path": []})
    while pq:
        d, u = heapq.heappop(pq)
        if u in settled: continue
        settled.add(u)
        steps.append({"dist": dict(dist), "parent": dict(parent), "frontier": [v for _, v in pq], "settled": set(settled), "current": u, "path": []})
        if target is not None and u == target:
            path = reconstruct_path(parent, start, target)
            steps.append({"dist": dict(dist), "parent": dict(parent), "frontier": [], "settled": set(settled), "current": u, "path": path})
            break
        for v in G.neighbors(u):
            w = G[u][v].get("weight", 1)
            if dist[u] + w < dist.get(v, float('inf')):
                dist[v] = dist[u] + w
                parent[v] = u
                heapq.heappush(pq, (dist[v], v))
                steps.append({"dist": dict(dist), "parent": dict(parent), "frontier": [x for _, x in pq], "settled": set(settled), "current": u, "path": []})
    return steps

# Kruskal (MST)
class DSU:
    def __init__(self, n):
        self.parent = {i: i for i in range(n)}
        self.rank = {i: 0 for i in range(n)}
    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb: return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True

def kruskal_steps(G):
    steps = []
    nodes = list(G.nodes())
    index_map = {n: i for i, n in enumerate(nodes)}
    dsu = DSU(len(nodes))
    edges = [(G[u][v].get("weight", 1), u, v) for u, v in G.edges()]
    edges.sort()
    mst = []
    rejected = []
    for w, u, v in edges:
        considering = (u, v)
        steps.append({"mst_selected": list(mst), "mst_rejected": list(rejected), "considering": considering})
        if dsu.union(index_map[u], index_map[v]):
            mst.append((u, v))
            steps.append({"mst_selected": list(mst), "mst_rejected": list(rejected), "considering": considering})
        else:
            rejected.append((u, v))
            steps.append({"mst_selected": list(mst), "mst_rejected": list(rejected), "considering": considering})
    return steps

def prim_steps(G):
    """Prim's MST for undirected weighted graphs."""
    if len(G) == 0: return []
    if G.is_directed():
        UG = G.to_undirected()
    else:
        UG = G
    start = list(UG.nodes())[0]
    visited = {start}
    steps = [{"mst_selected": [], "mst_rejected": [], "considering": None}]
    mst = []
    rejected = []
    pq = []
    for v in UG.neighbors(start):
        w = UG[start][v].get("weight", 1)
        heapq.heappush(pq, (w, start, v))
    while pq and len(visited) < UG.number_of_nodes():
        w, u, v = heapq.heappop(pq)
        considering = (u, v)
        if v in visited:
            rejected.append((u, v))
            steps.append({"mst_selected": list(mst), "mst_rejected": list(rejected), "considering": considering})
            continue
        visited.add(v)
        mst.append((u, v))
        steps.append({"mst_selected": list(mst), "mst_rejected": list(rejected), "considering": considering})
        for x in UG.neighbors(v):
            if x not in visited:
                wx = UG[v][x].get("weight", 1)
                heapq.heappush(pq, (wx, v, x))
    return steps

def topo_steps(G):
    """Topological sort steps (uses DAG orientation if G is undirected)."""
    D = G if G.is_directed() else undirected_to_dag(G)
    indeg = {n: 0 for n in D.nodes()}
    for u in D.nodes():
        for v in D.successors(u):
            indeg[v] += 1
    q = deque([n for n, d in indeg.items() if d == 0])
    order = []
    steps = [{"frontier": list(q), "current": None, "path": list(order), "visited": set()}]
    while q:
        u = q.popleft()
        order.append(u)
        steps.append({"frontier": list(q), "current": u, "path": list(order), "visited": set(order)})
        for v in D.successors(u):
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
                steps.append({"frontier": list(q), "current": u, "path": list(order), "visited": set(order)})
    steps.append({"frontier": [], "current": None, "path": list(order), "visited": set(order)})
    return steps