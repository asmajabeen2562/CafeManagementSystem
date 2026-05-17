from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QLineEdit, QScrollArea, QGridLayout, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor, QPainter, QLinearGradient, QBrush
import database

CATEGORIES = ["All", "Coffee", "Bakery", "Food", "Beverages", "Dessert"]
CAT_ICONS = {"Coffee":"☕","Bakery":"🍞","Food":"🥗","Beverages":"🧃","Dessert":"🍰","All":"📋"}
CAT_COLORS = {"Coffee":"#8B4513","Bakery":"#B8860B","Food":"#2A6B3A","Beverages":"#1A5276","Dessert":"#8B1A2A"}
CAT_BG = {"Coffee":"#FFF5E8","Bakery":"#FFF8EE","Food":"#F5FFF8","Beverages":"#EFF8FF","Dessert":"#FFF0F5","All":"#FDF6E8"}
ITEM_ICONS = {
    "Espresso":"☕","Cappuccino":"☕","Latte":"☕","Americano":"☕","Cold Brew":"🧊",
    "Chocolate Muffin":"🧁","Croissant":"🥐","Chocolate Donut":"🍩",
    "Club Sandwich":"🥪","Caesar Salad":"🥗","Chicken Wrap":"🌯",
    "Green Tea":"🍵","Mango Smoothie":"🥭","Fresh Orange Juice":"🍊",
    "Blueberry Cheesecake":"🍰",
}


class MenuCard(QFrame):
    add_signal = pyqtSignal(dict)

    def __init__(self, item, qty=0, parent=None):
        super().__init__(parent)
        self.item = item
        self.qty = qty
        self.setFixedHeight(170)
        self.setCursor(Qt.PointingHandCursor)
        self._apply_style()
        self._build()

    def _apply_style(self):
        cat = self.item.get("category","")
        bg = CAT_BG.get(cat, "#FFFFFF")
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg};
                border: 1px solid #E8C99A;
                border-radius: 16px;
            }}
            QFrame:hover {{
                border: 2px solid #8B1A2A;
                background-color: #FFF5E8;
            }}
        """)

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(6)

        cat = self.item.get("category","")
        item_icon = ITEM_ICONS.get(self.item["name"], CAT_ICONS.get(cat,"🍽️"))

        icon_lbl = QLabel(item_icon)
        icon_lbl.setFont(QFont("Segoe UI Emoji", 30))
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_lbl.setStyleSheet("background:transparent; border:none;")

        name_lbl = QLabel(self.item["name"])
        name_lbl.setFont(QFont("Segoe UI", 12, QFont.Bold))
        name_lbl.setAlignment(Qt.AlignCenter)
        name_lbl.setWordWrap(True)
        name_lbl.setStyleSheet(f"color:#2C0D14; background:transparent; border:none;")

        cat_lbl = QLabel(f"{CAT_ICONS.get(cat,'')} {cat}")
        cat_lbl.setFont(QFont("Segoe UI", 9))
        cat_lbl.setAlignment(Qt.AlignCenter)
        cat_lbl.setStyleSheet(f"color:{CAT_COLORS.get(cat,'#9B7A5A')}; background:transparent; border:none;")

        bottom = QHBoxLayout()
        price_lbl = QLabel(f"Rs {self.item['price']:,.0f}")
        price_lbl.setFont(QFont("Segoe UI", 13, QFont.Bold))
        price_lbl.setStyleSheet("color:#8B1A2A; background:transparent; border:none;")

        self.add_btn = QPushButton("＋ Add")
        self.add_btn.setFixedSize(75, 32)
        self.add_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.add_btn.setCursor(Qt.PointingHandCursor)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #8B1A2A;
                color: white; border: none;
                border-radius: 8px; font-weight: bold;
            }
            QPushButton:hover { background-color: #A01F32; }
        """)
        self.add_btn.clicked.connect(lambda: self.add_signal.emit(dict(self.item)))

        bottom.addWidget(price_lbl)
        bottom.addStretch()
        bottom.addWidget(self.add_btn)

        lay.addWidget(icon_lbl)
        lay.addWidget(name_lbl)
        lay.addWidget(cat_lbl)
        lay.addLayout(bottom)

    def mousePressEvent(self, e):
        self.add_signal.emit(dict(self.item))


class CustomerMenuPage(QWidget):
    go_cart = pyqtSignal()
    cart_updated = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.cart = []
        self._active_cat = "All"
        self._search_text = ""
        self._build()
        self._refresh_grid()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Hero banner
        hero = QFrame()
        hero.setFixedHeight(80)
        hero.setStyleSheet("background: transparent;")

        def paint_hero(event):
            painter = QPainter(hero)
            grad = QLinearGradient(0, 0, hero.width(), 0)
            grad.setColorAt(0, QColor("#FDF6E8"))
            grad.setColorAt(1, QColor("#FFF5E8"))
            painter.fillRect(hero.rect(), grad)
            painter.end()
        hero.paintEvent = paint_hero

        hero_lay = QHBoxLayout(hero)
        hero_lay.setContentsMargins(28, 0, 28, 0)
        welcome = QLabel("🍽️  What would you like today?")
        welcome.setFont(QFont("Segoe UI", 16, QFont.Bold))
        welcome.setStyleSheet("color:#2C0D14; background:transparent;")
        sub = QLabel("Fresh • Delicious • Made with Love ☕")
        sub.setFont(QFont("Segoe UI", 10))
        sub.setStyleSheet("color:#9B7A5A; background:transparent;")
        txt_col = QVBoxLayout()
        txt_col.setSpacing(2)
        txt_col.addWidget(welcome)
        txt_col.addWidget(sub)
        hero_lay.addLayout(txt_col)
        hero_lay.addStretch()
        root.addWidget(hero)

        # Search + filter bar
        bar = QFrame()
        bar.setStyleSheet("background:#FFFAF0; border-bottom:1px solid #E8C99A;")
        bar_lay = QVBoxLayout(bar)
        bar_lay.setContentsMargins(24, 10, 24, 10)
        bar_lay.setSpacing(10)

        search_row = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("🔍   Search items — Cappuccino, Sandwich...")
        self.search.setFixedHeight(40)
        self.search.setStyleSheet("""
            QLineEdit {
                background:#FFFFFF; border:1px solid #E8C99A;
                border-radius:10px; color:#2C0D14;
                padding:0 16px; font-size:13px;
            }
            QLineEdit:focus { border:2px solid #8B1A2A; }
        """)
        self.search.textChanged.connect(self._on_search)
        search_row.addWidget(self.search)
        bar_lay.addLayout(search_row)

        cat_row = QHBoxLayout()
        cat_row.setSpacing(8)
        self.cat_btns = {}
        for cat in CATEGORIES:
            btn = QPushButton(f"{CAT_ICONS.get(cat,'')}  {cat}")
            btn.setCheckable(True)
            btn.setChecked(cat == "All")
            btn.setFixedHeight(36)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFont(QFont("Segoe UI", 10, QFont.Medium))
            btn.setStyleSheet("""
                QPushButton {
                    background:#FFFFFF; color:#9B7A5A;
                    border:1px solid #E8C99A; border-radius:18px;
                    padding:0 16px; font-size:11px;
                }
                QPushButton:hover { background:#FFF0DC; color:#8B1A2A; border-color:#8B1A2A; }
                QPushButton:checked { background:#8B1A2A; color:#FFFFFF; border-color:#8B1A2A; }
            """)
            btn.clicked.connect(lambda _, c=cat: self._set_cat(c))
            cat_row.addWidget(btn)
            self.cat_btns[cat] = btn
        cat_row.addStretch()
        bar_lay.addLayout(cat_row)
        root.addWidget(bar)

        # Menu grid
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("background:#FDF6E8;")

        self.grid_container = QWidget()
        self.grid_container.setStyleSheet("background:#FDF6E8;")
        self.grid = QGridLayout(self.grid_container)
        self.grid.setSpacing(14)
        self.grid.setContentsMargins(24, 18, 24, 18)
        scroll.setWidget(self.grid_container)
        root.addWidget(scroll)

    def _set_cat(self, cat):
        self._active_cat = cat
        for k, b in self.cat_btns.items():
            b.setChecked(k == cat)
        self._refresh_grid()

    def _on_search(self, text):
        self._search_text = text
        self._refresh_grid()

    def _refresh_grid(self):
        while self.grid.count():
            w = self.grid.takeAt(0)
            if w.widget():
                w.widget().deleteLater()

        items = database.get_menu_items(
            self._active_cat if self._active_cat != "All" else None
        )
        if self._search_text:
            items = [i for i in items if self._search_text.lower() in i["name"].lower()]

        cols = 4
        for idx, item in enumerate(items):
            qty = next((c["qty"] for c in self.cart if c["id"] == item["id"]), 0)
            card = MenuCard(dict(item), qty)
            card.add_signal.connect(self._add_to_cart)
            self.grid.addWidget(card, idx // cols, idx % cols)

    def _add_to_cart(self, item):
        for c in self.cart:
            if c["id"] == item["id"]:
                c["qty"] += 1
                self._refresh_grid()
                self.cart_updated.emit(self.cart)
                return
        self.cart.append({**item, "qty": 1})
        self._refresh_grid()
        self.cart_updated.emit(self.cart)

    def reset(self):
        self.cart = []
        self._active_cat = "All"
        self._search_text = ""
        self.search.clear()
        for k, b in self.cat_btns.items():
            b.setChecked(k == "All")
        self._refresh_grid()
        self.cart_updated.emit(self.cart)