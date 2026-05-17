from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QPushButton, QScrollArea, QLineEdit, QMessageBox, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor
import database

class CustomerCartPage(QWidget):
    go_back = pyqtSignal()
    order_placed = pyqtSignal(int, float, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.cart = []
        self._build()

    def _build(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # LEFT - Cart items
        left = QWidget()
        left.setStyleSheet("background:#FDF6E8;")
        left_lay = QVBoxLayout(left)
        left_lay.setContentsMargins(32, 24, 24, 24)
        left_lay.setSpacing(16)

        # Header
        hdr = QHBoxLayout()
        back_btn = QPushButton("← Back to Menu")
        back_btn.setCursor(Qt.PointingHandCursor)
        back_btn.setFont(QFont("Segoe UI", 11))
        back_btn.setStyleSheet("""
            QPushButton {
                background:transparent; color:#8B1A2A;
                border:1px solid #8B1A2A; border-radius:8px;
                padding:7px 16px; font-weight:bold;
            }
            QPushButton:hover { background:#FFF0DC; }
        """)
        back_btn.clicked.connect(self.go_back.emit)
        title = QLabel("🛒  Your Order")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setStyleSheet("color:#2C0D14;")
        hdr.addWidget(back_btn)
        hdr.addSpacing(16)
        hdr.addWidget(title)
        hdr.addStretch()
        left_lay.addLayout(hdr)

        # Cart scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background:#FDF6E8;")
        self.cart_container = QWidget()
        self.cart_container.setStyleSheet("background:#FDF6E8;")
        self.cart_layout = QVBoxLayout(self.cart_container)
        self.cart_layout.setContentsMargins(0, 0, 8, 0)
        self.cart_layout.setSpacing(10)
        self.cart_layout.addStretch()
        scroll.setWidget(self.cart_container)
        left_lay.addWidget(scroll)

        root.addWidget(left, 3)

        # RIGHT - Summary
        right = QWidget()
        right.setFixedWidth(380)
        right.setStyleSheet("background:#FFFAF0; border-left:1px solid #E8C99A;")
        right_lay = QVBoxLayout(right)
        right_lay.setContentsMargins(24, 28, 24, 24)
        right_lay.setSpacing(16)

        sum_title = QLabel("Order Summary")
        sum_title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        sum_title.setStyleSheet("color:#2C0D14;")
        right_lay.addWidget(sum_title)

        # Table number
        tbl_lbl = QLabel("Table Number")
        tbl_lbl.setFont(QFont("Segoe UI", 11, QFont.Medium))
        tbl_lbl.setStyleSheet("color:#9B7A5A;")
        self.table_input = QLineEdit()
        self.table_input.setPlaceholderText("Enter your table number...")
        self.table_input.setFixedHeight(44)
        self.table_input.setFont(QFont("Segoe UI", 13))
        self.table_input.setStyleSheet("""
            QLineEdit {
                background:#FFFFFF; border:2px solid #E8C99A;
                border-radius:10px; color:#2C0D14; padding:0 14px;
            }
            QLineEdit:focus { border-color:#8B1A2A; }
        """)
        right_lay.addWidget(tbl_lbl)
        right_lay.addWidget(self.table_input)
        right_lay.addSpacing(8)

        # Summary card
        sum_card = QFrame()
        sum_card.setStyleSheet("""
            QFrame {
                background:#FFFFFF; border:1px solid #E8C99A;
                border-radius:14px;
            }
        """)
        sc_lay = QVBoxLayout(sum_card)
        sc_lay.setContentsMargins(20, 18, 20, 18)
        sc_lay.setSpacing(12)

        def row(lbl_text, attr, bold=False):
            r = QHBoxLayout()
            l = QLabel(lbl_text)
            l.setFont(QFont("Segoe UI", 12, QFont.Bold if bold else QFont.Normal))
            l.setStyleSheet(f"color:{'#2C0D14' if bold else '#9B7A5A'}; background:transparent; border:none;")
            v = QLabel("Rs 0")
            v.setFont(QFont("Segoe UI", 13 if bold else 12, QFont.Bold))
            v.setStyleSheet(f"color:{'#8B1A2A' if bold else '#2C0D14'}; background:transparent; border:none;")
            v.setAlignment(Qt.AlignRight)
            setattr(self, attr, v)
            r.addWidget(l); r.addStretch(); r.addWidget(v)
            return r

        sc_lay.addLayout(row("Subtotal", "lbl_sub"))
        sc_lay.addLayout(row("Tax (10%)", "lbl_tax"))

        div = QFrame()
        div.setFixedHeight(1)
        div.setStyleSheet("background:#E8C99A; border:none;")
        sc_lay.addWidget(div)
        sc_lay.addLayout(row("TOTAL", "lbl_total", True))
        right_lay.addWidget(sum_card)
        right_lay.addStretch()

        # Place order btn
        self.place_btn = QPushButton("✅   Place Order")
        self.place_btn.setFixedHeight(54)
        self.place_btn.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.place_btn.setCursor(Qt.PointingHandCursor)
        self.place_btn.setStyleSheet("""
            QPushButton {
                background:#8B1A2A; color:white;
                border:none; border-radius:12px; font-weight:bold;
            }
            QPushButton:hover { background:#A01F32; }
            QPushButton:pressed { background:#6B1220; }
        """)
        self.place_btn.clicked.connect(self._place_order)
        right_lay.addWidget(self.place_btn)

        clr_btn = QPushButton("🗑️  Clear Cart")
        clr_btn.setFixedHeight(38)
        clr_btn.setCursor(Qt.PointingHandCursor)
        clr_btn.setFont(QFont("Segoe UI", 11))
        clr_btn.setStyleSheet("""
            QPushButton {
                background:transparent; color:#9B7A5A;
                border:1px solid #E8C99A; border-radius:9px;
            }
            QPushButton:hover { background:#FFF0DC; color:#8B1A2A; border-color:#8B1A2A; }
        """)
        clr_btn.clicked.connect(self._clear)
        right_lay.addWidget(clr_btn)

        root.addWidget(right)

    def load_cart(self, cart):
        self.cart = [dict(c) for c in cart]
        self._refresh()

    def _refresh(self):
        # Clear
        while self.cart_layout.count() > 1:
            w = self.cart_layout.takeAt(0)
            if w.widget():
                w.widget().deleteLater()

        if not self.cart:
            empty = QLabel("Your cart is empty!\nGo back and add some items 🍽️")
            empty.setFont(QFont("Segoe UI", 13))
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet("color:#C4A882;")
            self.cart_layout.insertWidget(0, empty)
            self.lbl_sub.setText("Rs 0")
            self.lbl_tax.setText("Rs 0")
            self.lbl_total.setText("Rs 0")
            return

        from customer_menu_page import ITEM_ICONS, CAT_ICONS
        for entry in self.cart:
            icon = ITEM_ICONS.get(entry["name"], "🍽️")
            row_frame = QFrame()
            row_frame.setStyleSheet("""
                QFrame {
                    background:#FFFFFF; border:1px solid #E8C99A;
                    border-radius:12px;
                }
            """)
            row_lay = QHBoxLayout(row_frame)
            row_lay.setContentsMargins(16, 12, 16, 12)
            row_lay.setSpacing(12)

            ic = QLabel(icon)
            ic.setFont(QFont("Segoe UI Emoji", 22))
            ic.setStyleSheet("background:transparent; border:none;")

            info = QVBoxLayout()
            nm = QLabel(entry["name"])
            nm.setFont(QFont("Segoe UI", 12, QFont.Bold))
            nm.setStyleSheet("color:#2C0D14; background:transparent; border:none;")
            pr = QLabel(f"Rs {entry['price']:,.0f} each")
            pr.setFont(QFont("Segoe UI", 10))
            pr.setStyleSheet("color:#9B7A5A; background:transparent; border:none;")
            info.addWidget(nm); info.addWidget(pr)

            # Qty controls
            qty_lay = QHBoxLayout()
            qty_lay.setSpacing(6)

            def mk_btn(text, fn, color="#8B1A2A"):
                b = QPushButton(text)
                b.setFixedSize(30, 30)
                b.setCursor(Qt.PointingHandCursor)
                b.setFont(QFont("Segoe UI", 13, QFont.Bold))
                b.setStyleSheet(f"""
                    QPushButton {{
                        background:{color}; color:white;
                        border:none; border-radius:6px; font-weight:bold;
                    }}
                    QPushButton:hover {{ opacity:.85; }}
                """)
                b.clicked.connect(fn)
                return b

            qty_lbl = QLabel(str(entry["qty"]))
            qty_lbl.setFont(QFont("Segoe UI", 13, QFont.Bold))
            qty_lbl.setFixedWidth(28)
            qty_lbl.setAlignment(Qt.AlignCenter)
            qty_lbl.setStyleSheet("color:#2C0D14; background:transparent; border:none;")

            minus_btn = mk_btn("−", lambda _, e=entry, q=qty_lbl: self._change_qty(e, -1, q), "#C4971A")
            plus_btn  = mk_btn("＋", lambda _, e=entry, q=qty_lbl: self._change_qty(e, +1, q))

            qty_lay.addWidget(minus_btn)
            qty_lay.addWidget(qty_lbl)
            qty_lay.addWidget(plus_btn)

            total_lbl = QLabel(f"Rs {entry['price']*entry['qty']:,.0f}")
            total_lbl.setFont(QFont("Segoe UI", 13, QFont.Bold))
            total_lbl.setStyleSheet("color:#8B1A2A; background:transparent; border:none; min-width:80px;")
            total_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

            rm = QPushButton("✕")
            rm.setFixedSize(28, 28)
            rm.setCursor(Qt.PointingHandCursor)
            rm.setStyleSheet("""
                QPushButton {
                    background:#F5ECD7; color:#8B1A2A;
                    border:none; border-radius:6px; font-weight:bold;
                }
                QPushButton:hover { background:#8B1A2A; color:white; }
            """)
            rm.clicked.connect(lambda _, eid=entry["id"]: self._remove(eid))

            row_lay.addWidget(ic)
            row_lay.addLayout(info)
            row_lay.addStretch()
            row_lay.addLayout(qty_lay)
            row_lay.addSpacing(8)
            row_lay.addWidget(total_lbl)
            row_lay.addSpacing(8)
            row_lay.addWidget(rm)

            self.cart_layout.insertWidget(self.cart_layout.count()-1, row_frame)

        sub = sum(e["price"]*e["qty"] for e in self.cart)
        tax = sub * 0.1
        total = sub + tax
        self.lbl_sub.setText(f"Rs {sub:,.0f}")
        self.lbl_tax.setText(f"Rs {tax:,.0f}")
        self.lbl_total.setText(f"Rs {total:,.0f}")

    def _change_qty(self, entry, delta, lbl):
        for c in self.cart:
            if c["id"] == entry["id"]:
                c["qty"] = max(1, c["qty"] + delta)
                entry["qty"] = c["qty"]
                lbl.setText(str(c["qty"]))
                break
        self._refresh_totals()

    def _refresh_totals(self):
        sub = sum(e["price"]*e["qty"] for e in self.cart)
        tax = sub * 0.1
        self.lbl_sub.setText(f"Rs {sub:,.0f}")
        self.lbl_tax.setText(f"Rs {tax:,.0f}")
        self.lbl_total.setText(f"Rs {sub+tax:,.0f}")

    def _remove(self, eid):
        self.cart = [c for c in self.cart if c["id"] != eid]
        self._refresh()

    def _clear(self):
        self.cart = []
        self._refresh()

    def _place_order(self):
        if not self.cart:
            QMessageBox.information(self, "Empty Cart", "Please add items first!")
            return
        table = self.table_input.text().strip() or "Counter"
        sub = sum(e["price"]*e["qty"] for e in self.cart)
        total = sub * 1.1
        order_id = database.save_order(self.cart, total, table)
        self.order_placed.emit(order_id, total, table)