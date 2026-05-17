from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QPushButton
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
import database

class FeedbackPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()
        self.load()

    def _build(self):
        main = QVBoxLayout(self)
        main.setContentsMargins(28, 24, 28, 24)
        main.setSpacing(20)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("Customer Feedback")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet("color:#2C0D14;")
        hdr.addWidget(title)
        hdr.addStretch()

        self.avg_lbl = QLabel("Avg Rating: ⭐ --")
        self.avg_lbl.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.avg_lbl.setStyleSheet("color:#C4971A;")
        hdr.addWidget(self.avg_lbl)

        refresh = QPushButton("🔄  Refresh")
        refresh.setObjectName("btn_ghost")
        refresh.setCursor(Qt.PointingHandCursor)
        refresh.clicked.connect(self.load)
        hdr.addWidget(refresh)
        main.addLayout(hdr)

        # Avg card
        avg_card = QFrame()
        avg_card.setObjectName("card")
        avg_card.setFixedHeight(90)
        avg_lay = QHBoxLayout(avg_card)
        avg_lay.setContentsMargins(24, 0, 24, 0)

        for icon, label, attr in [
            ("⭐", "Average Rating", "stat_avg"),
            ("💬", "Total Reviews", "stat_count"),
            ("🤩", "5 Star Reviews", "stat_five"),
        ]:
            col = QVBoxLayout()
            col.setAlignment(Qt.AlignCenter)
            ic = QLabel(icon)
            ic.setFont(QFont("Segoe UI Emoji", 20))
            ic.setAlignment(Qt.AlignCenter)
            ic.setStyleSheet("background:transparent;")
            vl = QLabel("--")
            vl.setFont(QFont("Segoe UI", 18, QFont.Bold))
            vl.setAlignment(Qt.AlignCenter)
            vl.setStyleSheet("color:#8B1A2A; background:transparent;")
            lb = QLabel(label)
            lb.setFont(QFont("Segoe UI", 9))
            lb.setAlignment(Qt.AlignCenter)
            lb.setStyleSheet("color:#9B7A5A; background:transparent;")
            setattr(self, attr, vl)
            col.addWidget(ic); col.addWidget(vl); col.addWidget(lb)

            avg_lay.addLayout(col)
            if label != "5 Star Reviews":
                div = QFrame()
                div.setFixedWidth(1)
                div.setStyleSheet("background:#E8C99A;")
                avg_lay.addWidget(div)

        main.addWidget(avg_card)

        # Table
        card = QFrame()
        card.setObjectName("card")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["#", "ORDER ID", "RATING", "COMMENT", "DATE"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(2, 120)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget { background:#FFFFFF; alternate-background-color:#FFF5E8; border:none; }
            QTableWidget::item { border-bottom:1px solid #F5E8D0; color:#2C0D14; padding:8px; }
        """)
        cl.addWidget(self.table)
        main.addWidget(card)

    def load(self):
        rows = database.get_all_feedback()
        avg = database.get_avg_rating()

        self.stat_avg.setText(f"{avg} ⭐")
        self.stat_count.setText(str(len(rows)))
        five = sum(1 for r in rows if r["rating"] == 5)
        self.stat_five.setText(str(five))
        self.avg_lbl.setText(f"Avg Rating: {'⭐' * round(avg)} {avg}/5")

        self.table.setRowCount(0)
        stars = {1:"⭐", 2:"⭐⭐", 3:"⭐⭐⭐", 4:"⭐⭐⭐⭐", 5:"⭐⭐⭐⭐⭐"}
        for idx, row in enumerate(rows):
            r = self.table.rowCount()
            self.table.insertRow(r)

            n = QTableWidgetItem(str(idx+1))
            n.setTextAlignment(Qt.AlignCenter)
            n.setForeground(QColor("#C4971A"))

            oid = QTableWidgetItem(f"#ORD-{row['order_id']:04d}" if row['order_id'] else "N/A")
            oid.setForeground(QColor("#8B1A2A"))
            oid.setFont(QFont("Segoe UI", 11, QFont.Bold))

            star = QTableWidgetItem(stars.get(row["rating"], str(row["rating"])))
            star.setTextAlignment(Qt.AlignCenter)

            comment = QTableWidgetItem(row["comment"] or "No comment")
            comment.setForeground(QColor("#9B7A5A") if not row["comment"] else QColor("#2C0D14"))

            date = QTableWidgetItem(str(row["created_at"]))
            date.setForeground(QColor("#9B7A5A"))

            for item in [n, oid, star, comment, date]:
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
            n.setTextAlignment(Qt.AlignCenter)
            star.setTextAlignment(Qt.AlignCenter)

            self.table.setItem(r, 0, n)
            self.table.setItem(r, 1, oid)
            self.table.setItem(r, 2, star)
            self.table.setItem(r, 3, comment)
            self.table.setItem(r, 4, date)
            self.table.setRowHeight(r, 48)