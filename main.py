"""
Модуль: main.py (Этап 1 — Участник 1)
Назначение: Запуск приложения с авторизацией и первой фичей 'База вещей'.
"""

import sys
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from auth_window import AuthWidget
from database import DatabaseManager
from features.wardrobe_tab import WardrobeTab
from styles import DARK_GREEN_QSS


class MainWorkspace(QWidget):
    """Рабочее пространство Этапа 1: верхняя панель и вкладка 'База вещей'."""

    def __init__(self, db: DatabaseManager, user_id: int, username: str, on_logout) -> None:
        super().__init__()
        self.db = db
        self.user_id = user_id
        self.username = username
        self.on_logout = on_logout
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(14)

        top_bar = QFrame()
        top_bar.setObjectName("TopBar")
        t_layout = QHBoxLayout(top_bar)
        t_layout.setContentsMargins(16, 10, 16, 10)

        brand = QLabel("Умный гардероб")
        brand.setStyleSheet("font-size: 16px; font-weight: bold; color: #34D399;")
        t_layout.addWidget(brand)
        t_layout.addSpacing(16)

        btn_nav_wardrobe = QPushButton("База вещей")
        btn_nav_wardrobe.setObjectName("NavBtnActive")
        t_layout.addWidget(btn_nav_wardrobe)

        t_layout.addStretch()

        user_lbl = QLabel(f"● {self.username}")
        user_lbl.setStyleSheet(
            "font-weight: bold; color: #F0FDF4; background-color: #133126; "
            "padding: 6px 12px; border-radius: 8px; border: 1px solid #2A5C48;"
        )
        t_layout.addWidget(user_lbl)

        btn_logout = QPushButton("Выйти")
        btn_logout.setObjectName("SecondaryBtn")
        btn_logout.clicked.connect(self.on_logout)
        t_layout.addWidget(btn_logout)

        root.addWidget(top_bar)

        self.wardrobe_tab = WardrobeTab(self.db, self.user_id)
        root.addWidget(self.wardrobe_tab, 1)


class SmartWardrobeApp(QMainWindow):
    """Главное окно приложения."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Умный гардероб")
        self.resize(1040, 680)
        self.db = DatabaseManager()

        self.root_stack = QStackedWidget()
        self.setCentralWidget(self.root_stack)

        self.auth_widget = AuthWidget(self.db, on_login_success=self._on_login)
        self.root_stack.addWidget(self.auth_widget)
        self.workspace = None

    def _on_login(self, user_id: int, username: str) -> None:
        try:
            if self.workspace:
                self.root_stack.removeWidget(self.workspace)
                self.workspace.deleteLater()
            self.workspace = MainWorkspace(self.db, user_id, username, on_logout=self._on_logout)
            self.root_stack.addWidget(self.workspace)
            self.root_stack.setCurrentWidget(self.workspace)
        except Exception as exc:
            QMessageBox.critical(self, "Ошибка запуска кабинета", str(exc))

    def _on_logout(self) -> None:
        self.root_stack.setCurrentWidget(self.auth_widget)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_GREEN_QSS)
    window = SmartWardrobeApp()
    window.show()
    sys.exit(app.exec())