"""
navigation_window.py

Defines the high‑level navigation interface for the SO‑101 control suite.
The UI replicates the layout of the reference phospho app with a
sidebar navigation on the left and stacked content pages on the
right.  Each page uses a glass card layout to group related
information and controls.

The sidebar uses a QTreeWidget to organise pages into categories:
  * Dashboard
  * Control & Record (Control Robot, Browse Datasets, Calibration)
  * AI & Training (AI Training, AI Control)
  * Advanced Settings (Admin Config, API Documentation, Camera Overview, Network Management)

Selecting an item in the tree switches the `QStackedWidget` to the
corresponding page.  The QSS stylesheet defined in `styles.qss` is
applied to give a glassmorphism appearance.
"""

from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QPixmap, QImage
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QTreeWidget,
    QTreeWidgetItem,
    QWidget,
    QStackedWidget,
    QHBoxLayout,
    QVBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QFormLayout,
    QLineEdit,
    QProgressBar,
    QTabWidget,
    QSlider,
    QFrame,
    QSizePolicy,
    QCheckBox,
    QComboBox,
)

from .glass_card import GlassCard
from ..services.service_manager import ServiceManager


class NavigationWindow(QMainWindow):
    def __init__(self, assets_dir: Path):
        super().__init__()
        self.setWindowTitle("SO‑101 Control Suite")
        self.setMinimumSize(1024, 768)
        self.resize(1400, 900)
        self.assets_dir = assets_dir
        
        # Camera-related attributes
        self.camera_captures = {}  # Store camera capture objects
        self.camera_timers = {}    # Store camera update timers
        self.camera_labels = {}    # Store camera display labels
        
        # Initialize service manager
        data_dir = Path(__file__).parent.parent.parent / "data"
        data_dir.mkdir(exist_ok=True)
        self.service_manager = ServiceManager(data_dir)
        self.service_manager.start_all_services()

        # Root layout: horizontal split of sidebar and content
        central = QWidget()
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Sidebar navigation
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setObjectName("navigationTree")
        self.tree.setMinimumWidth(250)
        self.tree.setMaximumWidth(350)
        self.tree.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        # Populate the tree
        self._populate_tree()
        self.tree.expandAll()
        root_layout.addWidget(self.tree, 0)

        # Stacked content area
        self.pages = QStackedWidget()
        self.pages.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        root_layout.addWidget(self.pages, 1)

        self.setCentralWidget(central)

        # Create pages and map to tree items
        self.page_map = {}
        self._create_pages()

        # Apply stylesheet
        qss_path = Path(__file__).resolve().parent / "styles.qss"
        with open(qss_path, "r", encoding="utf-8") as f:
            self.setStyleSheet(f.read())

        # Connect navigation
        self.tree.currentItemChanged.connect(self._on_item_changed)
        # Select the first item (Dashboard) by default
        self.tree.setCurrentItem(self.tree.topLevelItem(0))
        
        # Enable responsive behavior
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Connect resize event for responsive updates
        self.resizeEvent = self._on_resize_event

    def _populate_tree(self):
        """Define the sidebar structure."""
        # Dashboard (top-level)
        dash_item = QTreeWidgetItem(["Dashboard"])
        self.tree.addTopLevelItem(dash_item)

        # Control & Record
        cr_parent = QTreeWidgetItem(["Control & Record"])
        cr_ctrl = QTreeWidgetItem(["Control Robot"])
        cr_data = QTreeWidgetItem(["Browse Datasets"])
        cr_calib = QTreeWidgetItem(["Calibration"])
        cr_parent.addChildren([cr_ctrl, cr_data, cr_calib])
        self.tree.addTopLevelItem(cr_parent)

        # AI & Training
        ai_parent = QTreeWidgetItem(["AI & Training"])
        ai_train = QTreeWidgetItem(["AI Training"])
        ai_control = QTreeWidgetItem(["AI Control"])
        ai_parent.addChildren([ai_train, ai_control])
        self.tree.addTopLevelItem(ai_parent)

        # Advanced Settings
        adv_parent = QTreeWidgetItem(["Advanced Settings"])
        adv_admin = QTreeWidgetItem(["Admin Configuration"])
        adv_api = QTreeWidgetItem(["API Documentation"])
        adv_camera = QTreeWidgetItem(["Camera Overview"])
        adv_net = QTreeWidgetItem(["Network Management"])
        adv_parent.addChildren([adv_admin, adv_api, adv_camera, adv_net])
        self.tree.addTopLevelItem(adv_parent)

    def _create_pages(self):
        """Create content pages and store them in the stack."""
        # Dashboard
        dash_page = self._create_dashboard_page()
        self.page_map["Dashboard"] = dash_page
        self.pages.addWidget(dash_page)

        # Control Robot
        ctrl_page = self._create_control_page()
        self.page_map["Control Robot"] = ctrl_page
        self.pages.addWidget(ctrl_page)

        # Browse Datasets
        data_page = self._create_datasets_page()
        self.page_map["Browse Datasets"] = data_page
        self.pages.addWidget(data_page)

        # Calibration
        calib_page = self._create_calibration_page()
        self.page_map["Calibration"] = calib_page
        self.pages.addWidget(calib_page)

        # AI Training
        train_page = self._create_ai_training_page()
        self.page_map["AI Training"] = train_page
        self.pages.addWidget(train_page)

        # AI Control
        aictrl_page = self._create_ai_control_page()
        self.page_map["AI Control"] = aictrl_page
        self.pages.addWidget(aictrl_page)

        # Admin Configuration
        admin_page = self._create_admin_page()
        self.page_map["Admin Configuration"] = admin_page
        self.pages.addWidget(admin_page)

        # API Documentation
        api_page = self._create_api_page()
        self.page_map["API Documentation"] = api_page
        self.pages.addWidget(api_page)

        # Camera Overview
        cam_page = self._create_camera_page()
        self.page_map["Camera Overview"] = cam_page
        self.pages.addWidget(cam_page)

        # Network Management
        net_page = self._create_network_page()
        self.page_map["Network Management"] = net_page
        self.pages.addWidget(net_page)

    def _on_item_changed(self, current: QTreeWidgetItem, previous: QTreeWidgetItem):
        if not current:
            return
        key = current.text(0)
        
        # Handle special cases for parent items
        if key == "Dashboard":
            # Dashboard is a special case - always switch to it
            page = self.page_map.get(key)
            if page:
                idx = self.pages.indexOf(page)
                if idx != -1:
                    self.pages.setCurrentIndex(idx)
            return
        
        # If parent item clicked, expand/collapse but do not switch page
        if current.childCount() > 0:
            return
            
        page = self.page_map.get(key)
        if page:
            idx = self.pages.indexOf(page)
            if idx != -1:
                self.pages.setCurrentIndex(idx)
    
    def _on_resize_event(self, event):
        """Handle window resize events for responsive behavior."""
        super().resizeEvent(event)
        
        # Update camera grid layout if on camera page
        if hasattr(self, 'camera_page') and self.pages.currentWidget() == self.camera_page:
            # Force layout update for camera grid
            self.camera_page.update()
        
        # Update dashboard grid layout if on dashboard page
        current_page = self.pages.currentWidget()
        if current_page and hasattr(current_page, 'layout'):
            current_page.update()

    # Page factory methods
    def _create_dashboard_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)
        
        # Header with logo and title
        header_layout = QHBoxLayout()
        
        # Logo
        logo_label = QLabel()
        logo_label.setObjectName("logoLabel")
        logo_pixmap = QPixmap(str(self.assets_dir / "CEVA_Logo_Blue_HR.jpg"))
        if not logo_pixmap.isNull():
            logo_pixmap = logo_pixmap.scaledToWidth(100, Qt.SmoothTransformation)
            logo_label.setPixmap(logo_pixmap)
        header_layout.addWidget(logo_label)
        
        # Title and subtitle
        title_layout = QVBoxLayout()
        title_layout.setSpacing(4)
        title = QLabel("SO-101 Control Suite")
        title.setStyleSheet("font-size: 32px; font-weight: 700; color: #212529; margin: 0;")
        subtitle = QLabel("Advanced Robotic Arm Control & AI Training Platform")
        subtitle.setStyleSheet("font-size: 16px; color: #6c757d; margin: 0;")
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        header_layout.addLayout(title_layout)
        
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        # Create responsive card grid
        grid_layout = QGridLayout()
        grid_layout.setSpacing(24)
        grid_layout.setColumnStretch(0, 1)
        grid_layout.setColumnStretch(1, 1)
        grid_layout.setRowStretch(0, 1)
        grid_layout.setRowStretch(1, 1)
        
        # Control and Record Card
        control_card = self._create_modern_dashboard_card(
            "🎮 Control & Record",
            "Control your SO-101 robotic arms and record datasets for training. Access real-time control, dataset management, and calibration tools.",
            [
                ("Control", "success"),
                ("Browse Datasets", "secondary"),
                ("Calibration", "secondary")
            ]
        )
        grid_layout.addWidget(control_card, 0, 0)
        
        # AI Training Card
        ai_card = self._create_modern_dashboard_card(
            "🤖 AI Training",
            "Train AI models on your recorded datasets and use them for autonomous control. Access training tools, model management, and inference capabilities.",
            [
                ("Train Model", "success"),
                ("Run Inference", "secondary"),
                ("Model Library", "secondary")
            ]
        )
        grid_layout.addWidget(ai_card, 0, 1)
        
        # Advanced Settings Card
        settings_card = self._create_modern_dashboard_card(
            "⚙️ Advanced Settings",
            "Configure system settings, manage devices, and access advanced features. Includes camera setup, network configuration, and API management.",
            [
                ("Camera Overview", "secondary"),
                ("Network Settings", "secondary"),
                ("API Documentation", "secondary")
            ]
        )
        grid_layout.addWidget(settings_card, 1, 0)
        
        # System Status Card
        status_card = self._create_modern_dashboard_card(
            "📊 System Status",
            "Monitor system health, device connections, and performance metrics. Real-time status updates and diagnostic information.",
            [
                ("View Status", "secondary"),
                ("Diagnostics", "secondary"),
                ("Logs", "secondary")
            ]
        )
        grid_layout.addWidget(status_card, 1, 1)
        
        layout.addLayout(grid_layout)
        layout.addStretch(1)
        return page

    def _create_modern_dashboard_card(self, title, description, buttons):
        """Create a modern dashboard card with title, description, and buttons."""
        card = QWidget()
        card.setProperty("class", "camera-panel")
        card.setMinimumSize(300, 200)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 20px; font-weight: 600; color: #212529; margin: 0;")
        layout.addWidget(title_label)
        
        # Description
        desc_label = QLabel(description)
        desc_label.setStyleSheet("font-size: 14px; color: #6c757d; line-height: 1.5; margin: 0;")
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)
        
        for btn_text, btn_class in buttons:
            btn = QPushButton(btn_text)
            btn.setProperty("class", btn_class)
            # Connect button to appropriate service
            self._connect_dashboard_button(btn, btn_text, title)
            button_layout.addWidget(btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        return card

    def _connect_dashboard_button(self, button, btn_text, card_title):
        """Connect dashboard button to appropriate service functionality."""
        if "🎮 Control & Record" in card_title:
            if btn_text == "Control":
                button.clicked.connect(self._on_control_robot_clicked)
            elif btn_text == "Browse Datasets":
                button.clicked.connect(self._on_browse_datasets_clicked)
            elif btn_text == "Calibration":
                button.clicked.connect(self._on_calibration_clicked)
        
        elif "🤖 AI Training" in card_title:
            if btn_text == "AI Training":
                button.clicked.connect(self._on_ai_training_clicked)
            elif btn_text == "AI Control":
                button.clicked.connect(self._on_ai_control_clicked)
            elif btn_text == "Model Management":
                button.clicked.connect(self._on_model_management_clicked)
        
        elif "⚙️ Advanced Settings" in card_title:
            if btn_text == "Admin Config":
                button.clicked.connect(self._on_admin_config_clicked)
            elif btn_text == "API Documentation":
                button.clicked.connect(self._on_api_docs_clicked)
            elif btn_text == "Camera Overview":
                button.clicked.connect(self._on_camera_overview_clicked)
            elif btn_text == "Network Management":
                button.clicked.connect(self._on_network_management_clicked)
        
        elif "📊 System Status" in card_title:
            if btn_text == "System Health":
                button.clicked.connect(self._on_system_health_clicked)
            elif btn_text == "Logs":
                button.clicked.connect(self._on_logs_clicked)
            elif btn_text == "Diagnostics":
                button.clicked.connect(self._on_diagnostics_clicked)

    # Dashboard button event handlers
    def _on_control_robot_clicked(self):
        """Handle Control Robot button click."""
        try:
            # Switch to control page
            control_page = self.page_map.get("Control Robot")
            if control_page:
                idx = self.pages.indexOf(control_page)
                if idx != -1:
                    self.pages.setCurrentIndex(idx)
            # Start robot control service
            success = self.service_manager.start_robot_control()
            if success:
                print("Robot control started successfully")
            else:
                print("Failed to start robot control")
        except Exception as e:
            print(f"Error starting robot control: {e}")

    def _on_browse_datasets_clicked(self):
        """Handle Browse Datasets button click."""
        try:
            # Switch to datasets page
            datasets_page = self.page_map.get("Browse Datasets")
            if datasets_page:
                idx = self.pages.indexOf(datasets_page)
                if idx != -1:
                    self.pages.setCurrentIndex(idx)
            # Load datasets using LeRobot
            datasets = self.service_manager.get_available_datasets()
            print(f"Available LeRobot datasets: {len(datasets)} datasets")
        except Exception as e:
            print(f"Error loading datasets: {e}")

    def _on_calibration_clicked(self):
        """Handle Calibration button click."""
        try:
            # Switch to calibration page
            calibration_page = self.page_map.get("Calibration")
            if calibration_page:
                idx = self.pages.indexOf(calibration_page)
                if idx != -1:
                    self.pages.setCurrentIndex(idx)
            print("Calibration page opened")
        except Exception as e:
            print(f"Error opening calibration: {e}")

    def _on_ai_training_clicked(self):
        """Handle AI Training button click."""
        try:
            # Switch to AI training page
            training_page = self.page_map.get("AI Training")
            if training_page:
                idx = self.pages.indexOf(training_page)
                if idx != -1:
                    self.pages.setCurrentIndex(idx)
            # Start AI training using LeRobot
            success = self.service_manager.train_policy("so101_dataset", "so101_policy")
            if success:
                print("AI training started successfully using LeRobot")
            else:
                print("Failed to start AI training")
        except Exception as e:
            print(f"Error opening AI training: {e}")

    def _on_ai_control_clicked(self):
        """Handle AI Control button click."""
        try:
            # Switch to AI control page
            control_page = self.page_map.get("AI Control")
            if control_page:
                idx = self.pages.indexOf(control_page)
                if idx != -1:
                    self.pages.setCurrentIndex(idx)
            print("AI Control page opened")
        except Exception as e:
            print(f"Error opening AI control: {e}")

    def _on_model_management_clicked(self):
        """Handle Model Management button click."""
        print("Model Management clicked - functionality to be implemented")

    def _on_admin_config_clicked(self):
        """Handle Admin Config button click."""
        try:
            # Switch to admin config page
            admin_page = self.page_map.get("Admin Configuration")
            if admin_page:
                idx = self.pages.indexOf(admin_page)
                if idx != -1:
                    self.pages.setCurrentIndex(idx)
            print("Admin Configuration page opened")
        except Exception as e:
            print(f"Error opening admin config: {e}")

    def _on_api_docs_clicked(self):
        """Handle API Documentation button click."""
        try:
            # Switch to API docs page
            api_page = self.page_map.get("API Documentation")
            if api_page:
                idx = self.pages.indexOf(api_page)
                if idx != -1:
                    self.pages.setCurrentIndex(idx)
            print("API Documentation page opened")
        except Exception as e:
            print(f"Error opening API docs: {e}")

    def _on_camera_overview_clicked(self):
        """Handle Camera Overview button click."""
        try:
            # Switch to camera page
            camera_page = self.page_map.get("Camera Overview")
            if camera_page:
                idx = self.pages.indexOf(camera_page)
                if idx != -1:
                    self.pages.setCurrentIndex(idx)
            print("Camera Overview page opened")
        except Exception as e:
            print(f"Error opening camera overview: {e}")

    def _on_network_management_clicked(self):
        """Handle Network Management button click."""
        try:
            # Switch to network page
            network_page = self.page_map.get("Network Management")
            if network_page:
                idx = self.pages.indexOf(network_page)
                if idx != -1:
                    self.pages.setCurrentIndex(idx)
            print("Network Management page opened")
        except Exception as e:
            print(f"Error opening network management: {e}")

    def _on_system_health_clicked(self):
        """Handle System Health button click."""
        try:
            # Get system status from service manager
            devices = self.service_manager.get_connected_devices()
            robot_status = self.service_manager.get_robot_status()
            print(f"System Health - Devices: {len(devices)}, Robot Status: {robot_status}")
        except Exception as e:
            print(f"Error getting system health: {e}")

    def _on_logs_clicked(self):
        """Handle Logs button click."""
        print("Logs clicked - functionality to be implemented")

    def _on_diagnostics_clicked(self):
        """Handle Diagnostics button click."""
        print("Diagnostics clicked - functionality to be implemented")

    def _on_start_control_clicked(self):
        """Handle Start Control button click."""
        try:
            # Connect to robot using LeRobot
            success = self.service_manager.connect_robot()
            if success:
                print("Robot connected successfully using LeRobot")
                # Update UI status
                self._update_control_status("Connected", "success")
            else:
                print("Failed to connect to robot")
                self._update_control_status("Failed to connect", "danger")
        except Exception as e:
            print(f"Error connecting to robot: {e}")
            self._update_control_status("Error: " + str(e), "danger")

    def _on_stop_control_clicked(self):
        """Handle Stop Control button click."""
        try:
            # Disconnect from robot using LeRobot
            success = self.service_manager.disconnect_robot()
            if success:
                print("Robot disconnected successfully")
                # Update UI status
                self._update_control_status("Disconnected", "secondary")
            else:
                print("Failed to disconnect from robot")
                self._update_control_status("Error disconnecting", "danger")
        except Exception as e:
            print(f"Error disconnecting from robot: {e}")
            self._update_control_status("Error: " + str(e), "danger")

    def _update_control_status(self, status_text, status_class):
        """Update control status display."""
        try:
            # Find and update status label in control page
            control_page = self.page_map.get("Control Robot")
            if control_page:
                # This would need to be implemented to find and update the status label
                print(f"Status updated: {status_text}")
        except Exception as e:
            print(f"Error updating control status: {e}")

    def _create_control_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)
        
        # Create recording control buttons
        recording_layout = QHBoxLayout()
        recording_layout.setSpacing(8)
        
        # REC button
        rec_btn = QPushButton("REC")
        rec_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: #ffffff;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        recording_layout.addWidget(rec_btn)
        
        # STOP button
        stop_btn = QPushButton("STOP")
        stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: #ffffff;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        recording_layout.addWidget(stop_btn)
        
        # DISCARD button
        discard_btn = QPushButton("DISCARD")
        discard_btn.setStyleSheet("""
            QPushButton {
                background-color: #ffc107;
                color: #212529;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e0a800;
            }
        """)
        recording_layout.addWidget(discard_btn)
        
        # Create a container widget for the recording buttons
        recording_widget = QWidget()
        recording_widget.setLayout(recording_layout)
        
        # Header with logo, title, and recording buttons
        self._add_page_header(layout, "🤖 Robot Control", right_widgets=[recording_widget])
        
        # Main control section in the middle
        main_control_layout = QVBoxLayout()
        main_control_layout.setSpacing(16)
        main_control_layout.setAlignment(Qt.AlignCenter)
        
        # Control buttons
        control_buttons_layout = QHBoxLayout()
        control_buttons_layout.setSpacing(16)
        control_buttons_layout.setAlignment(Qt.AlignCenter)
        
        start_btn = QPushButton("▶️ Start Control")
        start_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: #ffffff;
                border: none;
                padding: 12px 24px;
                border-radius: 6px;
                font-size: 16px;
                font-weight: bold;
                min-width: 150px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        start_btn.clicked.connect(self._on_start_control_clicked)
        control_buttons_layout.addWidget(start_btn)
        
        stop_btn = QPushButton("⏹️ Stop Control")
        stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: #ffffff;
                border: none;
                padding: 12px 24px;
                border-radius: 6px;
                font-size: 16px;
                font-weight: bold;
                min-width: 150px;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        stop_btn.clicked.connect(self._on_stop_control_clicked)
        control_buttons_layout.addWidget(stop_btn)
        
        main_control_layout.addLayout(control_buttons_layout)
        layout.addLayout(main_control_layout)
        
        # Robot selection section at the bottom
        robot_selection_card = QWidget()
        robot_selection_card.setProperty("class", "camera-panel")
        robot_selection_layout = QVBoxLayout(robot_selection_card)
        robot_selection_layout.setContentsMargins(20, 20, 20, 20)
        robot_selection_layout.setSpacing(16)
        
        # Title
        selection_title = QLabel("🦾 Robot Arm Selection")
        selection_title.setStyleSheet("font-size: 18px; font-weight: 600; color: #212529; margin: 0;")
        robot_selection_layout.addWidget(selection_title)
        
        # Robot selection grid
        selection_grid = QGridLayout()
        selection_grid.setSpacing(16)
        
        # Leader arm selection
        leader_label = QLabel("Leader Arm (Controlling)")
        leader_label.setStyleSheet("font-size: 14px; font-weight: 500; color: #495057;")
        selection_grid.addWidget(leader_label, 0, 0)
        
        leader_combo = QComboBox()
        leader_combo.addItems(["Select leader robot", "Robot 1", "Robot 2", "Robot 3"])
        leader_combo.setStyleSheet("""
            QComboBox {
                background-color: #ffffff;
                color: #212529;
                border: 1px solid #ced4da;
                padding: 8px 12px;
                border-radius: 4px;
                min-width: 200px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #495057;
                margin-right: 8px;
            }
        """)
        selection_grid.addWidget(leader_combo, 0, 1)
        
        # Follower arm selection
        follower_label = QLabel("Follower Arm (Controlled)")
        follower_label.setStyleSheet("font-size: 14px; font-weight: 500; color: #495057;")
        selection_grid.addWidget(follower_label, 1, 0)
        
        follower_combo = QComboBox()
        follower_combo.addItems(["Select follower robot", "Robot 1", "Robot 2", "Robot 3"])
        follower_combo.setStyleSheet("""
            QComboBox {
                background-color: #ffffff;
                color: #212529;
                border: 1px solid #ced4da;
                padding: 8px 12px;
                border-radius: 4px;
                min-width: 200px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #495057;
                margin-right: 8px;
            }
        """)
        selection_grid.addWidget(follower_combo, 1, 1)
        
        robot_selection_layout.addLayout(selection_grid)
        layout.addWidget(robot_selection_card)
        
        layout.addStretch(1)
        return page

    def _add_page_header(self, layout, title_text, show_logo=True, right_widgets=None):
        """Add a consistent header with logo and title to any page."""
        header_layout = QHBoxLayout()
        
        if show_logo:
            # Logo
            logo_label = QLabel()
            logo_label.setObjectName("logoLabel")
            logo_pixmap = QPixmap(str(self.assets_dir / "CEVA_Logo_Blue_HR.jpg"))
            if not logo_pixmap.isNull():
                logo_pixmap = logo_pixmap.scaledToWidth(100, Qt.SmoothTransformation)
                logo_label.setPixmap(logo_pixmap)
            else:
                logo_label.setText("CEVA")
                logo_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #007bff;")
            header_layout.addWidget(logo_label)
        
        # Title
        title = QLabel(title_text)
        title.setStyleSheet("font-size: 32px; font-weight: 700; color: #212529; margin: 0;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Add right widgets if provided
        if right_widgets:
            for widget in right_widgets:
                header_layout.addWidget(widget)
        
        layout.addLayout(header_layout)

    def _create_modern_control_card(self, title, status, description, buttons):
        """Create a modern control card with title, status, description, and buttons."""
        card = QWidget()
        card.setProperty("class", "camera-panel")
        card.setMinimumSize(400, 200)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 20px; font-weight: 600; color: #212529; margin: 0;")
        layout.addWidget(title_label)
        
        # Status
        status_label = QLabel(status)
        status_label.setStyleSheet("font-size: 16px; font-weight: 500; color: #dc3545; margin: 0;")
        layout.addWidget(status_label)
        
        # Description
        desc_label = QLabel(description)
        desc_label.setStyleSheet("font-size: 14px; color: #495057; line-height: 1.5; margin: 0;")
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)
        
        for btn_text, btn_class in buttons:
            btn = QPushButton(btn_text)
            btn.setProperty("class", btn_class)
            # Connect button to appropriate service
            self._connect_dashboard_button(btn, btn_text, title)
            button_layout.addWidget(btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        return card

    def _create_datasets_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)
        
        # Header with logo and title
        self._add_page_header(layout, "📊 Browse Datasets")
        
        # File list placeholder
        ds_card = GlassCard()
        ds_card.titleLabel.setText("Datasets")
        ds_card.subtitleLabel.setText("Your recorded datasets will appear here.")
        list_layout = QVBoxLayout()
        placeholder = QLabel("No datasets available.")
        placeholder.setAlignment(Qt.AlignCenter)
        list_layout.addWidget(placeholder)
        ds_card.layout().addLayout(list_layout)
        layout.addWidget(ds_card)
        # Add dataset button
        add_btn = QPushButton("Add dataset from hub")
        layout.addWidget(add_btn, alignment=Qt.AlignRight)
        layout.addStretch(1)
        return page

    def _create_calibration_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)
        
        # Header with logo and title
        self._add_page_header(layout, "⚙️ Calibration")
        
        # Tab widget for calibration and joint control
        tabs = QTabWidget()
        # Calibration tab
        tab_cal = QWidget()
        cal_layout = QVBoxLayout(tab_cal)
        cal_card = GlassCard()
        cal_card.titleLabel.setText("Prepare Your Robot")
        cal_card.subtitleLabel.setText("Safety Warning: Make sure you can safely catch your robot. Calibration disables torque.")
        pb = QProgressBar()
        pb.setMinimum(0)
        pb.setMaximum(100)
        pb.setValue(0)
        cal_card.layout().addWidget(pb)
        start_calib = QPushButton("Start Calibration")
        cal_card.layout().addWidget(start_calib)
        cal_layout.addWidget(cal_card)
        tabs.addTab(tab_cal, "Calibration")
        # Joint control tab
        tab_joint = QWidget()
        joint_layout = QVBoxLayout(tab_joint)
        joint_card = GlassCard()
        joint_card.titleLabel.setText("Joint Controls")
        joint_card.subtitleLabel.setText("Adjust joint positions (motor units)")
        slider_layout = QVBoxLayout()
        for i in range(1, 5):
            row = QHBoxLayout()
            label = QLabel(f"Joint {i}")
            slider = QSlider(Qt.Horizontal)
            slider.setRange(0, 4095)
            row.addWidget(label)
            row.addWidget(slider)
            slider_layout.addLayout(row)
        joint_card.layout().addLayout(slider_layout)
        joint_layout.addWidget(joint_card)
        tabs.addTab(tab_joint, "Joints control")
        layout.addWidget(tabs)
        layout.addStretch(1)
        return page

    def _create_ai_training_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)
        
        # Header with logo and title
        self._add_page_header(layout, "🤖 AI Training")
        
        train_card = GlassCard()
        train_card.titleLabel.setText("AI Training")
        train_card.subtitleLabel.setText("Teach your robot new skills by training a model.")
        train_btn = QPushButton("Train an AI Model")
        train_card.layout().addWidget(train_btn)
        layout.addWidget(train_card)
        layout.addStretch(1)
        return page

    def _create_ai_control_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)
        
        # Header with logo and title
        self._add_page_header(layout, "🎮 AI Control")
        
        ai_card = GlassCard()
        ai_card.titleLabel.setText("AI Control")
        ai_card.subtitleLabel.setText("Control your robot with Artificial Intelligence.")
        go_btn = QPushButton("Start AI Control")
        ai_card.layout().addWidget(go_btn)
        layout.addWidget(ai_card)
        layout.addStretch(1)
        return page

    def _create_admin_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)
        
        # Header with logo and title
        self._add_page_header(layout, "⚙️ Administration")
        
        api_card = GlassCard()
        api_card.titleLabel.setText("API Key Settings")
        api_card.subtitleLabel.setText("Enter your tokens for Hugging Face and WandB.")
        form = QFormLayout()
        hf_edit = QLineEdit(); hf_edit.setPlaceholderText("Hugging Face token")
        wandb_edit = QLineEdit(); wandb_edit.setPlaceholderText("WandB token")
        form.addRow("Hugging Face token", hf_edit)
        form.addRow("Weights & Biases token", wandb_edit)
        api_card.layout().addLayout(form)
        save_btn = QPushButton("Save tokens")
        api_card.layout().addWidget(save_btn)
        layout.addWidget(api_card)
        # Recording & Dataset settings card
        rec_card = GlassCard()
        rec_card.titleLabel.setText("Recording & Dataset Settings")
        rec_card.subtitleLabel.setText("Configure data recording and dataset properties.")
        rec_form = QFormLayout()
        rec_size = QLineEdit(); rec_size.setPlaceholderText("320x240")
        rec_freq = QLineEdit(); rec_freq.setPlaceholderText("30")
        ds_name = QLineEdit(); ds_name.setPlaceholderText("example_dataset")
        task_instr = QLineEdit(); task_instr.setPlaceholderText("None")
        rec_form.addRow("Video size", rec_size)
        rec_form.addRow("Recording frequency (Hz)", rec_freq)
        rec_form.addRow("Dataset name", ds_name)
        rec_form.addRow("Task instruction", task_instr)
        rec_card.layout().addLayout(rec_form)
        layout.addWidget(rec_card)
        layout.addStretch(1)
        return page

    def _create_api_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)
        
        # Header with logo and title
        self._add_page_header(layout, "📚 API Documentation")
        
        api_card = GlassCard()
        api_card.titleLabel.setText("API Documentation")
        api_card.subtitleLabel.setText("Refer to the documentation for detailed API usage.")
        doc_btn = QPushButton("Open API Docs")
        api_card.layout().addWidget(doc_btn)
        layout.addWidget(api_card)
        layout.addStretch(1)
        return page

    def _create_camera_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)
        
        # Store reference to the page for dynamic updates
        self.camera_page = page
        self.camera_page_layout = layout
        
        # Header with logo and title
        self._add_page_header(layout, "📷 Camera Overview")
        
        # Action buttons
        rescan_btn = QPushButton("🔄 Rescan Cameras")
        rescan_btn.setProperty("class", "secondary")
        rescan_btn.clicked.connect(self.rescan_cameras)
        layout.addWidget(rescan_btn)
        
        # Initial scan for available cameras
        self.available_cameras = self._scan_available_cameras()
        self._create_camera_widgets()
        
        layout.addStretch(1)
        return page

    def _create_network_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)
        
        # Header with logo and title
        self._add_page_header(layout, "🌐 Network Settings")
        
        net_card = GlassCard()
        net_card.titleLabel.setText("Connect to Network")
        net_card.subtitleLabel.setText("Enter the details of the Wi‑Fi network you want to connect to.")
        form = QFormLayout()
        ssid_edit = QLineEdit(); ssid_edit.setPlaceholderText("Network name")
        pwd_edit = QLineEdit(); pwd_edit.setPlaceholderText("Network password"); pwd_edit.setEchoMode(QLineEdit.Password)
        form.addRow("Network Name (SSID)", ssid_edit)
        form.addRow("Password", pwd_edit)
        conn_btn = QPushButton("Connect to Network")
        net_card.layout().addLayout(form)
        net_card.layout().addWidget(conn_btn)
        layout.addWidget(net_card)
        # LED status guide
        led_card = GlassCard()
        led_card.titleLabel.setText("LED Status Guide")
        led_card.subtitleLabel.setText("The LED on your control module indicates the network connection status.")
        guide = QLabel("• Solid Green: Connected to a network\n"
                       "• 4 Quick Blinks, Pause: Hotspot active\n"
                       "• Slow Blink: Issue, restart the Pi")
        guide.setWordWrap(True)
        led_card.layout().addWidget(guide)
        layout.addWidget(led_card)
        layout.addStretch(1)
        return page

    def _scan_available_cameras(self):
        """Scan for available cameras and return list of working camera IDs."""
        available_cameras = []
        try:
            import cv2
            # Test cameras 0-4
            for i in range(5):
                cap = cv2.VideoCapture(i)
                if cap.isOpened():
                    # Test if we can actually read a frame
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        available_cameras.append(i)
                    cap.release()
        except ImportError:
            pass
        except Exception:
            pass
        return available_cameras

    def _create_camera_widgets(self):
        """Create modern camera widgets for available cameras."""
        # Clear existing camera widgets (except header)
        for i in reversed(range(1, self.camera_page_layout.count() - 1)):  # Keep header and stretch
            item = self.camera_page_layout.itemAt(i)
            if item and item.widget():
                item.widget().deleteLater()
        
        # Create responsive grid layout for cameras
        if self.available_cameras:
            grid_layout = QGridLayout()
            grid_layout.setSpacing(24)
            # Make grid responsive
            grid_layout.setColumnStretch(0, 1)
            grid_layout.setColumnStretch(1, 1)
            
            for i, cam_id in enumerate(self.available_cameras):
                row = i // 2
                col = i % 2
                
                # Create modern camera card
                camera_card = self._create_modern_camera_card(cam_id)
                grid_layout.addWidget(camera_card, row, col)
            
            # Add grid to main layout
            self.camera_page_layout.insertLayout(1, grid_layout)
        else:
            # No cameras found - show empty state
            empty_state = self._create_empty_camera_state()
            self.camera_page_layout.insertWidget(1, empty_state)

    def _create_modern_camera_card(self, cam_id):
        """Create a modern camera card widget."""
        # Main card container
        card = QWidget()
        card.setProperty("class", "camera-panel")
        card.setMinimumSize(400, 300)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header with camera info
        header_layout = QHBoxLayout()
        camera_title = QLabel(f"📹 Camera {cam_id}")
        camera_title.setStyleSheet("font-size: 18px; font-weight: 600; color: #212529;")
        header_layout.addWidget(camera_title)
        
        # Status indicator
        status_label = QLabel("● Disconnected")
        status_label.setProperty("class", "status-disabled")
        header_layout.addWidget(status_label)
        self.camera_labels[f"status_{cam_id}"] = status_label
        
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        # Camera preview area
        preview_container = QWidget()
        preview_container.setStyleSheet("""
            background-color: #f8f9fa;
            border: 2px dashed #dee2e6;
            border-radius: 12px;
            min-height: 200px;
        """)
        preview_container.setMinimumHeight(200)
        
        preview_layout = QVBoxLayout(preview_container)
        preview_layout.setContentsMargins(16, 16, 16, 16)
        
        # Camera display
        camera_label = QLabel()
        camera_label.setAlignment(Qt.AlignCenter)
        camera_label.setText("📷\nNo Camera Feed\nClick Start to begin")
        camera_label.setStyleSheet("""
            color: #6c757d;
            font-size: 16px;
            font-weight: 500;
            background-color: transparent;
        """)
        camera_label.setScaledContents(True)
        self.camera_labels[cam_id] = camera_label
        preview_layout.addWidget(camera_label)
        
        layout.addWidget(preview_container)
        
        # Control buttons
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(12)
        
        # Start/Stop buttons with modern design
        start_btn = QPushButton("▶ Start")
        start_btn.setProperty("class", "success")
        start_btn.clicked.connect(lambda checked, cam=cam_id: self.start_camera_preview(cam))
        
        stop_btn = QPushButton("⏹ Stop")
        stop_btn.setProperty("class", "danger")
        stop_btn.clicked.connect(lambda checked, cam=cam_id: self.stop_camera_preview(cam))
        
        controls_layout.addWidget(start_btn)
        controls_layout.addWidget(stop_btn)
        controls_layout.addStretch()
        
        # Settings button
        settings_btn = QPushButton("⚙️")
        settings_btn.setProperty("class", "secondary")
        settings_btn.setFixedSize(40, 40)
        settings_btn.setStyleSheet("border-radius: 20px; font-size: 16px;")
        controls_layout.addWidget(settings_btn)
        
        layout.addLayout(controls_layout)
        
        # Camera info footer
        info_layout = QHBoxLayout()
        info_layout.addWidget(QLabel("Resolution: 640x480"))
        info_layout.addStretch()
        info_layout.addWidget(QLabel("FPS: 30"))
        
        layout.addLayout(info_layout)
        
        return card

    def _create_empty_camera_state(self):
        """Create empty state when no cameras are found."""
        empty_widget = QWidget()
        empty_layout = QVBoxLayout(empty_widget)
        empty_layout.setAlignment(Qt.AlignCenter)
        empty_layout.setSpacing(24)
        
        # Large icon
        icon_label = QLabel("📷")
        icon_label.setStyleSheet("font-size: 64px; color: #6c757d;")
        icon_label.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(icon_label)
        
        # Title
        title_label = QLabel("No Cameras Detected")
        title_label.setStyleSheet("font-size: 24px; font-weight: 600; color: #212529;")
        title_label.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(title_label)
        
        # Description
        desc_label = QLabel("Connect a camera and click 'Rescan Cameras' to get started")
        desc_label.setStyleSheet("font-size: 16px; color: #6c757d;")
        desc_label.setAlignment(Qt.AlignCenter)
        desc_label.setWordWrap(True)
        empty_layout.addWidget(desc_label)
        
        return empty_widget

    def start_camera_preview(self, camera_id: int):
        """Start camera preview for the specified camera ID."""
        try:
            import cv2
            
            # Check if camera is already running
            if camera_id in self.camera_captures:
                return
            
            # Try to open camera
            cap = cv2.VideoCapture(camera_id)
            if not cap.isOpened():
                self.camera_labels[camera_id].setText("📷\nCamera Not Available\nCheck connection")
                if f"status_{camera_id}" in self.camera_labels:
                    self.camera_labels[f"status_{camera_id}"].setText("● Error")
                    self.camera_labels[f"status_{camera_id}"].setProperty("class", "status-disabled")
                return
            
            # Store capture object
            self.camera_captures[camera_id] = cap
            
            # Create timer for updating frames
            timer = QTimer()
            timer.timeout.connect(lambda: self.update_camera_frame(camera_id))
            timer.start(33)  # ~30 FPS
            self.camera_timers[camera_id] = timer
            
            # Update UI
            self.camera_labels[camera_id].setText("📷\nStarting Camera...\nPlease wait")
            if f"status_{camera_id}" in self.camera_labels:
                self.camera_labels[f"status_{camera_id}"].setText("● Connecting...")
                self.camera_labels[f"status_{camera_id}"].setProperty("class", "status-disabled")
            
        except ImportError:
            self.camera_labels[camera_id].setText("📷\nOpenCV Not Available\nInstall opencv-python")
            if f"status_{camera_id}" in self.camera_labels:
                self.camera_labels[f"status_{camera_id}"].setText("● Error")
                self.camera_labels[f"status_{camera_id}"].setProperty("class", "status-disabled")
        except Exception as e:
            self.camera_labels[camera_id].setText(f"📷\nError: {str(e)}")
            if f"status_{camera_id}" in self.camera_labels:
                self.camera_labels[f"status_{camera_id}"].setText("● Error")
                self.camera_labels[f"status_{camera_id}"].setProperty("class", "status-disabled")

    def stop_camera_preview(self, camera_id: int):
        """Stop camera preview for the specified camera ID."""
        if camera_id in self.camera_captures:
            self.camera_captures[camera_id].release()
            del self.camera_captures[camera_id]
        
        if camera_id in self.camera_timers:
            self.camera_timers[camera_id].stop()
            del self.camera_timers[camera_id]
        
        self.camera_labels[camera_id].setText("📷\nNo Camera Feed\nClick Start to begin")
        if f"status_{camera_id}" in self.camera_labels:
            self.camera_labels[f"status_{camera_id}"].setText("● Disconnected")
            self.camera_labels[f"status_{camera_id}"].setProperty("class", "status-disabled")

    def update_camera_frame(self, camera_id: int):
        """Update camera frame display."""
        if camera_id not in self.camera_captures:
            return
        
        try:
            import cv2
            cap = self.camera_captures[camera_id]
            ret, frame = cap.read()
            
            if ret:
                # Convert BGR to RGB
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_frame.shape
                bytes_per_line = ch * w
                
                # Convert to QImage
                qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
                
                # Scale to fit label
                pixmap = QPixmap.fromImage(qt_image)
                scaled_pixmap = pixmap.scaled(
                    self.camera_labels[camera_id].size(),
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
                
                # Update label
                self.camera_labels[camera_id].setPixmap(scaled_pixmap)
                
                # Update status
                if f"status_{camera_id}" in self.camera_labels:
                    self.camera_labels[f"status_{camera_id}"].setText("● Connected")
                    self.camera_labels[f"status_{camera_id}"].setProperty("class", "status-enabled")
            else:
                self.camera_labels[camera_id].setText("📷\nCamera Error\nCheck connection")
                if f"status_{camera_id}" in self.camera_labels:
                    self.camera_labels[f"status_{camera_id}"].setText("● Error")
                    self.camera_labels[f"status_{camera_id}"].setProperty("class", "status-disabled")
                
        except Exception as e:
            self.camera_labels[camera_id].setText(f"📷\nError: {str(e)}")
            if f"status_{camera_id}" in self.camera_labels:
                self.camera_labels[f"status_{camera_id}"].setText("● Error")
                self.camera_labels[f"status_{camera_id}"].setProperty("class", "status-disabled")

    def rescan_cameras(self):
        """Rescan for available cameras and update UI dynamically."""
        # Stop all running cameras first
        for cam_id in list(self.camera_captures.keys()):
            self.stop_camera_preview(cam_id)
        
        # Scan for available cameras
        self.available_cameras = self._scan_available_cameras()
        
        # Recreate camera widgets with new camera list
        self._create_camera_widgets()


def run_navigation() -> int:
    app = QApplication.instance() or QApplication([])
    assets_dir = Path(__file__).resolve().parents[2] / "assets"
    win = NavigationWindow(assets_dir)
    win.show()
    return app.exec()