import random
import numpy as np
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QComboBox, QSpinBox, QDoubleSpinBox, QGroupBox
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from core.algorithms.sorting import (
    make_array, bubble_sort_steps, insertion_sort_steps, selection_sort_steps,
    merge_sort_steps, quick_sort_steps
)

class SortWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.steps = []
        self.idx = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance_step)
        self.playing = False

        # Controls
        self.algo = QComboBox()
        self.algo.addItems(["Bubble Sort", "Insertion Sort", "Selection Sort", "Merge Sort", "Quick Sort"])
        self.algo.currentTextChanged.connect(self.on_algo_changed)

        self.pattern = QComboBox()
        self.pattern.addItems(["Random", "Nearly Sorted", "Reversed"])

        self.size = QSpinBox()
        self.size.setRange(5, 200)
        self.size.setValue(40)

        self.speed = QDoubleSpinBox()
        self.speed.setRange(0.02, 2.0)
        self.speed.setSingleStep(0.01)
        self.speed.setValue(0.12)

        gen_btn = QPushButton("Generate")
        gen_btn.clicked.connect(self.generate_array)
        shuffle_btn = QPushButton("Shuffle")
        shuffle_btn.clicked.connect(self.shuffle_array)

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
        g1 = QGroupBox("Data")
        l1 = QVBoxLayout(g1)
        l1.addWidget(QLabel("Algorithm")); l1.addWidget(self.algo)
        l1.addWidget(QLabel("Pattern")); l1.addWidget(self.pattern)
        l1.addWidget(QLabel("Size")); l1.addWidget(self.size)
        l1.addWidget(gen_btn); l1.addWidget(shuffle_btn)

        g2 = QGroupBox("Playback")
        l2 = QVBoxLayout(g2)
        l2.addWidget(QLabel("Speed (sec/step)")); l2.addWidget(self.speed)
        l2.addWidget(self.step_label)
        l2.addWidget(reset_btn)
        l2.addWidget(back_btn)
        l2.addWidget(self.play_btn)
        l2.addWidget(fwd_btn)
        l2.addStretch(1)

        controls.addWidget(g1)
        controls.addWidget(g2)
        controls.addStretch(1)

        main = QHBoxLayout(self)
        right = QVBoxLayout()
        right.addWidget(self.canvas)
        main.addLayout(controls, 0)
        main.addLayout(right, 1)

        # Init
        self.arr = make_array(self.size.value(), self.pattern.currentText())
        self.build_steps()
        self.draw_step()

    def on_algo_changed(self, _):
        self.build_steps()
        self.draw_step()

    def build_steps(self):
        algo = self.algo.currentText()
        if algo == "Bubble Sort":
            self.steps = bubble_sort_steps(self.arr)
        elif algo == "Insertion Sort":
            self.steps = insertion_sort_steps(self.arr)
        elif algo == "Selection Sort":
            self.steps = selection_sort_steps(self.arr)
        elif algo == "Merge Sort":
            self.steps = merge_sort_steps(self.arr)
        else:
            self.steps = quick_sort_steps(self.arr)
        self.idx = 0
        self.update_step_label()

    def generate_array(self):
        self.arr = make_array(self.size.value(), self.pattern.currentText())
        self.build_steps()
        self.draw_step()

    def shuffle_array(self):
        random.shuffle(self.arr)
        self.build_steps()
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
        if not self.steps:
            return
        self.playing = not self.playing
        if self.playing:
            self.play_btn.setText("⏸ Pause")
            self.timer.start(int(self.speed.value() * 1000))
        else:
            self.play_btn.setText("▶ Play")
            self.timer.stop()

    def advance_step(self):
        if not self.steps:
            self.timer.stop(); return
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

    def draw_step(self):
        self.ax.clear()
        if not self.steps:
            self.ax.set_title("No steps")
            self.canvas.draw(); return
        step = self.steps[self.idx]
        arr = step["array"]
        n = len(arr)

        base = "#9aa0a6"
        colors = [base] * n
        green = "#34a853"

        # Mark merged/sorted ranges
        if step.get("sorted_range"):
            l, r = step["sorted_range"]
            if r >= l and 0 <= l < n and 0 <= r < n:
                for k in range(l, r+1):
                    colors[k] = green

        if step.get("sorted_tail") is not None:
            tail = step["sorted_tail"]
            for k in range(n - tail, n):
                colors[k] = green
        if step.get("sorted_prefix") is not None:
            pref = step["sorted_prefix"]
            for k in range(pref):
                colors[k] = green

        purple = "#a142f4"
        if step.get("pivot_index") is not None:
            pi = step["pivot_index"]
            if 0 <= pi < n: colors[pi] = purple
        if step.get("min_index") is not None:
            mi = step["min_index"]
            if 0 <= mi < n: colors[mi] = purple

        if step.get("current_index") is not None:
            ci = step["current_index"]
            if 0 <= ci < n: colors[ci] = "#fdd663"

        if step.get("highlight"):
            i, j = step["highlight"]
            if 0 <= i < n: colors[i] = "#fbbc04"
            if 0 <= j < n: colors[j] = "#fbbc04"
            if step.get("swapped"):
                if 0 <= i < n: colors[i] = "#ea4335"
                if 0 <= j < n: colors[j] = "#ea4335"

        x = np.arange(n)
        self.ax.bar(x, arr, color=colors)
        self.ax.set_xticks([])
        self.ax.set_title(self.algo.currentText())
        self.ax.set_ylabel("Value")

        self.update_step_label()
        self.canvas.draw()