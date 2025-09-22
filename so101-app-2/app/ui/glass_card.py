"""
Reusable glass card widget for PySide6 applications.

The `GlassCard` widget implements a semi‑transparent container with a
blur effect to simulate a glassmorphism interface.  It relies on a
QGraphicsBlurEffect applied to the widget and expects external
styling via a CSS class `.glassCard` defined in the QSS stylesheet.
You can import this class into other projects to create consistent
glass panels.
"""

import os
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QFont
from PySide6.QtWidgets import (
    QLabel,
    QVBoxLayout,
    QWidget,
    QGraphicsBlurEffect,
)


class GlassCard(QWidget):
    """A frosted glass panel with optional logo and text."""

    def __init__(self, parent=None, logo_path=None, blur_radius=0):
        super().__init__(parent)
        # Set the stylesheet class name so QSS rules apply
        self.setObjectName("glassCard")

        # Apply blur effect (disabled for better visibility)
        if blur_radius > 0:
            blur = QGraphicsBlurEffect(self)
            blur.setBlurRadius(blur_radius)
            self.setGraphicsEffect(blur)

        # Layout for contents
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(8)

        # Logo
        if logo_path and os.path.exists(logo_path):
            logo = QLabel()
            logo.setObjectName("logoLabel")
            logo.setAlignment(Qt.AlignCenter)
            pix = QPixmap(logo_path)
            if not pix.isNull():
                pix = pix.scaledToWidth(180, Qt.SmoothTransformation)
                logo.setPixmap(pix)
            layout.addWidget(logo)

        # Title placeholder
        self.titleLabel = QLabel("Title")
        self.titleLabel.setObjectName("titleLabel")
        self.titleLabel.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.titleLabel)

        # Subtitle placeholder
        self.subtitleLabel = QLabel("Subtitle")
        self.subtitleLabel.setObjectName("subtitleLabel")
        self.subtitleLabel.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.subtitleLabel)