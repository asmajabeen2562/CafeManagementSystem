from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView, QPushButton, QScrollArea
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor
import database


STATUS_COLORS = {
    "Pending":    "#E3B341",
    "Accepted":   "#58A6FF",
    "Processing": "#C4971A",
    "Delivered":  "#2A6B3A",
}

STATUS_NEXT = {
    "Pending":    "Accepted",
    "Accepted":   "Processing",
    "Processing": "Delivered",
}

STATUS_BTN = {
    "Pending":    ("✅  Accept Order",   "#2A6B3A"),
    "Accepted":   ("🔄  Start Processing", "#C4971A"),
    "Processing": ("🚚  Mark Delivered",  "#1A5276"),
    "Delivered":  None,
}


class OrderCard(QFrame):
    def __init__(self, order, parent=None):
        super().__init__(parent)
        self.order = order
        self.order_id = order["id"]
        self._build()

    def _build(self):
        status = self.order["status"]
        color = STATUS_COLORS.get(status, "#9B7A5A")

        self.setStyleSheet(f"""
            QFrame {{
                background: #FFFFFF;
                border: 1px solid #E8C99A;
                border-left: 5px solid {color};
                border-radius: 12px;
            }}
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(10)

        # Top row
        top = QHBoxLayout()

        order_id_lbl = QLabel(f"#ORD-{self.order_id:04d}")
        order_id_lbl.setFont(QFont("Segoe UI", 14, QFont.Bold))
        order_id_lbl.setStyleSheet(f"color:{color}; background:transparent;")

        table_lbl = QLabel(f"🪑  Table: {self.order['table_number']}")
        table_lbl.setFont(QFont("Segoe UI", 12, QFont.Bold))
        table_lbl.setStyleSheet("color:#2C0D14; background:transparent;")

        total_lbl = QLabel(f"Rs {self.order['total']:,.0f}")
        total_lbl.setFont(QFont("Segoe UI", 13, QFont.Bold))
        total_lbl.setStyleSheet("color:#8B1A2A; background:transparent;")

        status_badge = QLabel(f"  {status}  ")
        status_badge.setFont(QFont("Segoe UI", 10, QFont.Bold))
        status_badge.setStyleSheet(f"""
            background:{color}22; color:{color};
            border:1px solid {color}; border-radius:10px;
            padding:3px 10px;
        """)

        top.addWidget(order_id_lbl)
        top.addSpacing(12)
        top.addWidget(table_lbl)
        top.addStretch()
        top.addWidget(total_lbl)
        top.addSpacing(10)
        top.addWidget(status_badge)
        root.addLayout(top)

        # Items
        items = database.get_order_items(self.order_id)
        items_txt = "  •  ".join([f"{i['item_name']} x{i['qty']}" for i in items])
        items_lbl = QLabel(f"📋  {items_txt}")
        items_lbl.setFont(QFont("Segoe UI", 10))
        items_lbl.setStyleSheet("color:#9B7A5A; background:transparent;")
        items_lbl.setWordWrap(True)
        root.addWidget(items_lbl)

        # Time
        time_lbl = QLabel(f"🕐  {self.order['created_at']}")
        time_lbl.setFont(QFont("Segoe UI", 9))
        time_lbl.setStyleSheet("color:#C4A882; background:transparent;")
        root.addWidget(time_lbl)

        # Action button
        btn_info = STATUS_BTN.get(status)
        if btn_info:
            btn_text, btn_color = btn_info
            next_status = STATUS_NEXT[status]
            action_row = QHBoxLayout()
            action_row.addStretch()
            btn = QPushButton(btn_text)
            btn.setFixedHeight(36)
            btn.setFixedWidth(200)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
            btn.setStyleSheet(f"""
                QPushButton {{
                    background:{btn_color}; color:white;
                    border:none; border-radius:8px; font-weight:bold;
                }}
                QPushButton:hover {{ opacity:0.85; }}
            """)
            btn.clicked.connect(
                lambda _, oid=self.order_id, ns=next_status: self._update_status(oid, ns)
            )
            action_row.addWidget(btn)
            root.addLayout(action_row)

    def _update_status(self, order_id, new_status):
        database.update_order_status(order_id, new_status)
        # Refresh parent
        parent = self.parent()
        while parent:
            if hasattr(parent, 'load_orders'):
                parent.load_orders()
                break
            parent = parent.parent()


class OrdersPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()
        self.load_orders()

        # Auto refresh every 5 seconds
        self.timer = QTimer()
        self.timer.timeout.connect(self.load_orders)
        self.timer.start(5000)

    def _build(self):
        main = QVBoxLayout(self)
        main.setContentsMargins(28, 24, 28, 24)
        main.setSpacing(16)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("Live Orders")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color:#2C0D14;")
        hdr.addWidget(title)
        hdr.addStretch()

        self.count_lbl = QLabel("")
        self.count_lbl.setFont(QFont("Segoe UI", 11))
        self.count_lbl.setStyleSheet("color:#9B7A5A;")
        hdr.addWidget(self.count_lbl)

        refresh_btn = QPushButton("🔄  Refresh")
        refresh_btn.setObjectName("btn_ghost")
        refresh_btn.setCursor(Qt.PointingHandCursor)
        refresh_btn.clicked.connect(self.load_orders)
        hdr.addWidget(refresh_btn)
        main.addLayout(hdr)

        # Status filter chips
        filter_row = QHBoxLayout()
        filter_row.setSpacing(8)
        self.filter_btns = {}
        for status in ["All", "Pending", "Accepted", "Processing", "Delivered"]:
            color = STATUS_COLORS.get(status, "#9B7A5A")
            btn = QPushButton(status)
            btn.setCheckable(True)
            btn.setChecked(status == "All")
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFont(QFont("Segoe UI", 10, QFont.Medium))
            btn.setStyleSheet(f"""
                QPushButton {{
                    background:#FFFFFF; color:#9B7A5A;
                    border:1px solid #E8C99A; border-radius:16px;
                    padding:5px 14px; font-size:11px;
                }}
                QPushButton:checked {{
                    background:{color}; color:#FFFFFF;
                    border-color:{color};
                }}
                QPushButton:hover {{
                    background:#FFF0DC; color:#8B1A2A;
                    border-color:#8B1A2A;
                }}
            """)
            btn.clicked.connect(lambda _, s=status: self._filter(s))
            filter_row.addWidget(btn)
            self.filter_btns[status] = btn
        filter_row.addStretch()
        main.addLayout(filter_row)

        # Scroll area for order cards
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setStyleSheet("background:#FDF6E8;")

        self.cards_container = QWidget()
        self.cards_container.setStyleSheet("background:#FDF6E8;")
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setContentsMargins(0, 0, 8, 0)
        self.cards_layout.setSpacing(12)
        self.cards_layout.addStretch()

        self.scroll.setWidget(self.cards_container)
        main.addWidget(self.scroll)

        self._current_filter = "All"

    def _filter(self, status):
        self._current_filter = status
        for k, b in self.filter_btns.items():
            b.setChecked(k == status)
        self.load_orders()

    def load_orders(self):
        # Clear existing cards
        while self.cards_layout.count() > 1:
            w = self.cards_layout.takeAt(0)
            if w.widget():
                w.widget().deleteLater()

        orders = database.get_all_orders()

        if self._current_filter != "All":
            orders = [o for o in orders if o["status"] == self._current_filter]

        self.count_lbl.setText(f"{len(orders)} orders")

        if not orders:
            empty = QLabel("No orders yet! 🍽️")
            empty.setFont(QFont("Segoe UI", 13))
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet("color:#C4A882; padding:40px;")
            self.cards_layout.insertWidget(0, empty)
            return

        for order in orders:
            card = OrderCard(dict(order))
            self.cards_layout.insertWidget(
                self.cards_layout.count() - 1, card
            )