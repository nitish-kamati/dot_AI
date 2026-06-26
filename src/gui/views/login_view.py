"""
Login View
Responsibility: Captures email and password text from user.
Dispatches inputs to AuthController for credential validation.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QLabel
from PyQt6.QtCore import Qt, pyqtSignal

class LoginView(QWidget):
    """User account authentication screen view."""
    login_requested = pyqtSignal(str, str)
    register_requested = pyqtSignal(str, str, str)

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self) -> None:
        """Draws authentication forms."""
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Header title
        title = QLabel("Dot-AI Interview Coach")
        title.setObjectName("LoginTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Email Input
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email address")
        layout.addWidget(self.email_input)
        
        # Password Input
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.password_input)
        
        # Confirm Password Input (For registration)
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Confirm Password (for Registration)")
        self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.confirm_password_input)
        
        # Status feedback label
        self.status_label = QLabel("")
        self.status_label.setObjectName("StatusLabel")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)
        
        # Buttons layout
        btn_layout = QHBoxLayout()
        self.login_btn = QPushButton("Login")
        self.login_btn.clicked.connect(self._on_login_clicked)
        btn_layout.addWidget(self.login_btn)
        
        self.register_btn = QPushButton("Register")
        self.register_btn.clicked.connect(self._on_register_clicked)
        btn_layout.addWidget(self.register_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def show_error(self, message: str) -> None:
        """Displays error info to the user."""
        self.status_label.setText(message)
        self.status_label.setStyleSheet("color: #ef4444;")  # Dynamic error styling

    def show_success(self, message: str) -> None:
        """Displays validation success confirmations."""
        self.status_label.setText(message)
        self.status_label.setStyleSheet("color: #22c55e;")

    def _on_login_clicked(self) -> None:
        """Triggers login_requested signal."""
        self.login_requested.emit(self.email_input.text(), self.password_input.text())

    def _on_register_clicked(self) -> None:
        """Triggers register_requested signal."""
        self.register_requested.emit(
            self.email_input.text(), 
            self.password_input.text(), 
            self.confirm_password_input.text()
        )
