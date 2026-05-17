COLORS = {
    "bg_main": "#FDF6E8",
    "bg_card": "#FFFFFF",
    "bg_sidebar": "#2C0D14",
    "accent": "#8B1A2A",
    "accent2": "#C4971A",
    "text_primary": "#2C0D14",
    "text_secondary": "#9B7A5A",
    "border": "#E8C99A",
}

STYLESHEET = """
QMainWindow, QWidget {
    background-color: #FDF6E8;
    color: #2C0D14;
    font-family: 'Segoe UI', 'Arial', sans-serif;
}

#sidebar {
    background-color: #2C0D14;
    border-right: 1px solid #3D0F1A;
}

#logo_frame {
    background-color: #2C0D14;
}

#logo_name {
    color: #F5D06A;
    font-size: 14px;
    font-weight: bold;
    letter-spacing: 1px;
}

#logo_sub {
    color: #8B5A65;
    font-size: 9px;
}

#sidebar_divider {
    background-color: #3D0F1A;
    margin: 0;
}

#section_label {
    color: #8B5A65;
    font-size: 9px;
    letter-spacing: 2px;
    padding-left: 24px;
}

#sidebar_bottom {
    color: #5C2D38;
    font-size: 9px;
}

SidebarButton {
    background-color: transparent;
    border: none;
    border-left: 3px solid transparent;
    color: #8B5A65;
    text-align: left;
    padding: 0;
}

SidebarButton:hover {
    background-color: #3D0F1A;
    color: #F5D06A;
}

SidebarButton:checked {
    background-color: #3D0F1A;
    border-left: 3px solid #F5D06A;
    color: #F5D06A;
}

SidebarButton QLabel {
    color: inherit;
    background: transparent;
}

#topbar {
    background-color: #FFFAF0;
    border-bottom: 2px solid #8B1A2A;
}

#page_title {
    color: #2C0D14;
    font-size: 18px;
    font-weight: bold;
}

#topbar_time {
    color: #9B7A5A;
    font-size: 11px;
}

#avatar {
    background-color: #8B1A2A;
    color: #F5D06A;
    border-radius: 19px;
    font-weight: bold;
    font-size: 13px;
    border: 2px solid #F5D06A;
}

#content_area {
    background-color: #FDF6E8;
}

#stat_card_blue {
    background-color: #FFFFFF;
    border: 1px solid #E8C99A;
    border-top: 3px solid #8B1A2A;
    border-radius: 12px;
}

#stat_card_green {
    background-color: #FFFFFF;
    border: 1px solid #E8C99A;
    border-top: 3px solid #C4971A;
    border-radius: 12px;
}

#stat_card_purple {
    background-color: #FFFFFF;
    border: 1px solid #E8C99A;
    border-top: 3px solid #6B3A2A;
    border-radius: 12px;
}

#stat_card_orange {
    background-color: #FFFFFF;
    border: 1px solid #E8C99A;
    border-top: 3px solid #2A6B3A;
    border-radius: 12px;
}

#card {
    background-color: #FFFFFF;
    border: 1px solid #E8D0A8;
    border-radius: 12px;
}

QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #FFF5E8;
    border: none;
    gridline-color: #F0DEC8;
    color: #2C0D14;
    font-size: 13px;
    selection-background-color: #F5D06A44;
    selection-color: #8B1A2A;
}

QTableWidget::item {
    padding: 10px 14px;
    border-bottom: 1px solid #F5E8D0;
    color: #2C0D14;
    background-color: transparent;
}

QTableWidget::item:selected {
    background-color: #F5D06A44;
    color: #8B1A2A;
}

QHeaderView::section {
    background-color: #F5ECD7;
    color: #8B1A2A;
    padding: 10px 14px;
    border: none;
    border-bottom: 2px solid #C4971A;
    font-size: 10px;
    font-weight: bold;
    letter-spacing: 1px;
    text-transform: uppercase;
}

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: #FFFAF0;
    border: 1px solid #E8C99A;
    border-radius: 8px;
    color: #2C0D14;
    padding: 8px 14px;
    font-size: 13px;
    min-height: 36px;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 2px solid #8B1A2A;
    background-color: #FFFFFF;
}

QComboBox::drop-down {
    border: none;
    padding-right: 8px;
}

QComboBox QAbstractItemView {
    background-color: #FFFAF0;
    border: 1px solid #E8C99A;
    color: #2C0D14;
    selection-background-color: #8B1A2A;
    selection-color: #FFFFFF;
}

#btn_primary {
    background-color: #8B1A2A;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 8px 20px;
    font-size: 13px;
    font-weight: bold;
    min-height: 38px;
}

#btn_primary:hover { background-color: #A01F32; }
#btn_primary:pressed { background-color: #6B1220; }

#btn_blue {
    background-color: #C4971A;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 8px 20px;
    font-size: 13px;
    font-weight: bold;
    min-height: 38px;
}

#btn_blue:hover { background-color: #D4A820; }

#btn_danger {
    background-color: #C4971A;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 12px;
    font-weight: bold;
    min-height: 34px;
}

#btn_danger:hover { background-color: #D4A820; }

#btn_ghost {
    background-color: transparent;
    color: #9B7A5A;
    border: 1px solid #E8C99A;
    border-radius: 8px;
    padding: 8px 16px;
    font-size: 12px;
    min-height: 34px;
}

#btn_ghost:hover {
    background-color: #FFF0DC;
    color: #8B1A2A;
    border-color: #8B1A2A;
}

#btn_ghost:checked {
    background-color: #8B1A2A;
    color: #FFFFFF;
    border-color: #8B1A2A;
}

QScrollBar:vertical {
    background: #FDF6E8;
    width: 6px;
    border-radius: 3px;
}

QScrollBar::handle:vertical {
    background: #C4971A;
    border-radius: 3px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover { background: #8B1A2A; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }

QScrollBar:horizontal {
    background: #FDF6E8;
    height: 6px;
    border-radius: 3px;
}

QScrollBar::handle:horizontal {
    background: #C4971A;
    border-radius: 3px;
    min-width: 20px;
}

QLabel {
    color: #2C0D14;
    background: transparent;
}

QFrame { background: transparent; }

QMessageBox { background-color: #FFFAF0; }
QMessageBox QLabel { color: #2C0D14; font-size: 13px; }
"""