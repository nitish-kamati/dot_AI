"""
Audio Recorder Widget
Responsibility: Reusable view component displaying active recording time,
mic level indicator animations, and mic permission diagnostics.
"""
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import QTimer, pyqtSignal

class AudioRecorderWidget(QWidget):
    """Visual panel representing recording gauges and timer indicators."""
    tick = pyqtSignal(int) # Emits active duration seconds

    def __init__(self):
        super().__init__()
        self.duration_sec = 0
        self._timer = QTimer()
        self._timer.timeout.connect(self._on_timer_tick)
        self.init_ui()

    def init_ui(self) -> None:
        """Sets up layout, labels, and progress bars."""
        layout = QHBoxLayout()
        
        # Mic icon label
        self.icon_label = QLabel("🎤")
        self.icon_label.setObjectName("MicIcon")
        layout.addWidget(self.icon_label)
        
        # Timer tracker
        self.time_label = QLabel("00:00")
        self.time_label.setObjectName("MicTimer")
        layout.addWidget(self.time_label)
        
        # Audio level simulated bar
        self.level_bar = QProgressBar()
        self.level_bar.setRange(0, 100)
        self.level_bar.setValue(0)
        self.level_bar.setTextVisible(False)
        layout.addWidget(self.level_bar)
        
        self.setLayout(layout)

    def start_widget(self) -> None:
        """Starts timer loops and simulated sound levels updates."""
        self.duration_sec = 0
        self.time_label.setText("00:00")
        self.level_bar.setValue(10)
        self._timer.start(1000) # Tick every second

    def stop_widget(self) -> int:
        """Stops widget active updates and returns total seconds recorded."""
        self._timer.stop()
        self.level_bar.setValue(0)
        return self.duration_sec

    def _on_timer_tick(self) -> None:
        """Ticks timer and updates labels."""
        self.duration_sec += 1
        mins = self.duration_sec // 60
        secs = self.duration_sec % 60
        self.time_label.setText(f"{mins:02d}:{secs:02d}")
        self.tick.emit(self.duration_sec)
        
        # Mock mic level shifts
        import random
        self.level_bar.setValue(random.randint(10, 85))
