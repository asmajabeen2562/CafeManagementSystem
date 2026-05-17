from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QDialog
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont
import database


class CustomerConfirmationPage(QWidget):
    go_feedback = pyqtSignal(int)
    go_menu = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._order_id = None
        self._delivered_shown = False
        self._status_timer = QTimer()
        self._status_timer.timeout.connect(self._check_status)
        self._build()

    def _build(self):
        self.setStyleSheet("background:#FDF6E8;")
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setAlignment(Qt.AlignCenter)

        card = QFrame()
        card.setFixedWidth(660)
        card.setStyleSheet("""
            QFrame {
                background:#FFFFFF;
                border:1px solid #E8C99A;
                border-radius:24px;
            }
        """)
        c_lay = QVBoxLayout(card)
        c_lay.setContentsMargins(48, 32, 48, 32)
        c_lay.setSpacing(14)
        c_lay.setAlignment(Qt.AlignCenter)

        # Icon
        self.status_icon = QLabel("✅")
        self.status_icon.setFont(QFont("Segoe UI Emoji", 52))
        self.status_icon.setAlignment(Qt.AlignCenter)
        self.status_icon.setStyleSheet("background:transparent; border:none;")

        self.main_title = QLabel("Order Placed Successfully!")
        self.main_title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        self.main_title.setAlignment(Qt.AlignCenter)
        self.main_title.setStyleSheet("color:#2A6B3A; background:transparent; border:none;")

        self.order_info = QLabel("")
        self.order_info.setFont(QFont("Segoe UI", 12))
        self.order_info.setAlignment(Qt.AlignCenter)
        self.order_info.setStyleSheet("color:#9B7A5A; background:transparent; border:none;")

        # Token card
        token_frame = QFrame()
        token_frame.setStyleSheet("""
            QFrame {
                background: #2C0D14;
                border-radius:16px; border:none;
            }
        """)
        tk_lay = QVBoxLayout(token_frame)
        tk_lay.setContentsMargins(32, 14, 32, 14)
        tk_lay.setAlignment(Qt.AlignCenter)
        tk_lay.setSpacing(2)

        tk_top = QLabel("YOUR TOKEN NUMBER")
        tk_top.setFont(QFont("Segoe UI", 9, QFont.Bold))
        tk_top.setAlignment(Qt.AlignCenter)
        tk_top.setStyleSheet("color:#8B5A65; background:transparent; border:none; letter-spacing:2px;")

        self.token_lbl = QLabel("#0000")
        self.token_lbl.setFont(QFont("Segoe UI", 42, QFont.Bold))
        self.token_lbl.setAlignment(Qt.AlignCenter)
        self.token_lbl.setStyleSheet("color:#F5D06A; background:transparent; border:none;")

        tk_note = QLabel("Please wait — your order is being prepared ☕")
        tk_note.setFont(QFont("Segoe UI", 10))
        tk_note.setAlignment(Qt.AlignCenter)
        tk_note.setStyleSheet("color:#8B5A65; background:transparent; border:none;")

        tk_lay.addWidget(tk_top)
        tk_lay.addWidget(self.token_lbl)
        tk_lay.addWidget(tk_note)

        # Status tracker
        status_frame = QFrame()
        status_frame.setStyleSheet("""
            QFrame {
                background:#FFFAF0;
                border:1px solid #E8C99A;
                border-radius:14px;
            }
        """)
        st_lay = QVBoxLayout(status_frame)
        st_lay.setContentsMargins(24, 16, 24, 16)
        st_lay.setSpacing(12)

        st_title = QLabel("Live Order Status")
        st_title.setFont(QFont("Segoe UI", 11, QFont.Bold))
        st_title.setStyleSheet("color:#2C0D14; background:transparent; border:none;")
        st_lay.addWidget(st_title)

        steps = [
            ("🕐", "Pending",    "Waiting for\nconfirmation"),
            ("✅", "Accepted",   "Order\nconfirmed"),
            ("👨‍🍳", "Processing", "Being\nprepared"),
            ("🚚", "Delivered",  "Ready to\ncollect!"),
        ]

        self.step_widgets = {}
        steps_row = QHBoxLayout()
        steps_row.setSpacing(0)

        for i, (icon, status, desc) in enumerate(steps):
            col = QVBoxLayout()
            col.setAlignment(Qt.AlignCenter)
            col.setSpacing(3)

            ic = QLabel(icon)
            ic.setFont(QFont("Segoe UI Emoji", 22))
            ic.setAlignment(Qt.AlignCenter)
            ic.setStyleSheet("background:transparent; border:none;")

            lbl = QLabel(status)
            lbl.setFont(QFont("Segoe UI", 10, QFont.Bold))
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setStyleSheet("color:#C4A882; background:transparent; border:none;")

            dl = QLabel(desc)
            dl.setFont(QFont("Segoe UI", 8))
            dl.setAlignment(Qt.AlignCenter)
            dl.setWordWrap(True)
            dl.setStyleSheet("color:#C4A882; background:transparent; border:none;")
            dl.setMaximumWidth(100)

            col.addWidget(ic)
            col.addWidget(lbl)
            col.addWidget(dl)
            steps_row.addLayout(col)
            self.step_widgets[status] = (ic, lbl, dl)

            if i < len(steps) - 1:
                arrow = QLabel("→")
                arrow.setFont(QFont("Segoe UI", 18))
                arrow.setAlignment(Qt.AlignCenter)
                arrow.setStyleSheet("color:#E8C99A; background:transparent; border:none;")
                steps_row.addWidget(arrow)

        st_lay.addLayout(steps_row)

        self.status_msg = QLabel("⏳  Waiting for cafe to accept your order...")
        self.status_msg.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.status_msg.setAlignment(Qt.AlignCenter)
        self.status_msg.setStyleSheet("color:#C4971A; background:transparent; border:none;")
        st_lay.addWidget(self.status_msg)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self.feedback_btn = QPushButton("⭐  Rate Your Experience")
        self.feedback_btn.setFixedHeight(44)
        self.feedback_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.feedback_btn.setCursor(Qt.PointingHandCursor)
        self.feedback_btn.setVisible(False)
        self.feedback_btn.setStyleSheet("""
            QPushButton {
                background:#C4971A; color:white;
                border:none; border-radius:10px; font-weight:bold;
            }
            QPushButton:hover { background:#D4A820; }
        """)
        self.feedback_btn.clicked.connect(
            lambda: self.go_feedback.emit(self._order_id)
        )

        self.new_order_btn = QPushButton("🍽️  New Order")
        self.new_order_btn.setFixedHeight(44)
        self.new_order_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.new_order_btn.setCursor(Qt.PointingHandCursor)
        self.new_order_btn.setStyleSheet("""
            QPushButton {
                background:#8B1A2A; color:white;
                border:none; border-radius:10px; font-weight:bold;
            }
            QPushButton:hover { background:#A01F32; }
        """)
        self.new_order_btn.clicked.connect(self.go_menu.emit)

        btn_row.addWidget(self.feedback_btn)
        btn_row.addWidget(self.new_order_btn)

        c_lay.addWidget(self.status_icon)
        c_lay.addWidget(self.main_title)
        c_lay.addWidget(self.order_info)
        c_lay.addWidget(token_frame)
        c_lay.addWidget(status_frame)
        c_lay.addLayout(btn_row)

        root.addWidget(card, 0, Qt.AlignCenter)

    def show_confirmation(self, order_id, total, table, cart):
        self._order_id = order_id
        self._delivered_shown = False
        self.token_lbl.setText(f"#{order_id:04d}")
        self.order_info.setText(f"Table: {table}  •  Total: Rs {total:,.0f}")
        self._update_status_ui("Pending")
        self.feedback_btn.setVisible(False)
        self.main_title.setText("Order Placed Successfully!")
        self.main_title.setStyleSheet("color:#2A6B3A; background:transparent; border:none;")
        self._status_timer.start(4000)

    def _check_status(self):
        if not self._order_id:
            return
        status = database.get_order_status(self._order_id)
        self._update_status_ui(status)

    def _update_status_ui(self, current_status):
        order_steps = ["Pending", "Accepted", "Processing", "Delivered"]
        current_idx = (
            order_steps.index(current_status)
            if current_status in order_steps else 0
        )

        colors = {
            "Pending":    "#E3B341",
            "Accepted":   "#1A5276",
            "Processing": "#C4971A",
            "Delivered":  "#2A6B3A",
        }
        msgs = {
            "Pending":    "⏳  Waiting for cafe to accept your order...",
            "Accepted":   "✅  Your order has been accepted!",
            "Processing": "👨‍🍳  Your order is being prepared in kitchen...",
            "Delivered":  "🎉  Your order is ready! Please collect it!",
        }
        icons_map = {
            "Pending":    "🕐",
            "Accepted":   "✅",
            "Processing": "👨‍🍳",
            "Delivered":  "🎉",
        }

        color = colors.get(current_status, "#C4971A")
        self.status_msg.setText(msgs.get(current_status, ""))
        self.status_msg.setStyleSheet(
            f"color:{color}; background:transparent; border:none; font-weight:bold; font-size:13px;"
        )
        self.status_icon.setText(icons_map.get(current_status, "✅"))

        for i, step in enumerate(order_steps):
            ic, lbl, dl = self.step_widgets[step]
            if i <= current_idx:
                c = colors.get(step, "#C4971A")
                lbl.setStyleSheet(
                    f"color:{c}; background:transparent; border:none; font-weight:bold;"
                )
                dl.setStyleSheet(
                    f"color:{c}; background:transparent; border:none;"
                )
            else:
                lbl.setStyleSheet("color:#C4A882; background:transparent; border:none;")
                dl.setStyleSheet("color:#C4A882; background:transparent; border:none;")

        # Delivered — show popup once
        if current_status == "Delivered" and not self._delivered_shown:
            self._delivered_shown = True
            self._status_timer.stop()
            self.main_title.setText("Order Ready! 🎉")
            self.main_title.setStyleSheet(
                "color:#2A6B3A; background:transparent; border:none;"
            )
            self._show_delivered_popup()

    def _show_delivered_popup(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Order Ready! 🎉")
        dialog.setFixedSize(420, 300)
        dialog.setStyleSheet("""
            QDialog { background:#FFFFFF; }
            QLabel { background:transparent; }
        """)

        lay = QVBoxLayout(dialog)
        lay.setContentsMargins(36, 30, 36, 30)
        lay.setSpacing(12)
        lay.setAlignment(Qt.AlignCenter)

        ic = QLabel("🎉")
        ic.setFont(QFont("Segoe UI Emoji", 52))
        ic.setAlignment(Qt.AlignCenter)
        ic.setStyleSheet("background:transparent;")

        title = QLabel("Your Order is Ready!")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color:#2A6B3A;")

        sub = QLabel(
            "Please collect your order from the counter.\n"
            "Would you like to share your feedback? ☕"
        )
        sub.setFont(QFont("Segoe UI", 11))
        sub.setAlignment(Qt.AlignCenter)
        sub.setWordWrap(True)
        sub.setStyleSheet("color:#9B7A5A;")

        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        skip_btn = QPushButton("  Skip  ")
        skip_btn.setFixedHeight(44)
        skip_btn.setCursor(Qt.PointingHandCursor)
        skip_btn.setFont(QFont("Segoe UI", 11))
        skip_btn.setStyleSheet("""
            QPushButton {
                background:transparent; color:#9B7A5A;
                border:1px solid #E8C99A; border-radius:10px; padding:0 16px;
            }
            QPushButton:hover {
                background:#FFF0DC; color:#8B1A2A; border-color:#8B1A2A;
            }
        """)
        skip_btn.clicked.connect(dialog.reject)

        feedback_btn = QPushButton("⭐  Give Feedback")
        feedback_btn.setFixedHeight(44)
        feedback_btn.setCursor(Qt.PointingHandCursor)
        feedback_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        feedback_btn.setStyleSheet("""
            QPushButton {
                background:#8B1A2A; color:white;
                border:none; border-radius:10px; font-weight:bold; padding:0 20px;
            }
            QPushButton:hover { background:#A01F32; }
        """)
        feedback_btn.clicked.connect(dialog.accept)

        btn_row.addWidget(skip_btn)
        btn_row.addWidget(feedback_btn)

        lay.addWidget(ic)
        lay.addWidget(title)
        lay.addWidget(sub)
        lay.addLayout(btn_row)

        result = dialog.exec_()
        if result == QDialog.Accepted:
            self.go_feedback.emit(self._order_id)
        else:
            self.feedback_btn.setVisible(True)