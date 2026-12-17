"""
Модуль: features/fabric_analyzer.py
Назначение: Анализатор состава ткани с обработкой всех случаев волокон и сохранением в fabric_analyses.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QDialog
)

from PyQt6.QtCore import QSize
from PyQt6.QtGui import QIcon

from database import DatabaseManager


def _make_text_block(title: str, text: str) -> QVBoxLayout:
    """Блок с заголовком и переносимым, выделяемым текстом."""
    box = QVBoxLayout()
    title_lbl = QLabel(title)
    title_lbl.setObjectName("FieldLabel")
    text_lbl = QLabel(text)
    text_lbl.setWordWrap(True)
    text_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    box.addWidget(title_lbl)
    box.addWidget(text_lbl)
    return box

class FabricDetailsDialog(QDialog):
    """Окно с полной информацией о сохранённом анализе."""

    def __init__(self, parent: QWidget, composition: str, care: str, notes: str) -> None:
        super().__init__(parent)
        self.setWindowTitle("Детали анализа состава")
        self.setMinimumWidth(520)
        self.setMaximumWidth(700)

        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(20, 20, 20, 20)

        layout.addLayout(_make_text_block("Состав (%)", composition))
        layout.addLayout(_make_text_block("Рекомендация по уходу", care))
        layout.addLayout(_make_text_block("Примечание по составу", notes))

        btn_close = QPushButton("Закрыть")
        btn_close.setObjectName("SecondaryBtn")
        btn_close.clicked.connect(self.accept)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_row.addWidget(btn_close)
        layout.addLayout(btn_row)

def evaluate_fabric_composition(fibers: dict) -> tuple[str, str]:
    """
    Чистая функция анализа состава ткани (100% в сумме).
    Обрабатывает ключевые сочетания волокон для рекомендаций по уходу и носке.
    """
    merino = int(fibers.get("merino", 0))
    cashmere = int(fibers.get("cashmere", 0))
    wool = int(fibers.get("wool", 0))
    tweed = int(fibers.get("tweed", 0))
    silk = int(fibers.get("silk", 0))
    elastane = int(fibers.get("elastane", 0))
    synthetic = int(fibers.get("synthetic", 0))
    other = int(fibers.get("other", 0))

    total = merino + cashmere + wool + tweed + silk + elastane + synthetic + other
    if total != 100:
        raise ValueError(f"Сумма волокон должна быть ровно 100%, получено {total}%.")

    # Случай 1: 100% моносостав
    if cashmere == 100:
        return (
            "Только деликатная ручная стирка до 20–30°C или химчистка, сушка горизонтально",
            "100% кашемир — максимально мягкое и тёплое волокно, склонное к катышкам при трении о ремни и сумки",
        )
    if silk == 100:
        return (
            "Деликатная ручная стирка в прохладной воде или сухая чистка, не выкручивать",
            "100% шёлк — гладкая струящаяся ткань, боится прямого горячего утюга и агрессивных отбеливателей",
        )
    if merino == 100:
        return (
            "Ручная стирка при 30°C спецсредством для шерсти, сушка в разложенном виде",
            "100% меринос — тонкое эластичное волокно с отличной терморегуляцией и естественной защитой от запаха",
        )
    if tweed == 100:
        return (
            "Сухая чистка (химчистка), лёгкое отпаривание с изнанки без сильного прижима",
            "100% твид — плотная фактурная ткань с высокой износостойкостью и защитой от ветра",
        )
    if wool == 100:
        return (
            "Ручная или деликатная стирка при 30°C без отжима, сушка горизонтально",
            "100% шерсть — классический тёплый материал, требует защиты от моли и резких перепадов температуры воды",
        )

    # Случай 2: Доминирующий твид или твид в смесовой ткани
    if tweed >= 40 or (tweed > 0 and tweed >= wool and tweed >= merino):
        return (
            "Сухая чистка (химчистка), отпаривание без сильного прижима",
            "Фактурный твидовый состав: хорошо держит форму и устойчив к истиранию",
        )

    # Случай 3: Премиальные деликатные волокна (кашемир, меринос, шёлк)
    delicate_share = merino + cashmere + silk
    if cashmere >= 15 or delicate_share >= 50:
        care = "Ручная стирка при 30°C со средством для шерсти, сушка горизонтально"
        if elastane > 0 and synthetic > 0:
            notes = "Деликатный состав с эластаном и синтетикой: мягкость сочетается с повышенной износостойкостью"
        elif elastane > 0:
            notes = "Деликатный состав с эластаном: мягкое полотно лучше сохраняет форму после носки"
        elif silk > 0:
            notes = "Благородный смесовой состав с шёлком: приятный блеск и мягкость, требует бережного обращения"
        else:
            notes = "Высокая доля тонких волокон: требует бережной стирки и горизонтальной сушки"
        return care, notes


    # Случай 4: Смесовая шерсть с добавками
    wool_total = merino + cashmere + wool + tweed
    if wool_total >= 40:
        care = "Деликатная стирка при 30°C на малых оборотах, сушка на горизонтальной поверхности"
        if synthetic >= 20 or elastane >= 5:
            notes = "Смесовая шерсть с добавками: меньше садится и лучше держит форму, чем чистая шерсть"
        else:
            notes = "Сбалансированный шерстяной состав с хорошей теплоизоляцией"
        return care, notes

    # Случай 5: Преобладание синтетики, эластана или прочих волокон
    if synthetic + elastane + other > 50:
        care = "Деликатная машинная стирка при 30–40°C, глажка на низком температурном режиме"
        notes = "Преобладают синтетические, эластичные или прочие волокна: высокая прочность и малая сминаемость"
        return care, notes

    # Случай 6: Прочие сбалансированные смесовые варианты
    return (
        "Деликатная стирка при 30°C, сушка вдали от прямых источников тепла",
        "Смесовый текстильный состав: ориентируйтесь на наиболее деликатное волокно в составе",
    )


class StepOnlySpinBox(QSpinBox):
    """Спинбокс 0..100 с шагом 1 и удобными кнопками увеличения/уменьшения."""

    def __init__(self, initial_val: int = 0) -> None:
        super().__init__()
        self.setRange(0, 100)
        self.setSingleStep(1)
        self.setSuffix(" %")
        self.setMinimumHeight(36)
        self.setMinimumWidth(105)
        self.setValue(initial_val)
        self.lineEdit().setReadOnly(True)
        self.lineEdit().setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.lineEdit().setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)


class FabricAnalyzerTab(QWidget):
    """Вкладка 'Анализатор состава ткани' с сохранением записей в таблицу fabric_analyses."""

    FIBERS = [
        ("merino", "Меринос (%)", 60),
        ("cashmere", "Кашемир (%)", 10),
        ("wool", "Шерсть (%)", 15),
        ("tweed", "Твид (%)", 0),
        ("silk", "Шёлк (%)", 5),
        ("elastane", "Эластан (%)", 5),
        ("synthetic", "Синтетика (%)", 5),
        ("other", "Прочее (%)", 0),
    ]

    def __init__(self, db: DatabaseManager, user_id: int) -> None:
        super().__init__()
        self.db = db
        self.user_id = user_id
        self.spinboxes = {}
        self.records = []
        self._build_ui()
        self._update_sum()
        self.refresh()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        top = QHBoxLayout()
        lbl = QLabel("Анализатор состава ткани")
        lbl.setObjectName("TitleLabel")
        self.sum_label = QLabel("Сумма волокон: 100%")
        self.sum_label.setStyleSheet("font-weight: bold; color: #34D399; font-size: 14px;")
        top.addWidget(lbl)
        top.addStretch()
        top.addWidget(self.sum_label)
        layout.addLayout(top)

        card = QFrame()
        card.setObjectName("Card")
        c_layout = QVBoxLayout(card)
        c_layout.setContentsMargins(18, 18, 18, 18)
        c_layout.setSpacing(12)

        grid = QGridLayout()
        grid.setSpacing(10)
        for idx, (key, title, default_val) in enumerate(self.FIBERS):
            row = idx // 4
            col = idx % 4
            box = QVBoxLayout()
            f_lbl = QLabel(title)
            f_lbl.setObjectName("FieldLabel")
            spin = StepOnlySpinBox(default_val)
            spin.valueChanged.connect(self._update_sum)
            self.spinboxes[key] = spin
            box.addWidget(f_lbl)
            box.addWidget(spin)
            grid.addLayout(box, row, col)
        c_layout.addLayout(grid)

        fields_row = QHBoxLayout()
        care_box = QVBoxLayout()
        care_box.addWidget(QLabel("Рекомендация по уходу", objectName="FieldLabel"))
        self.care_edit = QLineEdit("Ручная стирка при 30°C со средством для шерсти, сушка горизонтально")
        care_box.addWidget(self.care_edit)


        notes_box = QVBoxLayout()
        notes_box.addWidget(QLabel("Примечание по составу", objectName="FieldLabel"))
        self.notes_edit = QLineEdit(
            "Деликатный состав с эластаном и синтетикой: мягкость сочетается с повышенной износостойкостью"
        )
        notes_box.addWidget(self.notes_edit)

        fields_row.addLayout(care_box, 1)
        fields_row.addLayout(notes_box, 1)
        c_layout.addLayout(fields_row)

        btns = QHBoxLayout()
        btns.addStretch()
        btn_calc = QPushButton("Рассчитать")
        btn_calc.setObjectName("SecondaryBtn")
        btn_calc.clicked.connect(self._calculate)

        btn_save = QPushButton("Сохранить анализ")
        btn_save.setObjectName("PrimaryBtn")
        btn_save.clicked.connect(self._save_analysis)

        btns.addWidget(btn_calc)
        btns.addWidget(btn_save)
        c_layout.addLayout(btns)
        layout.addWidget(card)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Состав (%)", "Рекомендация по уходу", "Примечание по составу", "Действия"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)

        self.table.cellDoubleClicked.connect(self._show_details)

        layout.addWidget(self.table)

    def _get_values(self) -> dict:
        return {k: spin.value() for k, spin in self.spinboxes.items()}

    def _update_sum(self) -> int:
        total = sum(self._get_values().values())
        self.sum_label.setText(f"Сумма волокон: {total}%")
        if total == 100:
            self.sum_label.setStyleSheet("font-weight: bold; color: #34D399; font-size: 14px;")
        else:
            self.sum_label.setStyleSheet("font-weight: bold; color: #F87171; font-size: 14px;")
        return total

    def _calculate(self) -> bool:
        total = self._update_sum()
        if total != 100:
            QMessageBox.warning(self, "Ошибка расчёта", f"Сумма всех волокон должна быть ровно 100% (сейчас {total}%).")
            return False

        try:
            care, notes = evaluate_fabric_composition(self._get_values())
        except ValueError as exc:
            QMessageBox.warning(self, "Ошибка расчёта", str(exc))
            return False

        self.care_edit.setText(care)
        self.notes_edit.setText(notes)
        return True

    def _save_analysis(self) -> None:
        if not self._calculate():
            return
        care = self.care_edit.text().strip()
        notes = self.notes_edit.text().strip()
        if not care or not notes:
            QMessageBox.warning(self, "Ошибка", "Заполните рекомендацию по уходу и примечание по составу.")
            return

        self.db.add_fabric_analysis(self.user_id, self._get_values(), care, notes)
        self.refresh()

    @staticmethod
    def _format_row_composition(row) -> str:
        mapping = [
            ("merino_pct", "Меринос"),
            ("cashmere_pct", "Кашемир"),
            ("wool_pct", "Шерсть"),
            ("tweed_pct", "Твид"),
            ("silk_pct", "Шёлк"),
            ("elastane_pct", "Эластан"),
            ("synthetic_pct", "Синтетика"),
            ("other_pct", "Прочее"),
        ]
        parts = [f"{label} {row[col]}%" for col, label in mapping if row[col] > 0]
        return ", ".join(parts) if parts else "0%"


    @staticmethod
    def _short(text: str, limit: int = 60) -> str:
        """Укорачивает текст для таблицы, полный текст остаётся в окне деталей."""
        text = text or ""
        return text if len(text) <= limit else text[:limit].rstrip() + "…"


    def _show_details(self, row_idx: int, _col: int = 0) -> None:
        if not (0 <= row_idx < len(self.records)):
            return
        row = self.records[row_idx]
        dialog = FabricDetailsDialog(
            self,
            composition=self._format_row_composition(row),
            care=row["care_recommendation"],
            notes=row["wear_notes"],
        )
        dialog.exec()


    def refresh(self) -> None:
        self.records = self.db.get_fabric_analyses(self.user_id)
        self.table.setRowCount(len(self.records))

        for idx, row in enumerate(self.records):
            composition = self._format_row_composition(row)
            care = row["care_recommendation"]
            notes = row["wear_notes"]

            item_comp = QTableWidgetItem(composition)
            item_comp.setToolTip(composition)
            self.table.setItem(idx, 0, item_comp)

            item_care = QTableWidgetItem(self._short(care))
            item_care.setToolTip(care)  # полный текст при наведении
            self.table.setItem(idx, 1, item_care)

            item_notes = QTableWidgetItem(self._short(notes))
            item_notes.setToolTip(notes)
            self.table.setItem(idx, 2, item_notes)

            actions = QWidget()
            h = QHBoxLayout(actions)
            h.setContentsMargins(0, 0, 0, 0)
            h.setSpacing(8)

            btn_details = QPushButton()
            btn_details.setObjectName("EditBtn")
            btn_details.setIcon(QIcon("assets/info_icon.svg"))
            btn_details.setIconSize(QSize(18, 18))
            btn_details.setFixedSize(36, 36)
            btn_details.setToolTip("Подробнее")
            btn_details.clicked.connect(lambda checked=False, i=idx: self._show_details(i))

            # btn_edit = QPushButton()
            # btn_edit.setObjectName("EditBtn")
            # btn_edit.setIcon(QIcon("assets/edit_icon.svg"))
            # btn_edit.setIconSize(QSize(18, 18))
            # btn_edit.setFixedSize(36, 36)                 # квадратная кнопка
            # btn_edit.setToolTip("Редактировать")
            # btn_edit.clicked.connect(lambda checked=False, r=dict(row): self._edit_item(r))

            btn_del = QPushButton()
            btn_del.setObjectName("DangerBtn")
            btn_del.setIcon(QIcon("assets/delete_icon.svg"))
            btn_del.setIconSize(QSize(18, 18))
            btn_del.setFixedSize(36, 36)
            btn_del.setToolTip("Удалить")
            btn_del.clicked.connect(
                lambda checked=False, aid=row["analysis_id"]: self._delete_analysis(aid)
            )

            h.addStretch()
            h.addWidget(btn_details)
            h.addWidget(btn_del)
            h.addStretch()

            self.table.setCellWidget(idx, 3, actions)
            self.table.setRowHeight(idx, 46)

    def _delete_analysis(self, analysis_id: int) -> None:
        ans = QMessageBox.question(self, "Удалить запись?", "Вы действительно хотите удалить сохранённый анализ состава?")
        if ans == QMessageBox.StandardButton.Yes:
            self.db.delete_fabric_analysis(analysis_id)
            self.refresh()
