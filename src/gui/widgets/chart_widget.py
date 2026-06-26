"""
Chart Widget
Responsibility: Embeds Matplotlib figures inside PyQt layouts.
Plots scoring profiles, performance trends, and category mastery details.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout
import matplotlib
matplotlib.use("QtAgg") # Configure Qt backend integration
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class ChartWidget(QWidget):
    """Matplotlib embedded canvas container widget."""
    
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self) -> None:
        """Sets up layout and connects canvas figures."""
        layout = QVBoxLayout()
        
        # Create matplotlib figure and connect to canvas
        self.figure = Figure(figsize=(7, 4), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        
        self.setLayout(layout)
        self.plot_empty()

    def plot_empty(self) -> None:
        """Initializes empty plot template with standard metrics labels."""
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        
        # Style chart labels
        ax.set_title("Scoring History", color="#ffffff")
        ax.set_xlabel("Mock Sessions", color="#94a3b8")
        ax.set_ylabel("Rubric Score (out of 10)", color="#94a3b8")
        
        # Configure chart dark colors styling matching our style theme
        self.figure.patch.set_facecolor("#1e293b")  # slate-800
        ax.set_facecolor("#0f172a")                 # slate-900
        ax.spines['bottom'].set_color('#475569')
        ax.spines['left'].set_color('#475569')
        ax.spines['top'].set_color('#0f172a')
        ax.spines['right'].set_color('#0f172a')
        ax.tick_params(colors='#94a3b8')
        
        self.canvas.draw()

    def plot_trends(self, trends: list) -> None:
        """Plots historical session results over time."""
        self.figure.clear()
        
        if not trends:
            self.plot_empty()
            return
            
        # Draw 2 subplots side-by-side
        ax1 = self.figure.add_subplot(121)
        ax2 = self.figure.add_subplot(122)
        
        # Color styling
        self.figure.patch.set_facecolor("#1e293b")
        for ax in [ax1, ax2]:
            ax.set_facecolor("#0f172a")
            ax.spines['bottom'].set_color('#475569')
            ax.spines['left'].set_color('#475569')
            ax.spines['top'].set_color('#0f172a')
            ax.spines['right'].set_color('#0f172a')
            ax.tick_params(colors='#94a3b8')
            
        # 1. Line plot on ax1 (Rubric scores trends over time)
        x = list(range(1, len(trends) + 1))
        overall = [t["overall_score"] for t in trends]
        tech = [t["technical_score"] for t in trends]
        comm = [t["communication_score"] for t in trends]
        conf = [t["confidence_score"] for t in trends]
        
        ax1.plot(x, overall, marker='o', color='#6366f1', linewidth=2, label="Overall")
        ax1.plot(x, tech, marker='s', color='#22c55e', linewidth=1.5, linestyle='--', label="Technical")
        ax1.plot(x, comm, marker='^', color='#eab308', linewidth=1.5, linestyle=':', label="Comm.")
        ax1.plot(x, conf, marker='x', color='#ec4899', linewidth=1.5, linestyle='-.', label="Confidence")
        
        ax1.set_title("Scoring Dimensions Trend", color="#ffffff", fontsize=10)
        ax1.set_xlabel("Sessions", color="#94a3b8")
        ax1.set_ylabel("Score (0-10)", color="#94a3b8")
        ax1.legend(facecolor='#1e293b', edgecolor='#475569', labelcolor='#ffffff', fontsize=8)
        ax1.set_xticks(x)
        ax1.set_ylim(0, 10.5)
        
        # 2. Bar chart on ax2 (Comparison of recent overall scores)
        bar_trends = trends[-5:]
        bar_x = list(range(1, len(bar_trends) + 1))
        bar_scores = [t["overall_score"] for t in bar_trends]
        bar_labels = [t["role_title"][:10] for t in bar_trends]
        
        ax2.bar(bar_x, bar_scores, color='#818cf8', width=0.4, align='center')
        ax2.set_title("Recent Sessions Performance", color="#ffffff", fontsize=10)
        ax2.set_xlabel("Recent Sessions", color="#94a3b8")
        ax2.set_ylabel("Overall Score", color="#94a3b8")
        ax2.set_xticks(bar_x)
        ax2.set_xticklabels(bar_labels, fontsize=8, rotation=15)
        ax2.set_ylim(0, 10.5)
        
        self.figure.tight_layout()
        self.canvas.draw()
