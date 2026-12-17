"""
Модуль: features/patterns_tab.py (Этап 2 — Участник 2)
Назначение: Независимый модуль управления базой лекал и расходом ткани (CRUD).
"""

from PyQt6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QDoubleSpinBox,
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


class PatternDialog(QDialog):
    """Модальное окно добавления и редактирования лекала."""

    def __init__(self, pattern_data=None, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Редактировать лекало" if pattern_data else "Новое лекало")
        self.setMinimumWidth(380)
        self.result_data = None

        layout = QVBoxLayout(self)
        layout.setSpacing(10)

        self.name_edit = QLineEdit(pattern_data["name"] if pattern_data else "")
        self.name_edit.setPlaceholderText("Например, Базовый джемпер")

        self.type_edit = QLineEdit(pattern_data["garment_type"] if pattern_data else "")
        self.type_edit.setPlaceholderText("Например, Джемпер")

        self.size_edit = QLineEdit(pattern_data["size_range"] if pattern_data else "")
        self.size_edit.setPlaceholderText("Например, 48–54")

        self.cons_spin = QDoubleSpinBox()
        self.cons_spin.setRange(0.1, 50.0)
        self.cons_spin.setSingleStep(0.1)
        self.cons_spin.setDecimals(1)
        self.cons_spin.setValue(float(pattern_data["fabric_consumption"]) if pattern_data else 1.8)

        layout.addWidget(QLabel("Название", objectName="FieldLabel"))
        layout.addWidget(self.name_edit)
        layout.addWidget(QLabel("Тип изделия", objectName="FieldLabel"))
        layout.addWidget(self.type_edit)
        layout.addWidget(QLabel("Размерный ряд", objectName="FieldLabel"))
        layout.addWidget(self.size_edit)
        layout.addWidget(QLabel("Расход ткани (м)", objectName="FieldLabel"))
        layout.addWidget(self.cons_spin)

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
        name = self.name_edit.text().strip()
        garment_type = self.type_edit.text().strip()
        size_range = self.size_edit.text().strip()
        if not name or not garment_type or not size_range:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля лекала.")
            return
        self.result_data = {
            "name": name,
            "garment_type": garment_type,
            "size_range": size_range,
            "fabric_consumption": round(self.cons_spin.value(), 1),
        }
        self.accept()


class PatternsTab(QWidget):
    """Публичный интерфейс вкладки 'База лекал'."""

    def __init__(self, db: DatabaseManager, user_id: int, on_patterns_changed=None) -> None:
        super().__init__()
        self.db = db
        self.user_id = user_id
        self.on_patterns_changed = on_patterns_changed
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        top = QHBoxLayout()
        lbl = QLabel("База лекал")
        lbl.setObjectName("TitleLabel")
        btn_add = QPushButton("+ Добавить лекало")
        btn_add.setObjectName("PrimaryBtn")
        btn_add.clicked.connect(self._add_pattern)
        top.addWidget(lbl)
        top.addStretch()
        top.addWidget(btn_add)
        layout.addLayout(top)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Название", "Тип изделия", "Размерный ряд", "Расход ткани (м)", "Действия"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

    def refresh(self) -> None:
        rows = self.db.get_patterns(self.user_id)
        self.table.setRowCount(len(rows))
        for r_idx, row in enumerate(rows):
            self.table.setItem(r_idx, 0, QTableWidgetItem(row["name"]))
            self.table.setItem(r_idx, 1, QTableWidgetItem(row["garment_type"]))
            self.table.setItem(r_idx, 2, QTableWidgetItem(row["size_range"]))
            self.table.setItem(r_idx, 3, QTableWidgetItem(f"{row['fabric_consumption']} м"))

            actions = QWidget()
            h = QHBoxLayout(actions)
            h.setContentsMargins(0, 0, 0, 0)
            h.setSpacing(8)

           
            btn_edit = QPushButton()
            btn_edit.setObjectName("EditBtn")
            btn_edit.setIcon(QIcon("assets/edit_icon.svg"))
            btn_edit.setIconSize(QSize(18, 18))
            btn_edit.setFixedSize(36, 36)
            btn_edit.setToolTip("Редактировать")
            btn_edit.clicked.connect(lambda checked=False, r=dict(row): self._edit_pattern(r))

            btn_del = QPushButton()
            btn_del.setObjectName("DangerBtn")
            btn_del.setIcon(QIcon("assets/delete_icon.svg"))
            btn_del.setIconSize(QSize(18, 18))
            btn_del.setFixedSize(36, 36)
            btn_del.setToolTip("Удалить")
            btn_del.clicked.connect(lambda checked=False, pid=row["pattern_id"]: self._delete_pattern(pid))

            h.addStretch()
            h.addWidget(btn_edit)
            h.addWidget(btn_del)
            h.addStretch()

            self.table.setCellWidget(r_idx, 4, actions)
            self.table.setRowHeight(r_idx, 46)

    def _add_pattern(self) -> None:
        dlg = PatternDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.result_data:
            d = dlg.result_data
            self.db.add_pattern(self.user_id, d["name"], d["garment_type"], d["size_range"], d["fabric_consumption"])
            self.refresh()
            if self.on_patterns_changed:
                self.on_patterns_changed()

    def _edit_pattern(self, pattern_data: dict) -> None:
        dlg = PatternDialog(pattern_data=pattern_data, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted and dlg.result_data:
            d = dlg.result_data
            self.db.update_pattern(pattern_data["pattern_id"], d["name"], d["garment_type"], d["size_range"], d["fabric_consumption"])
            self.refresh()
            if self.on_patterns_changed:
                self.on_patterns_changed()

    def _delete_pattern(self, pattern_id: int) -> None:
        ans = QMessageBox.question(self, "Удалить запись?", "Вы действительно хотите удалить выбранное лекало?")
        if ans == QMessageBox.StandardButton.Yes:
            self.db.delete_pattern(pattern_id)
            self.refresh()
            if self.on_patterns_changed:
                self.on_patterns_changed()