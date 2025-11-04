from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QComboBox, QSpinBox, QDoubleSpinBox, QGroupBox
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from core.algorithms.graph import (
    make_graph, bfs_steps, dfs_steps, dijkstra_steps,
    kruskal_steps, prim_steps, topo_steps
)

class GraphWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.G = None
        self.pos = None
        self.steps = []
        self.idx = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance_step)
        self.playing = False

        # Controls
        self.algo = QComboBox()
        self.algo.addItems(["BFS", "DFS", "Dijkstra", "Prim (MST)", "Kruskal (MST)", "Topological Sort"])

        self.nodes = QSpinBox(); self.nodes.setRange(3, 60); self.nodes.setValue(14)
        self.prob = QDoubleSpinBox(); self.prob.setRange(0.05, 0.9); self.prob.setSingleStep(0.01); self.prob.setValue(0.2)

        self.start_combo = QComboBox()
        self.target_combo = QComboBox()

        self.speed = QDoubleSpinBox(); self.speed.setRange(0.02, 2.0); self.speed.setSingleStep(0.01); self.speed.setValue(0.15)

        new_btn = QPushButton("New Graph"); new_btn.clicked.connect(self.new_graph)
        run_btn = QPushButton("Run"); run_btn.clicked.connect(self.run_algo)

        self.step_label = QLabel("Step: 0/0")
        reset_btn = QPushButton("⏮ Reset"); reset_btn.clicked.connect(self.reset)
        back_btn = QPushButton("◀ Back"); back_btn.clicked.connect(self.step_back)
        self.play_btn = QPushButton("▶ Play"); self.play_btn.clicked.connect(self.toggle_play)
        fwd_btn = QPushButton("Step ▶"); fwd_btn.clicked.connect(self.step_forward)

        # Plot
        self.fig = Figure(figsize=(6,4))
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvas(self.fig)

        # Layouts
        controls = QVBoxLayout()
        g1 = QGroupBox("Graph")
        l1 = QVBoxLayout(g1)
        l1.addWidget(QLabel("Algorithm")); l1.addWidget(self.algo)
        l1.addWidget(QLabel("Nodes")); l1.addWidget(self.nodes)
        l1.addWidget(QLabel("Edge probability")); l1.addWidget(self.prob)
        l1.addWidget(new_btn)

        g2 = QGroupBox("Parameters")
        l2 = QVBoxLayout(g2)
        l2.addWidget(QLabel("Start")); l2.addWidget(self.start_combo)
        l2.addWidget(QLabel("Target (optional)")); l2.addWidget(self.target_combo)
        l2.addWidget(run_btn)

        g3 = QGroupBox("Playback")
        l3 = QVBoxLayout(g3)
        l3.addWidget(QLabel("Speed (sec/step)")); l3.addWidget(self.speed)
        l3.addWidget(self.step_label)
        l3.addWidget(reset_btn)
        l3.addWidget(back_btn)
        l3.addWidget(self.play_btn)
        l3.addWidget(fwd_btn)
        l3.addStretch(1)

        controls.addWidget(g1); controls.addWidget(g2); controls.addWidget(g3); controls.addStretch(1)

        main = QHBoxLayout(self)
        right = QVBoxLayout()
        right.addWidget(self.canvas)
        main.addLayout(controls, 0)
        main.addLayout(right, 1)

        self.new_graph()
        self.draw_step()

    def populate_node_selectors(self):
        nodes = list(self.G.nodes()) if self.G is not None else []
        self.start_combo.clear(); self.target_combo.clear()
        for n in nodes:
            self.start_combo.addItem(str(n), n)
            self.target_combo.addItem(str(n), n)
        if nodes:
            self.start_combo.setCurrentIndex(0)
            self.target_combo.setCurrentIndex(len(nodes)-1)

    def new_graph(self):
        self.G, self.pos = make_graph(self.nodes.value(), self.prob.value(), weighted=True)
        self.populate_node_selectors()
        self.steps = []
        self.idx = 0
        self.draw_initial()

    def run_algo(self):
        if self.G is None: return
        algo = self.algo.currentText()
        start = self.start_combo.currentData() if self.start_combo.count() else None
        target = self.target_combo.currentData() if self.target_combo.count() else None

        if algo == "BFS":
            self.steps = bfs_steps(self.G, start, target)
        elif algo == "DFS":
            self.steps = dfs_steps(self.G, start, target)
        elif algo == "Dijkstra":
            self.steps = dijkstra_steps(self.G, start, target)
        elif algo == "Prim (MST)":
            self.steps = prim_steps(self.G)
        elif algo == "Kruskal (MST)":
            self.steps = kruskal_steps(self.G)
        else:  # Topological Sort
            self.steps = topo_steps(self.G)

        self.idx = 0
        self.draw_step()

    def reset(self):
        self.idx = 0
        self.playing = False
        self.timer.stop()
        self.play_btn.setText("▶ Play")
        self.draw_step()

    def step_back(self):
        if self.steps:
            self.idx = max(0, self.idx - 1)
            self.draw_step()

    def step_forward(self):
        if self.steps:
            self.idx = min(len(self.steps) - 1, self.idx + 1)
            self.draw_step()

    def toggle_play(self):
        if not self.steps: return
        self.playing = not self.playing
        if self.playing:
            self.play_btn.setText("⏸ Pause")
            self.timer.start(int(self.speed.value() * 1000))
        else:
            self.play_btn.setText("▶ Play")
            self.timer.stop()

    def advance_step(self):
        if not self.steps: self.timer.stop(); return
        if self.idx < len(self.steps) - 1:
            self.idx += 1
            self.draw_step()
        else:
            self.timer.stop()
            self.play_btn.setText("▶ Play")
            self.playing = False

    def update_step_label(self):
        total = len(self.steps)
        self.step_label.setText(f"Step: {self.idx+1 if total else 0}/{total}")

    def draw_initial(self):
        self.ax.clear()
        if self.G is None:
            self.canvas.draw(); return
        self._draw_graph({})
        self.canvas.draw()

    def draw_step(self):
        self.ax.clear()
        if not self.steps:
            self._draw_graph({})
        else:
            step = self.steps[self.idx]
            self._draw_graph(step)
        self.update_step_label()
        self.canvas.draw()

    def _draw_graph(self, step):
        G, pos = self.G, self.pos
        visited = set(step.get("visited", set()))
        frontier = set(step.get("frontier", []))
        current = step.get("current", None)
        path = step.get("path", [])
        mst_selected = set(tuple(sorted(e)) for e in step.get("mst_selected", []))
        mst_rejected = set(tuple(sorted(e)) for e in step.get("mst_rejected", []))
        considering = tuple(sorted(step.get("considering", ()))) if step.get("considering") else None
        settled = set(step.get("settled", set()))
        dist = step.get("dist", {})

        # Edges
        for u, v, w in G.edges(data="weight", default=1):
            x = [pos[u][0], pos[v][0]]
            y = [pos[u][1], pos[v][1]]
            ekey = tuple(sorted((u, v)))
            color = "#bbbbbb"; lw = 1.0
            if ekey in mst_selected:
                color = "#34a853"; lw = 3.0
            elif ekey in mst_rejected:
                color = "#ea4335"; lw = 2.0
            elif considering and ekey == considering:
                color = "#fbbc04"; lw = 2.5
            self.ax.plot(x, y, color=color, linewidth=lw, zorder=1)
            if w is not None:
                self.ax.text((x[0]+x[1])/2, (y[0]+y[1])/2, str(w), fontsize=8, color="#555555", ha='center', va='center')

        # Nodes
        for n in G.nodes():
            x, y = pos[n]
            if n == current:
                c = "#fdd663"
            elif path and n in path:
                c = "#ea4335"
            elif n in settled:
                c = "#34a853"
            elif n in frontier:
                c = "#fbbc04"
            elif n in visited:
                c = "#8ab4f8"
            else:
                c = "#dadce0"
            self.ax.scatter([x], [y], s=250, c=c, edgecolors="#333333", zorder=2)
            label = str(n)
            if dist:
                d = dist.get(n, float('inf'))
                if d != float('inf'):
                    label += f"\n{d:.0f}"
            self.ax.text(x, y, label, ha='center', va='center', fontsize=9)

        self.ax.set_title(self.algo.currentText())
        self.ax.set_xticks([]); self.ax.set_yticks([])
        self.ax.set_xlim(min(p[0] for p in pos.values())-0.1, max(p[0] for p in pos.values())+0.1)
        self.ax.set_ylim(min(p[1] for p in pos.values())-0.1, max(p[1] for p in pos.values())+0.1)