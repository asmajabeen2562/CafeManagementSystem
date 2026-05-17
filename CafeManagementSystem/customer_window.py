from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QLinearGradient, QColor, QPainter

from customer_menu_page import CustomerMenuPage
from customer_cart_page import CustomerCartPage
from customer_confirmation_page import CustomerConfirmationPage
from customer_feedback_page import CustomerFeedbackPage

CUST_STYLE = """
QMainWindow, QWidget {
    background-color: #FDF6E8;
    color: #2C0D14;
    font-family: 'Segoe UI', sans-serif;
}
QScrollBar:vertical {
    background: #FDF6E8; width: 6px; border-radius: 3px;
}
QScrollBar::handle:vertical {
    background: #C4971A; border-radius: 3px; min-height: 20px;
}
QScrollBar::handle:vertical:hover { background: #8B1A2A; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
"""


class CustomerTopBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(70)
        self._build()

    def paintEvent(self, event):
        painter = QPainter(self)
        grad = QLinearGradient(0, 0, self.width(), 0)
        grad.setColorAt(0.0, QColor("#2C0D14"))
        grad.setColorAt(1.0, QColor("#4A1525"))
        painter.fillRect(self.rect(), grad)
        painter.end()

    def _build(self):
        lay = QHBoxLayout(self)
        lay.setContentsMargins(28, 0, 28, 0)
        lay.setSpacing(10)

        # Logo
        icon = QLabel("☕")
        icon.setFont(QFont("Segoe UI Emoji", 24))
        icon.setStyleSheet("background:transparent; color:white;")

        name_col = QVBoxLayout()
        name_col.setSpacing(0)
        name = QLabel("CAFÉ PRO")
        name.setFont(QFont("Segoe UI", 15, QFont.Bold))
        name.setStyleSheet("color:#F5D06A; background:transparent; letter-spacing:2px;")
        sub = QLabel("Order at your table")
        sub.setFont(QFont("Segoe UI", 9))
        sub.setStyleSheet("color:#8B5A65; background:transparent;")
        name_col.addWidget(name)
        name_col.addWidget(sub)

        lay.addWidget(icon)
        lay.addSpacing(10)
        lay.addLayout(name_col)
        lay.addStretch()

        # Cart button
        self.cart_btn = QPushButton("🛒  Cart  ( 0 )")
        self.cart_btn.setFixedHeight(36)
        self.cart_btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.cart_btn.setCursor(Qt.PointingHandCursor)
        self.cart_btn.setStyleSheet("""
            QPushButton {
                background-color: #C4971A; color: white;
                border: none; border-radius: 10px; padding: 0 18px;
            }
            QPushButton:hover { background-color: #D4A820; }
        """)
        lay.addWidget(self.cart_btn)

        # Admin shortcut button
        self.admin_btn = QPushButton("👨‍💼  Admin Panel")
        self.admin_btn.setFixedHeight(36)
        self.admin_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.admin_btn.setCursor(Qt.PointingHandCursor)
        self.admin_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(245,208,106,0.15);
                color: #F5D06A;
                border: 1px solid rgba(245,208,106,0.4);
                border-radius: 8px; padding: 0 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(245,208,106,0.25);
                border-color: #F5D06A;
            }
        """)
        lay.addWidget(self.admin_btn)

    def update_cart_count(self, count):
        self.cart_btn.setText(f"🛒  Cart  ( {count} )")


class CustomerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Café Pro — Customer Kiosk")
        self.setMinimumSize(1100, 700)
        self.resize(1200, 760)
        self.setStyleSheet(CUST_STYLE)
        self.cart = []
        self._admin_win = None
        self._build()

    def _build(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Topbar
        self.topbar = CustomerTopBar()
        self.topbar.cart_btn.clicked.connect(self._go_cart)
        self.topbar.admin_btn.clicked.connect(self._open_admin)
        root.addWidget(self.topbar)

        # Pages stack
        self.stack = QStackedWidget()
        root.addWidget(self.stack)

        self.menu_page    = CustomerMenuPage()
        self.cart_page    = CustomerCartPage()
        self.confirm_page = CustomerConfirmationPage()
        self.feedback_page = CustomerFeedbackPage()

        self.stack.addWidget(self.menu_page)     # 0
        self.stack.addWidget(self.cart_page)     # 1
        self.stack.addWidget(self.confirm_page)  # 2
        self.stack.addWidget(self.feedback_page) # 3

        # Signals
        self.menu_page.go_cart.connect(self._go_cart)
        self.menu_page.cart_updated.connect(self._on_cart_update)
        self.cart_page.go_back.connect(self._go_menu)
        self.cart_page.order_placed.connect(self._on_order_placed)
        self.confirm_page.go_feedback.connect(self._go_feedback)
        self.confirm_page.go_menu.connect(self._go_menu_fresh)
        self.feedback_page.done.connect(self._go_menu_fresh)

    def _go_menu(self):
        self.stack.setCurrentIndex(0)

    def _go_cart(self):
        self.cart_page.load_cart(self.cart)
        self.stack.setCurrentIndex(1)

    def _on_cart_update(self, cart):
        self.cart = cart
        self.topbar.update_cart_count(sum(i["qty"] for i in cart))

    def _on_order_placed(self, order_id, total, table):
        self.confirm_page.show_confirmation(order_id, total, table, self.cart)
        self.cart = []
        self.topbar.update_cart_count(0)
        self.stack.setCurrentIndex(2)

    def _go_feedback(self, order_id):
        self.feedback_page.set_order(order_id)
        self.stack.setCurrentIndex(3)

    def _go_menu_fresh(self):
        self.menu_page.reset()
        self.stack.setCurrentIndex(0)

    def _open_admin(self):
        from dashboard import MainWindow
        if self._admin_win and self._admin_win.isVisible():
            self._admin_win.raise_()
            self._admin_win.activateWindow()
            return
        self._admin_win = MainWindow()
        self._admin_win.show()