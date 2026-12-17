"""
Модуль: features/wardrobe_tab.py
Назначение: Управление базой вещей пользователя с привязкой к лекалам.
"""

from PyQt6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from PyQt6.QtCore import QSize
from PyQt6.QtGui import QIcon

from database import DatabaseManager


class WardrobeItemDialog(QDialog):
    """Модальное окно создания и редактирования вещи (с выбором лекала)."""

    def __init__(self, patterns_list, item_data=None, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Редактировать вещь" if item_data else "Новая вещь")
        self.setMinimumWidth(380)
        self.result_data = None

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        self.title_edit = QLineEdit(item_data["title"] if item_data else "")
        self.title_edit.setPlaceholderText("Например, Свитер из мериноса")

        self.category_edit = QLineEdit(item_data["category"] if item_data else "")
        self.category_edit.setPlaceholderText("Например, Трикотаж")

        self.season_edit = QLineEdit(item_data["season"] if item_data else "")
        self.season_edit.setPlaceholderText("Например, Зима")

        self.color_edit = QLineEdit(item_data["color"] if item_data else "")
        self.color_edit.setPlaceholderText("Например, Чёрный")

        self.pattern_combo = QComboBox()
        self.pattern_combo.addItem("Не выбрано", None)
        for p in patterns_list:
            self.pattern_combo.addItem(p["name"], p["pattern_id"])

        if item_data and item_data.get("pattern_id") is not None:
            idx = self.pattern_combo.findData(item_data["pattern_id"])
            if idx >= 0:
                self.pattern_combo.setCurrentIndex(idx)

        layout.addWidget(QLabel("Название", objectName="FieldLabel"))
        layout.addWidget(self.title_edit)
        layout.addWidget(QLabel("Категория", objectName="FieldLabel"))
        layout.addWidget(self.category_edit)
        layout.addWidget(QLabel("Сезон", objectName="FieldLabel"))
        layout.addWidget(self.season_edit)
        layout.addWidget(QLabel("Цвет", objectName="FieldLabel"))
        layout.addWidget(self.color_edit)
        layout.addWidget(QLabel("Лекало", objectName="FieldLabel"))
        layout.addWidget(self.pattern_combo)

        btns = QHBoxLayout()
        btns.addStretch()
        btn_cancel = QPushButton("Отмена")
        btn_cancel.setObjectName("SecondaryBtn")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("Сохранить")
        btn_save.setObjectName("PrimaryBtn")
        btn_save.clicked.connect(self._on_save)
        btns.addWidget(btn_cancel)
        btns.addWidget(btn_save)
        layout.addLayout(btns)

    def _on_save(self) -> None:
        title = self.title_edit.text().strip()
        category = self.category_edit.text().strip()
        season = self.season_edit.text().strip()
        color = self.color_edit.text().strip()
        if not title or not category or not season or not color:
            QMessageBox.warning(self, "Ошибка", "Заполните все обязательные поля.")
            return
        self.result_data = {
            "title": title,
            "category": category,
            "season": season,
            "color": color,
            "pattern_id": self.pattern_combo.currentData(),
        }
        self.accept()


class WardrobeTab(QWidget):
    """Вкладка 'База вещей' (Этап 2: с колонкой 'Лекало')."""

    def __init__(self, db: DatabaseManager, user_id: int) -> None:
        super().__init__()
        self.db = db
        self.user_id = user_id
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)


        top = QHBoxLayout()
        lbl = QLabel("База вещей")
        lbl.setObjectName("TitleLabel")
        btn_add = QPushButton("+ Добавить вещь")
        btn_add.setObjectName("PrimaryBtn")
        btn_add.clicked.connect(self._add_item)
        top.addWidget(lbl)
        top.addStretch()
        top.addWidget(btn_add)
        layout.addLayout(top)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Название", "Категория", "Сезон", "Цвет", "Лекало", "Действия"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

    def refresh(self) -> None:
        rows = self.db.get_wardrobe_items(self.user_id)
        self.table.setRowCount(len(rows))
        for r_idx, row in enumerate(rows):
            self.table.setItem(r_idx, 0, QTableWidgetItem(row["title"]))
            self.table.setItem(r_idx, 1, QTableWidgetItem(row["category"]))
            self.table.setItem(r_idx, 2, QTableWidgetItem(row["season"]))
            self.table.setItem(r_idx, 3, QTableWidgetItem(row["color"]))
            self.table.setItem(r_idx, 4, QTableWidgetItem(row["pattern_name"]))

            actions = QWidget()
            h = QHBoxLayout(actions)
            h.setContentsMargins(0, 0, 0, 0)
            h.setSpacing(8)

           
            btn_edit = QPushButton()
            btn_edit.setObjectName("EditBtn")
            btn_edit.setIcon(QIcon("assets/edit_icon.svg"))
            btn_edit.setIconSize(QSize(18, 18))
            btn_edit.setFixedSize(36, 36)                 # квадратная кнопка
            btn_edit.setToolTip("Редактировать")
            btn_edit.clicked.connect(lambda checked=False, r=dict(row): self._edit_item(r))

            btn_del = QPushButton()
            btn_del.setObjectName("DangerBtn")
            btn_del.setIcon(QIcon("assets/delete_icon.svg"))
            btn_del.setIconSize(QSize(18, 18))
            btn_del.setFixedSize(36, 36)
            btn_del.setToolTip("Удалить")
            btn_del.clicked.connect(lambda checked=False, iid=row["item_id"]: self._delete_item(iid))

            h.addStretch()
            h.addWidget(btn_edit)
            h.addWidget(btn_del)
            h.addStretch()

            self.table.setCellWidget(r_idx, 5, actions)
            self.table.setRowHeight(r_idx, 46)

    def _add_item(self) -> None:
        patterns = self.db.get_patterns(self.user_id)
        dlg = WardrobeItemDialog(patterns, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.result_data:
            d = dlg.result_data
            self.db.add_wardrobe_item(self.user_id, d["title"], d["category"], d["season"], d["color"], d["pattern_id"])
            self.refresh()

    def _edit_item(self, item_data: dict) -> None:
        patterns = self.db.get_patterns(self.user_id)
        dlg = WardrobeItemDialog(patterns, item_data=item_data, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.result_data:
            d = dlg.result_data
            self.db.update_wardrobe_item(
                item_data["item_id"], d["title"], d["category"], d["season"], d["color"], d["pattern_id"]
            )
            self.refresh()

    def _delete_item(self, item_id: int) -> None:
        ans = QMessageBox.question(self, "Удалить запись?", "Вы действительно хотите удалить выбранную вещь?")
        if ans == QMessageBox.StandardButton.Yes:
            self.db.delete_wardrobe_item(item_id)
            self.refresh()
