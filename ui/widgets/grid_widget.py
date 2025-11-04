import numpy as np
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QComboBox, QSpinBox, QDoubleSpinBox, QGroupBox
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.colors import ListedColormap

from core.algorithms.pathfinding import make_grid, astar_steps, bfs_steps_grid, dfs_steps_grid, dijkstra_steps_grid, greedy_steps_grid

class GridWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.grid = None
        self.rows, self.cols = 20, 30
        self.density = 0.25
        self.start = (0, 0)
        self.goal = (self.rows - 1, self.cols - 1)

        self.steps = []
        self.idx = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance_step)
        self.playing = False
        self.paint_mode = "Walls"  # Walls, Set Start, Set Goal

        # Controls
        self.algo = QComboBox()
        self.algo.addItems(["BFS", "DFS", "Dijkstra", "Greedy Best-First", "A*"])

        self.row_spin = QSpinBox(); self.row_spin.setRange(5, 60); self.row_spin.setValue(self.rows)
        self.col_spin = QSpinBox(); self.col_spin.setRange(5, 80); self.col_spin.setValue(self.cols)
        self.den_spin = QDoubleSpinBox(); self.den_spin.setRange(0.0, 0.8); self.den_spin.setSingleStep(0.01); self.den_spin.setValue(self.density)
        self.speed = QDoubleSpinBox(); self.speed.setRange(0.02, 2.0); self.speed.setSingleStep(0.01); self.speed.setValue(0.10)

        new_btn = QPushButton("New Grid"); new_btn.clicked.connect(self.new_grid)
        clear_btn = QPushButton("Clear Walls"); clear_btn.clicked.connect(self.clear_walls)
        rand_btn = QPushButton("Randomize Walls"); rand_btn.clicked.connect(self.randomize_walls)

        self.mode = QComboBox(); self.mode.addItems(["Walls", "Set Start", "Set Goal"]); self.mode.currentTextChanged.connect(self.change_mode)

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
        self.cid = self.canvas.mpl_connect("button_press_event", self.on_click)

        # Layouts
        controls = QVBoxLayout()
        g1 = QGroupBox("Grid")
        l1 = QVBoxLayout(g1)
        l1.addWidget(QLabel("Algorithm")); l1.addWidget(self.algo)
        l1.addWidget(QLabel("Rows")); l1.addWidget(self.row_spin)
        l1.addWidget(QLabel("Cols")); l1.addWidget(self.col_spin)
        l1.addWidget(QLabel("Obstacle density")); l1.addWidget(self.den_spin)
        l1.addWidget(new_btn); l1.addWidget(clear_btn); l1.addWidget(rand_btn)
        l1.addWidget(QLabel("Mode")); l1.addWidget(self.mode)

        g2 = QGroupBox("Playback")
        l2 = QVBoxLayout(g2)
        l2.addWidget(QLabel("Speed (sec/step)")); l2.addWidget(self.speed)
        l2.addWidget(run_btn)
        l2.addWidget(self.step_label)
        l2.addWidget(reset_btn)
        l2.addWidget(back_btn)
        l2.addWidget(self.play_btn)
        l2.addWidget(fwd_btn)
        l2.addStretch(1)

        controls.addWidget(g1); controls.addWidget(g2); controls.addStretch(1)

        main = QHBoxLayout(self)
        right = QVBoxLayout()
        right.addWidget(self.canvas)
        main.addLayout(controls, 0)
        main.addLayout(right, 1)

        self.new_grid()

    def new_grid(self):
        self.rows = self.row_spin.value()
        self.cols = self.col_spin.value()
        self.density = self.den_spin.value()
        self.grid = make_grid(self.rows, self.cols, self.density)
        self.start = (0, 0)
        self.goal = (self.rows - 1, self.cols - 1)
        self.grid[self.start] = 0; self.grid[self.goal] = 0
        self.steps = []; self.idx = 0
        self.draw_step()

    def clear_walls(self):
        self.grid[self.grid == 1] = 0
        self.draw_step()

    def randomize_walls(self):
        self.grid = make_grid(self.rows, self.cols, self.density)
        self.grid[self.start] = 0; self.grid[self.goal] = 0
        self.draw_step()

    def change_mode(self, text):
        self.paint_mode = text

    def run_algo(self):
        if self.algo.currentText() == "BFS":
            self.steps = bfs_steps_grid(self.grid, self.start, self.goal)
        elif self.algo.currentText() == "DFS":
            self.steps = dfs_steps_grid(self.grid, self.start, self.goal)
        elif self.algo.currentText() == "Dijkstra":
            self.steps = dijkstra_steps_grid(self.grid, self.start, self.goal)
        elif self.algo.currentText() == "Greedy Best-First":
            self.steps = greedy_steps_grid(self.grid, self.start, self.goal)
        else:
            self.steps = astar_steps(self.grid, self.start, self.goal)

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

    def on_click(self, event):
        if event.inaxes != self.ax: return
        if self.grid is None: return
        if event.xdata is None or event.ydata is None: return
        col = int(round(event.xdata))
        row = int(round(event.ydata))
        if not (0 <= row < self.rows and 0 <= col < self.cols): return

        if self.paint_mode == "Walls":
            if (row, col) == self.start or (row, col) == self.goal:
                return
            self.grid[row, col] = 1 - self.grid[row, col]
        elif self.paint_mode == "Set Start":
            if self.grid[row, col] == 1: return
            self.start = (row, col)
        else:
            if self.grid[row, col] == 1: return
            self.goal = (row, col)
        self.draw_step()

    def draw_step(self):
        self.ax.clear()
        grid = self.grid
        rows, cols = grid.shape
        z = np.zeros_like(grid, dtype=np.int32)

        # 0 free, 1 wall, 2 closed, 3 open, 4 path, 5 start, 6 goal, 7 current
        z[grid == 1] = 1

        if self.steps:
            step = self.steps[self.idx]
            for r, c in step.get("closed", set()):
                z[r, c] = 2
            for r, c in step.get("open", set()):
                if z[r, c] == 0: z[r, c] = 3
            for r, c in step.get("path", []):
                z[r, c] = 4
            cur = step.get("current")
            if cur: z[cur[0], cur[1]] = 7

        sr, sc = self.start; gr, gc = self.goal
        z[sr, sc] = 5; z[gr, gc] = 6

        cmap = ListedColormap([
            "#ffffff",  # 0 free
            "#111111",  # 1 wall
            "#8ab4f8",  # 2 closed
            "#fbbc04",  # 3 open
            "#ea4335",  # 4 path
            "#34a853",  # 5 start
            "#9334e6",  # 6 goal
            "#fdd663",  # 7 current
        ])
        im = self.ax.imshow(z, cmap=cmap, vmin=0, vmax=7, origin='upper', interpolation='nearest')

        # Draw grid lines
        self.ax.set_xticks(np.arange(-0.5, cols, 1), minor=True)
        self.ax.set_yticks(np.arange(-0.5, rows, 1), minor=True)
        self.ax.grid(which="minor", color="#cccccc", linewidth=0.3)
        self.ax.tick_params(which='both', bottom=False, left=False, labelbottom=False, labelleft=False)

        self.ax.set_title(self.algo.currentText())
        self.ax.set_xlim(-0.5, self.cols-0.5); self.ax.set_ylim(self.rows-0.5, -0.5)
        self.step_label.setText(f"Step: {self.idx+1 if self.steps else 0}/{len(self.steps)}")
        self.canvas.draw()