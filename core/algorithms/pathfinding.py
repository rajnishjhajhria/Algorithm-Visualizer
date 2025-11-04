import heapq
import numpy as np
from collections import deque

def make_grid(rows, cols, density):
    grid = np.zeros((rows, cols), dtype=np.int32)
    mask = np.random.rand(rows, cols) < density
    grid[mask] = 1
    grid[0, 0] = 0
    grid[rows - 1, cols - 1] = 0
    return grid

def h_manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def neighbors4(r, c, rows, cols):
    for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:
            yield (nr, nc)

def reconstruct_path(came_from, start, goal):
    path = []
    cur = goal
    while cur in came_from:
        path.append(cur)
        cur = came_from[cur]
    if cur == start:
        path.append(start)
        path.reverse()
        return path
    return []

def snapshot(steps, open_set=None, closed=None, came_from=None, current=None, path=None):
    steps.append({
        "open": set(open_set) if open_set else set(),
        "closed": set(closed) if closed else set(),
        "came_from": dict(came_from) if came_from else {},
        "current": current,
        "path": list(path) if path else []
    })

def bfs_steps_grid(grid, start, goal):
    rows, cols = grid.shape
    steps = []
    if grid[start] == 1 or grid[goal] == 1: return steps
    q = deque([start])
    visited = {start}
    came = {}
    snapshot(steps, open_set=q, closed=visited)
    while q:
        u = q.popleft()
        snapshot(steps, open_set=q, closed=visited, came_from=came, current=u)
        if u == goal:
            path = reconstruct_path(came, start, goal)
            snapshot(steps, open_set=[], closed=visited, came_from=came, current=u, path=path)
            break
        r, c = u
        for nr, nc in neighbors4(r, c, rows, cols):
            if grid[nr, nc] == 1: continue
            v = (nr, nc)
            if v not in visited:
                visited.add(v)
                came[v] = u
                q.append(v)
                snapshot(steps, open_set=q, closed=visited, came_from=came, current=u)
    return steps

def dfs_steps_grid(grid, start, goal):
    rows, cols = grid.shape
    steps = []
    if grid[start] == 1 or grid[goal] == 1: return steps
    stack = [start]
    visited = set()
    came = {start: None}
    snapshot(steps, open_set=stack, closed=visited)
    while stack:
        u = stack.pop()
        if u in visited: continue
        visited.add(u)
        snapshot(steps, open_set=stack, closed=visited, came_from=came, current=u)
        if u == goal:
            path = reconstruct_path(came, start, goal)
            snapshot(steps, open_set=[], closed=visited, came_from=came, current=u, path=path)
            break
        r, c = u
        for nr, nc in neighbors4(r, c, rows, cols):
            if grid[nr, nc] == 1: continue
            v = (nr, nc)
            if v not in visited:
                came[v] = u
                stack.append(v)
                snapshot(steps, open_set=stack, closed=visited, came_from=came, current=u)
    return steps

def dijkstra_steps_grid(grid, start, goal):
    rows, cols = grid.shape
    steps = []
    if grid[start] == 1 or grid[goal] == 1: return steps
    g = {start: 0}
    pq = [(0, start)]
    open_set = {start}
    closed = set()
    came = {}
    snapshot(steps, open_set=open_set, closed=closed, came_from=came)
    while pq:
        gcost, u = heapq.heappop(pq)
        if u in closed: continue
        open_set.discard(u); closed.add(u)
        snapshot(steps, open_set=open_set, closed=closed, came_from=came, current=u)
        if u == goal:
            path = reconstruct_path(came, start, goal)
            snapshot(steps, open_set=open_set, closed=closed, came_from=came, current=u, path=path)
            break
        r, c = u
        for nr, nc in neighbors4(r, c, rows, cols):
            if grid[nr, nc] == 1: continue
            v = (nr, nc)
            ng = g.get(u, float('inf')) + 1
            if ng < g.get(v, float('inf')):
                g[v] = ng
                came[v] = u
                heapq.heappush(pq, (ng, v))
                open_set.add(v)
                snapshot(steps, open_set=open_set, closed=closed, came_from=came, current=u)
    return steps

def greedy_steps_grid(grid, start, goal):
    rows, cols = grid.shape
    steps = []
    if grid[start] == 1 or grid[goal] == 1: return steps
    pq = [(h_manhattan(start, goal), start)]
    open_set = {start}
    closed = set()
    came = {}
    snapshot(steps, open_set=open_set, closed=closed, came_from=came)
    while pq:
        _, u = heapq.heappop(pq)
        if u in closed: continue
        open_set.discard(u); closed.add(u)
        snapshot(steps, open_set=open_set, closed=closed, came_from=came, current=u)
        if u == goal:
            path = reconstruct_path(came, start, goal)
            snapshot(steps, open_set=open_set, closed=closed, came_from=came, current=u, path=path)
            break
        r, c = u
        for nr, nc in neighbors4(r, c, rows, cols):
            if grid[nr, nc] == 1: continue
            v = (nr, nc)
            if v in closed: continue
            came[v] = u
            heapq.heappush(pq, (h_manhattan(v, goal), v))
            open_set.add(v)
            snapshot(steps, open_set=open_set, closed=closed, came_from=came, current=u)
    return steps

def astar_steps(grid, start, goal):
    rows, cols = grid.shape
    steps = []
    if grid[start] == 1 or grid[goal] == 1: return steps
    open_heap = []
    open_set = set()
    closed = set()
    came = {}
    g = {start: 0}
    f0 = h_manhattan(start, goal)
    heapq.heappush(open_heap, (f0, 0, start))
    open_set.add(start)
    snapshot(steps, open_set=open_set, closed=closed, came_from=came)
    while open_heap:
        f, gcost, u = heapq.heappop(open_heap)
        if u in closed: continue
        open_set.discard(u); closed.add(u)
        snapshot(steps, open_set=open_set, closed=closed, came_from=came, current=u)
        if u == goal:
            path = reconstruct_path(came, start, goal)
            snapshot(steps, open_set=open_set, closed=closed, came_from=came, current=u, path=path)
            break
        r, c = u
        for nr, nc in neighbors4(r, c, rows, cols):
            if grid[nr, nc] == 1: continue
            v = (nr, nc)
            tentative_g = g.get(u, float('inf')) + 1
            if tentative_g < g.get(v, float('inf')):
                came[v] = u
                g[v] = tentative_g
                fscore = tentative_g + h_manhattan(v, goal)
                heapq.heappush(open_heap, (fscore, tentative_g, v))
                open_set.add(v)
                snapshot(steps, open_set=open_set, closed=closed, came_from=came, current=u)
    return steps