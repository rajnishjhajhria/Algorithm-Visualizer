# Algorithm Visualizer (DAA + AI)

A desktop app to visualize core DAA and AI algorithms with interactive UI:
- Sorting (Bubble, Insertion, Selection, Merge, Quick)
- Graphs (BFS, DFS, Dijkstra, Prim MST, Kruskal MST, Topological Sort)
- Pathfinding on grid (BFS, DFS, Dijkstra, Greedy, A*) — click to draw obstacles, set start/goal

## Setup
1. Python 3.9+ recommended
2. Install deps:
   pip install -r requirements.txt
3. Run:
   python run.py

## Features
- Step-by-step animations with Play/Pause and speed control
- Color-coded states (visited, frontier, settled, path, etc.)
- Random data/graph generation
- Editable grid walls, start, and goal
- Clean separation between UI and algorithms
