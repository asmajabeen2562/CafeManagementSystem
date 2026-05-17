from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QGridLayout, QSizePolicy, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor, QPainter, QBrush, QLinearGradient
import database


class MiniBarChart(QWidget):
    def __init__(self, data, color="#8B1A2A", parent=None):
        super().__init__(parent)
        self.data = data
        self.color = color
        self.setMinimumHeight(120)

    def set_data(self, data):
        self.data = data
        self.update()

    def paintEvent(self, event):
        if not self.data:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        pad_l, pad_r, pad_t, pad_b = 10, 10, 10, 30
        chart_w = w - pad_l - pad_r
        chart_h = h - pad_t - pad_b
        max_val = max(v for _, v in self.data) if self.data else 1
        if max_val == 0:
            max_val = 1
        n = len(self.data)
        bar_gap = 6
        bar_w = max(4, (chart_w - bar_gap * (n - 1)) // n)
        for i, (label, val) in enumerate(self.data):
            x = pad_l + i * (bar_w + bar_gap)
            bar_h = int((val / max_val) * chart_h)
            y = pad_t + chart_h - bar_h
            grad = QLinearGradient(x, y, x, y + bar_h)
            grad.setColorAt(0, QColor("#8B1A2A"))
            grad.setColorAt(1, QColor("#C4971A"))
            painter.setBrush(QBrush(grad))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(x, y, bar_w, bar_h, 3, 3)
            painter.setPen(QColor("#C4A882"))
            painter.setFont(QFont("Segoe UI", 7))
            short = label[-5:] if len(label) > 5 else label
            painter.drawText(x, h - 10, bar_w, 14, Qt.AlignCenter, short)
        painter.end()


class StatCard(QFrame):
    def __init__(self, title, value, subtitle, icon, color, parent=None):
        super().__init__(parent)
        self.setObjectName(f"stat_card_{color}")
        self.setMinimumHeight(110)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(6)

        top = QHBoxLayout()
        lbl = QLabel(title)
        lbl.setFont(QFont("Segoe UI", 10))
        lbl.setStyleSheet("color: #9B7A5A;")
        icon_lbl = QLabel(icon)
        icon_lbl.setFont(QFont("Segoe UI Emoji", 18))
        icon_lbl.setAlignment(Qt.AlignRight | Qt.AlignTop)
        top.addWidget(lbl)
        top.addStretch()
        top.addWidget(icon_lbl)
        layout.addLayout(top)

        color_map = {
            "blue": "#8B1A2A",
            "green": "#C4971A",
            "purple": "#6B3A2A",
            "orange": "#2A6B3A"
        }
        self.val_lbl = QLabel(str(value))
        self.val_lbl.setFont(QFont("Segoe UI", 26, QFont.Bold))
        self.val_lbl.setStyleSheet(f"color: {color_map.get(color, '#2C0D14')};")
        layout.addWidget(self.val_lbl)

        sub_lbl = QLabel(subtitle)
        sub_lbl.setFont(QFont("Segoe UI", 10))
        sub_lbl.setStyleSheet("color: #C4A882;")
        layout.addWidget(sub_lbl)

    def update_value(self, val):
        self.val_lbl.setText(str(val))


class RecentOrdersTable(QTableWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setColumnCount(3)
        self.setHorizontalHeaderLabels(["ORDER ID", "AMOUNT (Rs)", "TIME"])
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setShowGrid(False)
        self.setAlternatingRowColors(True)
        self.setStyleSheet("""
            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #FFF5E8;
                border: none;
            }
            QTableWidget::item { border-bottom: 1px solid #F5E8D0; color: #2C0D14; }
            QTableWidget::item:selected { background-color: #F5D06A44; color: #8B1A2A; }
        """)

    def load(self, rows):
        self.setRowCount(0)
        for row in rows:
            r = self.rowCount()
            self.insertRow(r)
            id_item = QTableWidgetItem(f"#ORD-{row['id']:04d}")
            id_item.setForeground(QColor("#8B1A2A"))
            id_item.setFont(QFont("Segoe UI", 11, QFont.Bold))
            amt_item = QTableWidgetItem(f"Rs {row['total']:,.0f}")
            amt_item.setForeground(QColor("#2A6B3A"))
            amt_item.setFont(QFont("Segoe UI", 11))
            time_item = QTableWidgetItem(str(row["created_at"]))
            time_item.setForeground(QColor("#9B7A5A"))
            for item in [id_item, amt_item, time_item]:
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
            self.setItem(r, 0, id_item)
            self.setItem(r, 1, amt_item)
            self.setItem(r, 2, time_item)
            self.setRowHeight(r, 44)


class DashboardPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()
        self.refresh()

    def _build(self):
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet("background: #FDF6E8;")

        container = QWidget()
        container.setStyleSheet("background: #FDF6E8;")
        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

        main = QVBoxLayout(container)
        main.setContentsMargins(28, 24, 28, 24)
        main.setSpacing(24)

        # Stat Cards
        cards_row = QHBoxLayout()
        cards_row.setSpacing(16)

        self.card_orders = StatCard("Total Orders", "0", "All time", "🛒", "blue")
        self.card_revenue = StatCard("Total Revenue", "Rs 0", "All time", "💰", "green")
        self.card_items = StatCard("Menu Items", "0", "Active items", "🍽️", "purple")
        self.card_today = StatCard("Today's Orders", "0", "Since midnight", "📈", "orange")

        for card in [self.card_orders, self.card_revenue, self.card_items, self.card_today]:
            card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            cards_row.addWidget(card)
        main.addLayout(cards_row)

        # Mid row
        mid_row = QHBoxLayout()
        mid_row.setSpacing(16)

        chart_card = QFrame()
        chart_card.setObjectName("card")
        chart_card.setMinimumHeight(220)
        chart_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        chart_layout = QVBoxLayout(chart_card)
        chart_layout.setContentsMargins(20, 16, 20, 16)

        chart_header = QHBoxLayout()
        chart_title = QLabel("Weekly Revenue")
        chart_title.setFont(QFont("Segoe UI", 13, QFont.Medium))
        chart_title.setStyleSheet("color: #2C0D14;")
        chart_header.addWidget(chart_title)
        chart_header.addStretch()
        sub = QLabel("Last 7 days")
        sub.setFont(QFont("Segoe UI", 10))
        sub.setStyleSheet("color: #9B7A5A;")
        chart_header.addWidget(sub)
        chart_layout.addLayout(chart_header)

        self.bar_chart = MiniBarChart([])
        chart_layout.addWidget(self.bar_chart)
        mid_row.addWidget(chart_card, 3)

        cat_card = QFrame()
        cat_card.setObjectName("card")
        cat_card.setMinimumHeight(220)
        cat_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        cat_layout = QVBoxLayout(cat_card)
        cat_layout.setContentsMargins(20, 16, 20, 16)

        cat_title = QLabel("Menu by Category")
        cat_title.setFont(QFont("Segoe UI", 13, QFont.Medium))
        cat_title.setStyleSheet("color: #2C0D14;")
        cat_layout.addWidget(cat_title)
        cat_layout.addSpacing(8)

        self.cat_labels = {}
        for label, key, color in [
            ("☕ Coffee", "Coffee", "#8B4513"),
            ("🍞 Bakery", "Bakery", "#B8860B"),
            ("🥗 Food", "Food", "#2A6B3A"),
            ("🧃 Beverages", "Beverages", "#1A5276"),
            ("🍰 Dessert", "Dessert", "#8B1A2A"),
        ]:
            row = QHBoxLayout()
            name_lbl = QLabel(label)
            name_lbl.setFont(QFont("Segoe UI", 11, QFont.Medium))
            name_lbl.setStyleSheet(f"color: {color};")
            count_lbl = QLabel("0 items")
            count_lbl.setFont(QFont("Segoe UI", 11))
            count_lbl.setStyleSheet("color: #C4A882;")
            count_lbl.setAlignment(Qt.AlignRight)
            row.addWidget(name_lbl)
            row.addStretch()
            row.addWidget(count_lbl)
            cat_layout.addLayout(row)
            self.cat_labels[key] = count_lbl

        mid_row.addWidget(cat_card, 2)
        main.addLayout(mid_row)

        # Recent Orders
        orders_card = QFrame()
        orders_card.setObjectName("card")
        orders_layout = QVBoxLayout(orders_card)
        orders_layout.setContentsMargins(20, 16, 20, 16)

        orders_header = QHBoxLayout()
        orders_title = QLabel("Recent Orders")
        orders_title.setFont(QFont("Segoe UI", 13, QFont.Medium))
        orders_title.setStyleSheet("color: #2C0D14;")
        orders_header.addWidget(orders_title)
        orders_header.addStretch()
        view_all = QLabel("View all →")
        view_all.setFont(QFont("Segoe UI", 10))
        view_all.setStyleSheet("color: #8B1A2A;")
        orders_header.addWidget(view_all)
        orders_layout.addLayout(orders_header)

        self.orders_table = RecentOrdersTable()
        self.orders_table.setFixedHeight(260)
        orders_layout.addWidget(self.orders_table)
        main.addWidget(orders_card)

    def refresh(self):
        stats = database.get_stats()
        self.card_orders.update_value(stats["total_orders"])
        self.card_revenue.update_value(f"Rs {stats['total_revenue']:,.0f}")
        self.card_items.update_value(stats["total_items"])

        conn = database.get_connection()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM orders WHERE date(created_at)=date('now')")
        today = c.fetchone()[0]
        conn.close()
        self.card_today.update_value(today)

        daily = stats["daily"]
        chart_data = [(row["day"], row["rev"]) for row in daily]
        self.bar_chart.set_data(chart_data)

        all_items = database.get_menu_items()
        counts = {}
        for item in all_items:
            cat = item["category"]
            counts[cat] = counts.get(cat, 0) + 1
        for key, lbl in self.cat_labels.items():
            lbl.setText(f"{counts.get(key, 0)} items")

        recent = database.get_recent_orders(8)
        self.orders_table.load(recent)