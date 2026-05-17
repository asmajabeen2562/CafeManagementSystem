from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QLineEdit, QComboBox, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView,
    QMessageBox, QDoubleSpinBox, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
import database

CATEGORIES = ["Coffee", "Bakery", "Food", "Beverages", "Dessert"]
CAT_COLORS = {
    "Coffee": "#8B4513", "Bakery": "#B8860B",
    "Food": "#2A6B3A", "Beverages": "#1A5276", "Dessert": "#8B1A2A",
}
CAT_ICONS = {
    "Coffee": "☕", "Bakery": "🍞", "Food": "🥗",
    "Beverages": "🧃", "Dessert": "🍰",
}

class MenuPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._editing_id = None
        self._build()
        self._load_items()

    def _build(self):
        main = QVBoxLayout(self)
        main.setContentsMargins(28, 24, 28, 24)
        main.setSpacing(20)

        form_card = QFrame()
        form_card.setObjectName("card")
        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(22, 18, 22, 18)
        form_layout.setSpacing(14)

        form_title = QLabel("Add / Edit Menu Item")
        form_title.setFont(QFont("Segoe UI", 13, QFont.Medium))
        form_title.setStyleSheet("color: #2C0D14;")
        form_layout.addWidget(form_title)

        row1 = QHBoxLayout()
        row1.setSpacing(12)

        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Item Name  (e.g. Cappuccino)")
        self.input_name.setMinimumWidth(240)

        self.input_cat = QComboBox()
        self.input_cat.addItems(CATEGORIES)
        self.input_cat.setFixedWidth(160)

        self.input_price = QDoubleSpinBox()
        self.input_price.setPrefix("Rs ")
        self.input_price.setRange(1, 99999)
        self.input_price.setValue(200)
        self.input_price.setFixedWidth(140)

        self.btn_add = QPushButton("➕  Add Item")
        self.btn_add.setObjectName("btn_primary")
        self.btn_add.setFixedWidth(140)
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.clicked.connect(self._on_add_or_update)

        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setObjectName("btn_ghost")
        self.btn_cancel.setFixedWidth(90)
        self.btn_cancel.setCursor(Qt.PointingHandCursor)
        self.btn_cancel.setVisible(False)
        self.btn_cancel.clicked.connect(self._cancel_edit)

        row1.addWidget(self.input_name)
        row1.addWidget(self.input_cat)
        row1.addWidget(self.input_price)
        row1.addStretch()
        row1.addWidget(self.btn_cancel)
        row1.addWidget(self.btn_add)
        form_layout.addLayout(row1)
        main.addWidget(form_card)

        filter_row = QHBoxLayout()
        filter_row.setSpacing(8)
        filter_lbl = QLabel("Filter:")
        filter_lbl.setFont(QFont("Segoe UI", 11))
        filter_lbl.setStyleSheet("color: #9B7A5A;")
        filter_row.addWidget(filter_lbl)

        self.filter_btns = {}
        for cat in ["All"] + CATEGORIES:
            btn = QPushButton(f"{CAT_ICONS.get(cat, '📋')} {cat}" if cat != "All" else "📋 All")
            btn.setObjectName("btn_ghost")
            btn.setCursor(Qt.PointingHandCursor)
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, c=cat: self._filter(c))
            filter_row.addWidget(btn)
            self.filter_btns[cat] = btn

        self.filter_btns["All"].setChecked(True)
        filter_row.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Search items...")
        self.search_input.setFixedWidth(220)
        self.search_input.textChanged.connect(self._apply_search)
        filter_row.addWidget(self.search_input)
        main.addLayout(filter_row)

        table_card = QFrame()
        table_card.setObjectName("card")
        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["#", "ITEM NAME", "CATEGORY", "PRICE", "ACTIONS"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(4, 260)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #FFF5E8;
                border: none;
            }
            QTableWidget::item { border-bottom: 1px solid #F5E8D0; color: #2C0D14; }
            QTableWidget::item:selected { background-color: #F5D06A44; color: #8B1A2A; }
        """)

        table_layout.addWidget(self.table)
        main.addWidget(table_card)
        self._current_filter = "All"

    def _load_items(self, filter_cat=None, search=""):
        items = database.get_menu_items(filter_cat)
        if search:
            items = [i for i in items if search.lower() in i["name"].lower()]
        self.table.setRowCount(0)
        for idx, item in enumerate(items):
            r = self.table.rowCount()
            self.table.insertRow(r)

            num = QTableWidgetItem(str(idx + 1))
            num.setForeground(QColor("#C4971A"))
            num.setTextAlignment(Qt.AlignCenter)

            name_item = QTableWidgetItem(f"  {item['name']}")
            name_item.setFont(QFont("Segoe UI", 12, QFont.Medium))
            name_item.setForeground(QColor("#2C0D14"))

            cat = item["category"]
            cat_item = QTableWidgetItem(f"  {CAT_ICONS.get(cat,'')} {cat}")
            cat_item.setForeground(QColor(CAT_COLORS.get(cat, "#2C0D14")))
            cat_item.setFont(QFont("Segoe UI", 11))

            price_item = QTableWidgetItem(f"  Rs {item['price']:,.0f}")
            price_item.setForeground(QColor("#2A6B3A"))
            price_item.setFont(QFont("Segoe UI", 11, QFont.Medium))

            for col_item in [num, name_item, cat_item, price_item]:
                col_item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
            num.setTextAlignment(Qt.AlignCenter)

            self.table.setItem(r, 0, num)
            self.table.setItem(r, 1, name_item)
            self.table.setItem(r, 2, cat_item)
            self.table.setItem(r, 3, price_item)
            self.table.setRowHeight(r, 52)

            # Action buttons
            action_frame = QWidget()
            action_frame.setStyleSheet("background: transparent;")
            action_layout = QHBoxLayout(action_frame)
            action_layout.setContentsMargins(10, 6, 10, 6)
            action_layout.setSpacing(8)

            btn_edit = QPushButton("✏️ Edit")
            btn_edit.setStyleSheet("""
                QPushButton {
                    background-color: #C4971A;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 6px 14px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover { background-color: #D4A820; }
            """)
            btn_edit.setCursor(Qt.PointingHandCursor)
            btn_edit.setFixedSize(80, 34)
            btn_edit.clicked.connect(lambda _, i=item: self._start_edit(dict(i)))

            btn_del = QPushButton("🗑️ Delete")
            btn_del.setStyleSheet("""
                QPushButton {
                    background-color: #8B1A2A;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 6px 14px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover { background-color: #A01F32; }
            """)
            btn_del.setCursor(Qt.PointingHandCursor)
            btn_del.setFixedSize(90, 34)
            btn_del.clicked.connect(lambda _, iid=item["id"]: self._delete(iid))

            action_layout.addWidget(btn_edit)
            action_layout.addWidget(btn_del)
            action_layout.addStretch()
            self.table.setCellWidget(r, 4, action_frame)
    def _filter(self, cat):
        self._current_filter = cat
        for k, b in self.filter_btns.items():
            b.setChecked(k == cat)
        self._apply_search(self.search_input.text())

    def _apply_search(self, text):
        f = None if self._current_filter == "All" else self._current_filter
        self._load_items(f, text)

    def _on_add_or_update(self):
        name = self.input_name.text().strip()
        cat = self.input_cat.currentText()
        price = self.input_price.value()
        if not name:
            QMessageBox.warning(self, "Validation", "Please enter an item name.")
            return
        if self._editing_id:
            database.update_menu_item(self._editing_id, name, cat, price)
            self._cancel_edit()
        else:
            database.add_menu_item(name, cat, price)
            self.input_name.clear()
        self._apply_search(self.search_input.text())

    def _start_edit(self, item):
        self._editing_id = item["id"]
        self.input_name.setText(item["name"])
        idx = CATEGORIES.index(item["category"]) if item["category"] in CATEGORIES else 0
        self.input_cat.setCurrentIndex(idx)
        self.input_price.setValue(item["price"])
        self.btn_add.setText("💾  Save Changes")
        self.btn_add.setObjectName("btn_blue")
        self.btn_add.setStyle(self.btn_add.style())
        self.btn_cancel.setVisible(True)
        self.input_name.setFocus()

    def _cancel_edit(self):
        self._editing_id = None
        self.input_name.clear()
        self.input_cat.setCurrentIndex(0)
        self.input_price.setValue(200)
        self.btn_add.setText("➕  Add Item")
        self.btn_add.setObjectName("btn_primary")
        self.btn_add.setStyle(self.btn_add.style())
        self.btn_cancel.setVisible(False)

    def _delete(self, item_id):
        reply = QMessageBox.question(
            self, "Delete Item",
            "Are you sure you want to delete this menu item?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            database.delete_menu_item(item_id)
            self._apply_search(self.search_input.text())