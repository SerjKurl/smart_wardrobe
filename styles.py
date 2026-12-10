"""
Модуль: styles.py (Этап 1 — Участник 1)
Назначение: Единая тёмно-зелёная тема оформления QSS для всех модулей приложения.
"""

DARK_GREEN_QSS = """
QMainWindow, QWidget {
    background-color: #071610;
    color: #F0FDF4;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}
QFrame#Card, QDialog {
    background-color: #0D241B;
    border: 1px solid #1F4738;
    border-radius: 14px;
}
QFrame#Card QLabel, QFrame#TopBar QLabel, QDialog QLabel {
    background-color: transparent;
    border: none;
}
QFrame#TopBar {
    background-color: #0D241B;
    border: 1px solid #1F4738;
    border-radius: 12px;
}
QLabel#TitleLabel {
    font-size: 20px;
    font-weight: 700;
    color: #F0FDF4;
    background-color: transparent;
}
QLabel#SubTitleLabel {
    font-size: 12px;
    color: #A7F3D0;
    background-color: transparent;
}
QLabel#FieldLabel {
    font-size: 12px;
    font-weight: 600;
    color: #D1FAE5;
    background-color: transparent;
}
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: #091C14;
    color: #F0FDF4;
    border: 1px solid #2A5C48;
    border-radius: 8px;
    padding: 8px 11px;
    selection-background-color: #34D399;
    selection-color: #04130D;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1px solid #34D399;
    background-color: #0B2118;
}
QComboBox QAbstractItemView {
    background-color: #0D241B;
    color: #F0FDF4;
    border: 1px solid #2A5C48;
    selection-background-color: #34D399;
    selection-color: #04130D;
}
QPushButton#PrimaryBtn {
    background-color: #34D399;
    color: #04130D;
    font-weight: 700;
    border: none;
    border-radius: 8px;
    padding: 9px 16px;
}
QPushButton#PrimaryBtn:hover {
    background-color: #6EE7B7;
}
QPushButton#SecondaryBtn {
    background-color: #133126;
    color: #F0FDF4;
    font-weight: 600;
    border: 1px solid #2A5C48;
    border-radius: 8px;
    padding: 7px 14px;
}
QPushButton#SecondaryBtn:hover {
    background-color: #1A4032;
    border-color: #34D399;
}
QPushButton#DangerBtn {
    background-color: rgba(239, 68, 68, 0.20);
    color: #FECACA;
    font-weight: 600;
    border: 1px solid rgba(248, 113, 113, 0.5);
    border-radius: 7px;
    padding: 6px 12px;
}
QPushButton#DangerBtn:hover {
    background-color: rgba(239, 68, 68, 0.35);
    color: #FFFFFF;
}
QPushButton#NavBtn {
    background-color: transparent;
    color: #D1FAE5;
    font-weight: 600;
    border: none;
    border-radius: 8px;
    padding: 7px 14px;
}
QPushButton#NavBtn:hover {
    background-color: #133126;
    color: #FFFFFF;
}
QPushButton#NavBtnActive {
    background-color: #34D399;
    color: #04130D;
    font-weight: 700;
    border: none;
    border-radius: 8px;
    padding: 7px 14px;
}
QPushButton#LinkBtn {
    background-color: transparent;
    color: #34D399;
    font-weight: 700;
    border: none;
    text-decoration: underline;
    padding: 2px 4px;
}
QPushButton#LinkBtn:hover {
    color: #6EE7B7;
}
QTableWidget {
    background-color: #0D241B;
    alternate-background-color: #0A1E16;
    color: #F0FDF4;
    gridline-color: #1F4738;
    border: 1px solid #1F4738;
    border-radius: 12px;
    selection-background-color: #133126;
    selection-color: #F0FDF4;
}
QTableWidget::item {
    padding: 6px 10px;
}
QHeaderView::section {
    background-color: #091C14;
    color: #A7F3D0;
    font-weight: 700;
    font-size: 12px;
    padding: 10px;
    border: none;
    border-bottom: 1px solid #1F4738;
    border-right: 1px solid #1F4738;
}
"""