from PyQt5.QtWidgets import QMainWindow, QWidget, QTabWidget, QVBoxLayout
from ui.widgets.sort_widget import SortWidget
from ui.widgets.graph_widget import GraphWidget
from ui.widgets.grid_widget import GridWidget

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Algorithm Visualizer (DAA + AI)")
        self.resize(1200, 800)

        tabs = QTabWidget()
        tabs.addTab(SortWidget(), "Sorting (DAA)")
        tabs.addTab(GraphWidget(), "Graphs (DAA)")
        tabs.addTab(GridWidget(), "Pathfinding (AI)")

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.addWidget(tabs)
        self.setCentralWidget(container)