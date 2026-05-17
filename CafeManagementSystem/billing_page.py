from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QLineEdit, QScrollArea, QSizePolicy,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QMessageBox, QGridLayout
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor
import database

CATEGORIES = ["All", "Coffee", "Bakery", "Food", "Beverages", "Dessert"]
CAT_ICONS = {
    "Coffee": "☕", "Bakery": "🍞", "Food": "🥗",
    "Beverages": "🧃", "Dessert": "🍰", "All": "📋"
}
CAT_COLORS = {
    "Coffee": "#8B4513", "Bakery": "#B8860B", "Food": "#2A6B3A",
    "Beverages": "#1A5276", "Dessert": "#8B1A2A",
}


class MenuItemCard(QFrame):
    add_clicked = pyqtSignal(dict)

    def __init__(self, item, parent=None):
        super().__init__(parent)
        self.item = item
        self.setFixedHeight(90)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #E8C99A;
                border-radius: 10px;
            }
            QFrame:hover {
                border: 1px solid #8B1A2A;
                background-color: #FFF5E8;
            }
        """)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(6)

        cat = self.item["category"]
        icon = CAT_ICONS.get(cat, "🍽️")
        color = CAT_COLORS.get(cat, "#2C0D14")

        name = QLabel(f"{icon}  {self.item['name']}")
        name.setFont(QFont("Segoe UI", 11, QFont.Medium))
        name.setStyleSheet("color: #2C0D14; background: transparent; border: none;")

        bottom_row = QHBoxLayout()
        price_lbl = QLabel(f"Rs {self.item['price']:,.0f}")
        price_lbl.setFont(QFont("Segoe UI", 12, QFont.Bold))
        price_lbl.setStyleSheet(f"color: {color}; background: transparent; border: none;")

        add_btn = QPushButton("+ Add")
        add_btn.setFixedSize(65, 28)
        add_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #8B1A2A; color: white;
                border: none; border-radius: 6px; font-weight: bold;
            }
            QPushButton:hover { background-color: #A01F32; }
        """)
        add_btn.clicked.connect(lambda: self.add_clicked.emit(dict(self.item)))

        bottom_row.addWidget(price_lbl)
        bottom_row.addStretch()
        bottom_row.addWidget(add_btn)

        layout.addWidget(name)
        layout.addLayout(bottom_row)

    def mousePressEvent(self, event):
        self.add_clicked.emit(dict(self.item))


class BillingPage(QWidget):
    order_placed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.cart = []
        self._current_cat = "All"
        self._build()
        self._load_menu("All")

    def _build(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ===== LEFT =====
        left = QWidget()
        left.setStyleSheet("background: #FDF6E8;")
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(24, 20, 16, 20)
        left_layout.setSpacing(12)

        search_row = QHBoxLayout()
        menu_title = QLabel("Select Items")
        menu_title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        menu_title.setStyleSheet("color: #2C0D14;")
        search_row.addWidget(menu_title)
        search_row.addStretch()

        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍  Search...")
        self.search.setFixedWidth(200)
        self.search.setStyleSheet("""
            QLineEdit {
                background:#FFFFFF; border:1px solid #E8C99A;
                border-radius:8px; color:#2C0D14;
                padding:7px 12px; font-size:12px;
            }
            QLineEdit:focus { border:2px solid #8B1A2A; }
        """)
        self.search.textChanged.connect(self._on_search)
        search_row.addWidget(self.search)
        left_layout.addLayout(search_row)

        cat_row = QHBoxLayout()
        cat_row.setSpacing(6)
        self.cat_btns = {}
        for cat in CATEGORIES:
            icon = CAT_ICONS.get(cat, "")
            btn = QPushButton(f"{icon} {cat}")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFont(QFont("Segoe UI", 10))
            btn.setStyleSheet("""
                QPushButton {
                    background:#FFFFFF; color:#9B7A5A;
                    border:1px solid #E8C99A; border-radius:7px;
                    padding:6px 12px; font-size:11px;
                }
                QPushButton:hover { background:#FFF0DC; color:#8B1A2A; border-color:#8B1A2A; }
                QPushButton:checked { background:#8B1A2A; color:#FFFFFF; border-color:#8B1A2A; }
            """)
            btn.clicked.connect(lambda _, c=cat: self._load_menu(c))
            cat_row.addWidget(btn)
            self.cat_btns[cat] = btn
        self.cat_btns["All"].setChecked(True)
        cat_row.addStretch()
        left_layout.addLayout(cat_row)

        self.menu_scroll = QScrollArea()
        self.menu_scroll.setWidgetResizable(True)
        self.menu_scroll.setFrameShape(QFrame.NoFrame)
        self.menu_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.menu_scroll.setStyleSheet("background: #FDF6E8;")
        self.menu_container = QWidget()
        self.menu_container.setStyleSheet("background: #FDF6E8;")
        self.menu_grid = QGridLayout(self.menu_container)
        self.menu_grid.setSpacing(10)
        self.menu_grid.setContentsMargins(0, 0, 8, 0)
        self.menu_scroll.setWidget(self.menu_container)
        left_layout.addWidget(self.menu_scroll)

        root.addWidget(left, 3)

        div = QFrame()
        div.setFixedWidth(1)
        div.setStyleSheet("background: #E8C99A;")
        root.addWidget(div)

        # ===== RIGHT =====
        right = QWidget()
        right.setFixedWidth(360)
        right.setStyleSheet("background: #FFFAF0;")
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(16, 20, 24, 20)
        right_layout.setSpacing(12)

        cart_header = QHBoxLayout()
        cart_title = QLabel("🛒  Order Cart")
        cart_title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        cart_title.setStyleSheet("color: #2C0D14;")
        self.cart_count = QLabel("0 items")
        self.cart_count.setFont(QFont("Segoe UI", 10))
        self.cart_count.setStyleSheet("color: #9B7A5A;")
        cart_header.addWidget(cart_title)
        cart_header.addStretch()
        cart_header.addWidget(self.cart_count)
        right_layout.addLayout(cart_header)

        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(3)
        self.cart_table.setHorizontalHeaderLabels(["ITEM", "QTY", "PRICE"])
        self.cart_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.cart_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        self.cart_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self.cart_table.setColumnWidth(1, 50)
        self.cart_table.setColumnWidth(2, 90)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.cart_table.setSelectionMode(QAbstractItemView.NoSelection)
        self.cart_table.setShowGrid(False)
        self.cart_table.setAlternatingRowColors(True)
        self.cart_table.setStyleSheet("""
            QTableWidget {
                background:#FFFFFF; alternate-background-color:#FFF5E8;
                border:1px solid #E8C99A; border-radius:8px; color:#2C0D14;
            }
            QTableWidget::item { border-bottom:1px solid #F5E8D0; color:#2C0D14; padding:6px; }
            QHeaderView::section {
                background:#F5ECD7; color:#8B1A2A; border:none;
                border-bottom:2px solid #C4971A; padding:6px;
                font-size:10px; font-weight:bold; letter-spacing:1px;
            }
        """)
        right_layout.addWidget(self.cart_table)

        # Summary
        sum_card = QFrame()
        sum_card.setStyleSheet("""
            QFrame { background:#FFFFFF; border:1px solid #E8C99A; border-radius:10px; }
        """)
        sum_layout = QVBoxLayout(sum_card)
        sum_layout.setContentsMargins(16, 14, 16, 14)
        sum_layout.setSpacing(10)

        def sum_row(label, attr):
            row = QHBoxLayout()
            lbl = QLabel(label)
            lbl.setFont(QFont("Segoe UI", 11))
            lbl.setStyleSheet("color:#9B7A5A; background:transparent; border:none;")
            val = QLabel("Rs 0")
            val.setFont(QFont("Segoe UI", 11, QFont.Medium))
            val.setStyleSheet("color:#2C0D14; background:transparent; border:none;")
            val.setAlignment(Qt.AlignRight)
            setattr(self, attr, val)
            row.addWidget(lbl); row.addStretch(); row.addWidget(val)
            return row

        sum_layout.addLayout(sum_row("Subtotal", "lbl_subtotal"))
        sum_layout.addLayout(sum_row("Tax (10%)", "lbl_tax"))

        div2 = QFrame()
        div2.setFixedHeight(1)
        div2.setStyleSheet("background:#E8C99A; border:none;")
        sum_layout.addWidget(div2)

        total_row = QHBoxLayout()
        total_lbl = QLabel("TOTAL")
        total_lbl.setFont(QFont("Segoe UI", 13, QFont.Bold))
        total_lbl.setStyleSheet("color:#2C0D14; background:transparent; border:none;")
        self.lbl_total = QLabel("Rs 0")
        self.lbl_total.setFont(QFont("Segoe UI", 18, QFont.Bold))
        self.lbl_total.setStyleSheet("color:#8B1A2A; background:transparent; border:none;")
        self.lbl_total.setAlignment(Qt.AlignRight)
        total_row.addWidget(total_lbl)
        total_row.addStretch()
        total_row.addWidget(self.lbl_total)
        sum_layout.addLayout(total_row)
        right_layout.addWidget(sum_card)

        btn_row = QHBoxLayout()
        btn_clear = QPushButton("🗑️  Clear")
        btn_clear.setCursor(Qt.PointingHandCursor)
        btn_clear.setStyleSheet("""
            QPushButton {
                background:transparent; color:#9B7A5A;
                border:1px solid #E8C99A; border-radius:8px;
                padding:10px; font-size:12px; font-weight:bold;
            }
            QPushButton:hover { background:#FFF0DC; color:#8B1A2A; border-color:#8B1A2A; }
        """)
        btn_clear.clicked.connect(self._clear_cart)

        self.btn_place = QPushButton("✅  Place Order")
        self.btn_place.setMinimumHeight(46)
        self.btn_place.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_place.setCursor(Qt.PointingHandCursor)
        self.btn_place.setStyleSheet("""
            QPushButton {
                background:#8B1A2A; color:white; border:none;
                border-radius:8px; padding:10px; font-size:13px; font-weight:bold;
            }
            QPushButton:hover { background:#A01F32; }
            QPushButton:pressed { background:#6B1220; }
        """)
        self.btn_place.clicked.connect(self._place_order)

        btn_row.addWidget(btn_clear, 1)
        btn_row.addWidget(self.btn_place, 2)
        right_layout.addLayout(btn_row)

        root.addWidget(right)

    def _load_menu(self, category="All"):
        self._current_cat = category
        for k, b in self.cat_btns.items():
            b.setChecked(k == category)
        self._refresh_menu_grid()

    def _on_search(self, text):
        self._refresh_menu_grid(text)

    def _refresh_menu_grid(self, search=""):
        cat = self._current_cat
        items = database.get_menu_items(cat if cat != "All" else None)
        if search:
            items = [i for i in items if search.lower() in i["name"].lower()]

        while self.menu_grid.count():
            item = self.menu_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        cols = 2
        for idx, item in enumerate(items):
            card = MenuItemCard(dict(item))
            card.add_clicked.connect(self._add_to_cart)
            self.menu_grid.addWidget(card, idx // cols, idx % cols)

    def _add_to_cart(self, item):
        for c in self.cart:
            if c["id"] == item["id"]:
                c["qty"] += 1
                self._refresh_cart()
                return
        self.cart.append({"id": item["id"], "name": item["name"],
                          "price": item["price"], "qty": 1})
        self._refresh_cart()

    def _refresh_cart(self):
        self.cart_table.setRowCount(0)
        subtotal = 0
        for entry in self.cart:
            r = self.cart_table.rowCount()
            self.cart_table.insertRow(r)

            name_item = QTableWidgetItem(f"  {entry['name']}")
            name_item.setFont(QFont("Segoe UI", 11))
            name_item.setForeground(QColor("#2C0D14"))

            qty_item = QTableWidgetItem(str(entry["qty"]))
            qty_item.setTextAlignment(Qt.AlignCenter)
            qty_item.setForeground(QColor("#8B1A2A"))
            qty_item.setFont(QFont("Segoe UI", 11, QFont.Bold))

            line_total = entry["price"] * entry["qty"]
            subtotal += line_total
            price_item = QTableWidgetItem(f"Rs {line_total:,.0f}")
            price_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            price_item.setForeground(QColor("#2A6B3A"))
            price_item.setFont(QFont("Segoe UI", 11, QFont.Medium))

            self.cart_table.setItem(r, 0, name_item)
            self.cart_table.setItem(r, 1, qty_item)
            self.cart_table.setItem(r, 2, price_item)
            self.cart_table.setRowHeight(r, 40)

        tax = subtotal * 0.10
        total = subtotal + tax
        self.lbl_subtotal.setText(f"Rs {subtotal:,.0f}")
        self.lbl_tax.setText(f"Rs {tax:,.0f}")
        self.lbl_total.setText(f"Rs {total:,.0f}")
        self.cart_count.setText(f"{sum(e['qty'] for e in self.cart)} items")

    def _clear_cart(self):
        self.cart.clear()
        self._refresh_cart()

    def _place_order(self):
        if not self.cart:
            QMessageBox.information(self, "Empty Cart", "Please add items first!")
            return
        subtotal = sum(e["price"] * e["qty"] for e in self.cart)
        tax = subtotal * 0.10
        total = subtotal + tax
        order_id = database.save_order(self.cart, total, "Counter")
        QMessageBox.information(
            self, "Order Placed! ✅",
            f"Order #ORD-{order_id:04d} placed!\n\nTotal: Rs {total:,.0f}"
        )
        self.cart.clear()
        self._refresh_cart()
        self.order_placed.emit()