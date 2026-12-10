"""
Модуль: main.py (Этап 3)
Назначение: Запуск приложения с вкладками 'База вещей', 'База лекал' и 'Анализатор состава ткани'.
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
from features.fabric_analyzer import FabricAnalyzerTab
from features.patterns_tab import PatternsTab
from features.wardrobe_tab import WardrobeTab
from styles import DARK_GREEN_QSS


class MainWorkspace(QWidget):
    """Рабочее пространство Этапа 3: верхняя панель с тремя вкладками."""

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

        self.btn_nav_wardrobe = QPushButton("База вещей")
        self.btn_nav_patterns = QPushButton("База лекал")
        self.btn_nav_fabric = QPushButton("Анализатор состава ткани")

        self.nav_buttons = [self.btn_nav_wardrobe, self.btn_nav_patterns, self.btn_nav_fabric]
        for idx, btn in enumerate(self.nav_buttons):
            btn.clicked.connect(lambda checked=False, i=idx: self._switch_tab(i))
            t_layout.addWidget(btn)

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

        self.stack = QStackedWidget()
        self.wardrobe_tab = WardrobeTab(self.db, self.user_id)
        self.patterns_tab = PatternsTab(self.db, self.user_id, on_patterns_changed=self.wardrobe_tab.refresh)
        self.fabric_tab = FabricAnalyzerTab(self.db, self.user_id)

        self.stack.addWidget(self.wardrobe_tab)
        self.stack.addWidget(self.patterns_tab)
        self.stack.addWidget(self.fabric_tab)
        root.addWidget(self.stack, 1)

        self._switch_tab(0)

    def _switch_tab(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        for idx, btn in enumerate(self.nav_buttons):
            btn.setObjectName("NavBtnActive" if idx == index else "NavBtn")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        if index == 0:
            self.wardrobe_tab.refresh()
        elif index == 1:
            self.patterns_tab.refresh()
        elif index == 2:
            self.fabric_tab.refresh()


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