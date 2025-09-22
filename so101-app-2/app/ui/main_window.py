"""
Main window for the SO‑101 control suite.

This module composes the glass UI, including the CEVA logo header,
dashboard title, a central glass card widget, and a start button.  It
also bridges the backend event system to the UI.  Events are polled
periodically to update status and trigger UI notifications without
blocking the main thread.

All heavy work is offloaded to services managed by the dispatcher in
the `services` package.  UI actions (such as clicking the Start
Automation button) post commands into the command queue.
"""

import sys
import threading
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QTextEdit,
    QHBoxLayout,
)

from .glass_card import GlassCard
from ..services.dispatcher import command_q, event_q, Command, Event


class MainWindow(QMainWindow):
    """Top‑level application window."""

    def __init__(self, assets_dir: Path):
        super().__init__()
        self.setWindowTitle("SO‑101 Control Suite")
        self.setMinimumSize(960, 640)

        self.assets_dir = assets_dir

        # Root layout
        central = QWidget()
        central_layout = QVBoxLayout(central)
        central_layout.setContentsMargins(40, 40, 40, 40)
        central_layout.setSpacing(16)

        # Logo
        logo_label = QLabel()
        logo_label.setObjectName("logoLabel")
        logo_label.setAlignment(Qt.AlignCenter)
        logo_path = assets_dir / "CEVA_Logo_Blue_HR.jpg"
        pix = QPixmap(str(logo_path))
        if not pix.isNull():
            pix = pix.scaledToWidth(240, Qt.SmoothTransformation)
            logo_label.setPixmap(pix)
        central_layout.addWidget(logo_label)

        # Title text
        title_label = QLabel("Dashboard")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignCenter)
        central_layout.addWidget(title_label)

        # Glass card with placeholders
        card_logo_path = assets_dir / "CEVA_Logo_Blue_HR.jpg"
        self.glass_card = GlassCard(logo_path=str(card_logo_path))
        # Customize the inner labels
        self.glass_card.titleLabel.setText("Ready")
        self.glass_card.subtitleLabel.setText("Click the button to start automation")
        central_layout.addWidget(self.glass_card, alignment=Qt.AlignCenter)

        # Start button
        button = QPushButton("Start Automation")
        button.clicked.connect(self.start_automation)
        central_layout.addWidget(button, alignment=Qt.AlignCenter)

        # Activity log (simple text area)
        self.log_widget = QTextEdit()
        self.log_widget.setReadOnly(True)
        self.log_widget.setFixedHeight(120)
        central_layout.addWidget(self.log_widget)

        self.setCentralWidget(central)

        # Apply stylesheet
        qss_path = Path(__file__).resolve().parent / "styles.qss"
        with open(qss_path, "r", encoding="utf-8") as f:
            self.setStyleSheet(f.read())

        # Event polling timer
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.process_events)
        self._timer.start(100)

    def start_automation(self):
        """Send a command to begin the automation workflow."""
        self.log("Sending start_automation command")
        command_q.put(Command(name="start_automation", payload={"profile": "default"}))

    def process_events(self):
        """Poll the event queue and update the UI accordingly."""
        while True:
            try:
                evt: Event = event_q.get_nowait()
            except Exception:
                break
            # Dispatch events based on topic
            if evt.topic == "worker.started":
                self.log(f"Worker {evt.payload['worker']} started")
            elif evt.topic == "worker.error":
                self.log(f"Error in {evt.payload['worker']}: {evt.payload['error']}")
                self.glass_card.titleLabel.setText("Error")
                self.glass_card.subtitleLabel.setText(evt.payload['error'])
            elif evt.topic == "automation.progress":
                # Example: update progress bar or card subtitle
                self.glass_card.titleLabel.setText(evt.payload.get('stage', ''))
                self.glass_card.subtitleLabel.setText(evt.payload.get('message', ''))
                self.log(evt.payload.get('message', ''))
            elif evt.topic == "automation.complete":
                self.glass_card.titleLabel.setText("Complete")
                self.glass_card.subtitleLabel.setText("Automation finished")
                self.log("Automation flow completed")
            elif evt.topic == "worker.restart":
                self.log(f"Restarted worker {evt.payload['name']}")
            else:
                self.log(f"Event: {evt.topic} – {evt.payload}")

    def log(self, msg: str):
        self.log_widget.append(msg)


def run_gui():
    app = QApplication(sys.argv)
    assets_dir = Path(__file__).resolve().parents[2] / "assets"
    window = MainWindow(assets_dir)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(run_gui())