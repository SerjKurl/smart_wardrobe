"""
Модуль: auth_window.py (Этап 1 — Участник 1)
Назначение: Виджет авторизации и регистрации пользователей.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)
from database import DatabaseManager


class AuthWidget(QWidget):
    """Экран входа и создания аккаунта."""

    def __init__(self, db: DatabaseManager, on_login_success) -> None:
        super().__init__()
        self.db = db
        self.on_login_success = on_login_success
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.stack = QStackedWidget()
        self.stack.setFixedSize(400, 440)

        # Карточка авторизации
        login_card = QFrame()
        login_card.setObjectName("Card")
        l_layout = QVBoxLayout(login_card)
        l_layout.setContentsMargins(28, 26, 28, 26)
        l_layout.setSpacing(8)

        l_title = QLabel("Авторизация")
        l_title.setObjectName("TitleLabel")
        l_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        l_sub = QLabel("Умный гардероб")
        l_sub.setObjectName("SubTitleLabel")
        l_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.login_input = QLineEdit("Джейсон Стэтхэм")
        self.login_input.setPlaceholderText("Введите логин")
        self.pass_input = QLineEdit("1234")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_input.setPlaceholderText("Введите пароль")

        btn_login = QPushButton("Войти")
        btn_login.setObjectName("PrimaryBtn")
        btn_login.clicked.connect(self._handle_login)

        to_reg_row = QHBoxLayout()
        to_reg_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        to_reg_row.setSpacing(4)
        to_reg_lbl = QLabel("Нет аккаунта?")
        to_reg_lbl.setStyleSheet("color: #D1FAE5; font-size: 13px; background: transparent;")
        btn_to_reg = QPushButton("Зарегистрируйтесь")
        btn_to_reg.setObjectName("LinkBtn")
        btn_to_reg.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        to_reg_row.addWidget(to_reg_lbl)
        to_reg_row.addWidget(btn_to_reg)

        l_layout.addWidget(l_title)
        l_layout.addWidget(l_sub)
        l_layout.addSpacing(10)
        l_layout.addWidget(QLabel("Логин", objectName="FieldLabel"))
        l_layout.addWidget(self.login_input)
        l_layout.addSpacing(4)
        l_layout.addWidget(QLabel("Пароль", objectName="FieldLabel"))
        l_layout.addWidget(self.pass_input)
        l_layout.addSpacing(10)
        l_layout.addWidget(btn_login)
        l_layout.addSpacing(8)
        l_layout.addLayout(to_reg_row)
        l_layout.addStretch()

        # Карточка регистрации
        reg_card = QFrame()
        reg_card.setObjectName("Card")
        r_layout = QVBoxLayout(reg_card)
        r_layout.setContentsMargins(28, 24, 28, 24)
        r_layout.setSpacing(7)

        r_title = QLabel("Регистрация")
        r_title.setObjectName("TitleLabel")
        r_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        r_sub = QLabel("Умный гардероб")
        r_sub.setObjectName("SubTitleLabel")
        r_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.reg_login_input = QLineEdit()
        self.reg_login_input.setPlaceholderText("Придумайте логин")
        self.reg_pass_input = QLineEdit()
        self.reg_pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_pass_input.setPlaceholderText("Введите пароль")
        self.reg_confirm_input = QLineEdit()
        self.reg_confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.reg_confirm_input.setPlaceholderText("Подтвердите пароль")

        btn_reg = QPushButton("Зарегистрироваться")
        btn_reg.setObjectName("PrimaryBtn")
        btn_reg.clicked.connect(self._handle_register)

        to_login_row = QHBoxLayout()
        to_login_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        to_login_row.setSpacing(4)
        to_login_lbl = QLabel("Уже есть аккаунт?")
        to_login_lbl.setStyleSheet("color: #D1FAE5; font-size: 13px; background: transparent;")
        btn_to_login = QPushButton("Войти")
        btn_to_login.setObjectName("LinkBtn")
        btn_to_login.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        to_login_row.addWidget(to_login_lbl)
        to_login_row.addWidget(btn_to_login)

        r_layout.addWidget(r_title)
        r_layout.addWidget(r_sub)
        r_layout.addSpacing(6)
        r_layout.addWidget(QLabel("Логин", objectName="FieldLabel"))
        r_layout.addWidget(self.reg_login_input)
        r_layout.addWidget(QLabel("Пароль", objectName="FieldLabel"))
        r_layout.addWidget(self.reg_pass_input)
        r_layout.addWidget(QLabel("Подтверждение пароля", objectName="FieldLabel"))
        r_layout.addWidget(self.reg_confirm_input)
        r_layout.addSpacing(8)
        r_layout.addWidget(btn_reg)
        r_layout.addSpacing(6)
        r_layout.addLayout(to_login_row)
        r_layout.addStretch()

        self.stack.addWidget(login_card)
        self.stack.addWidget(reg_card)
        root.addWidget(self.stack)

    def _handle_login(self) -> None:
        login = self.login_input.text().strip()
        password = self.pass_input.text().strip()
        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните логин и пароль.")
            return
        user = self.db.authenticate_user(login, password)
        if not user:
            QMessageBox.warning(self, "Ошибка входа", "Неверный логин или пароль.")
            return
        self.on_login_success(user["user_id"], user["login"])

    def _handle_register(self) -> None:
        login = self.reg_login_input.text().strip()
        password = self.reg_pass_input.text().strip()
        confirm = self.reg_confirm_input.text().strip()
        if not login or not password or not confirm:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля регистрации.")
            return
        if password != confirm:
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают.")
            return
        user_id, err = self.db.register_user(login, password)
        if err:
            QMessageBox.warning(self, "Ошибка регистрации", err)
            return
        QMessageBox.information(self, "Успех", "Аккаунт успешно создан!")
        self.on_login_success(user_id, login)