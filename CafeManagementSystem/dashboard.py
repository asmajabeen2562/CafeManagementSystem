from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QFrame, QStackedWidget, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QPainter, QLinearGradient, QColor

from styles import COLORS, STYLESHEET
from dashboard_page import DashboardPage
from menu_page import MenuPage
from billing_page import BillingPage
from orders_page import OrdersPage
from feedback_page import FeedbackPage


class SidebarButton(QPushButton):
    def __init__(self, icon_text, label, parent=None):
        super().__init__(parent)
        self.icon_text = icon_text
        self.label_text = label
        self.setCheckable(True)
        self.setFixedHeight(52)
        self.setCursor(Qt.PointingHandCursor)
        self._build_content()

    def _build_content(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(14)

        icon_lbl = QLabel(self.icon_text)
        icon_lbl.setFont(QFont("Segoe UI Emoji", 16))
        icon_lbl.setFixedWidth(26)
        icon_lbl.setStyleSheet("color: inherit; background: transparent;")
        icon_lbl.setAttribute(Qt.WA_TransparentForMouseEvents)

        text_lbl = QLabel(self.label_text)
        text_lbl.setFont(QFont("Segoe UI", 12, QFont.Medium))
        text_lbl.setStyleSheet("background: transparent;")
        text_lbl.setAttribute(Qt.WA_TransparentForMouseEvents)
        text_lbl.setObjectName("sidebar_btn_text")

        layout.addWidget(icon_lbl)
        layout.addWidget(text_lbl)
        layout.addStretch()


class Sidebar(QFrame):
    page_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(240)
        self.setObjectName("sidebar")
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Logo
        logo_frame = QFrame()
        logo_frame.setObjectName("logo_frame")
        logo_frame.setFixedHeight(88)
        logo_layout = QHBoxLayout(logo_frame)
        logo_layout.setContentsMargins(20, 0, 20, 0)

        logo_icon = QLabel("☕")
        logo_icon.setFont(QFont("Segoe UI Emoji", 24))
        logo_icon.setStyleSheet("background: transparent;")

        logo_text_col = QVBoxLayout()
        logo_text_col.setSpacing(2)
        logo_name = QLabel("CAFÉ PRO")
        logo_name.setFont(QFont("Segoe UI", 14, QFont.Bold))
        logo_name.setObjectName("logo_name")
        logo_sub = QLabel("Management System")
        logo_sub.setFont(QFont("Segoe UI", 9))
        logo_sub.setObjectName("logo_sub")
        logo_text_col.addWidget(logo_name)
        logo_text_col.addWidget(logo_sub)

        logo_layout.addWidget(logo_icon)
        logo_layout.addSpacing(10)
        logo_layout.addLayout(logo_text_col)
        logo_layout.addStretch()
        layout.addWidget(logo_frame)

        # Divider
        div = QFrame()
        div.setObjectName("sidebar_divider")
        div.setFixedHeight(1)
        layout.addWidget(div)
        layout.addSpacing(16)

        # Nav label
        nav_lbl = QLabel("NAVIGATION")
        nav_lbl.setFont(QFont("Segoe UI", 9, QFont.Bold))
        nav_lbl.setObjectName("section_label")
        nav_lbl.setContentsMargins(24, 0, 0, 8)
        layout.addWidget(nav_lbl)

        # Nav buttons
        nav_items = [
            ("📊", "Dashboard",    0),
            ("🍽️", "Menu Manager", 1),
            ("🧾", "Billing",      2),
            ("📋", "Orders",       3),
            ("⭐", "Feedback",     4),
        ]
        self.buttons = []
        for icon, label, idx in nav_items:
            btn = SidebarButton(icon, label)
            btn.clicked.connect(lambda checked, i=idx: self._on_click(i))
            layout.addWidget(btn)
            self.buttons.append(btn)

        self.buttons[0].setChecked(True)
        layout.addStretch()

        # Bottom
        div2 = QFrame()
        div2.setObjectName("sidebar_divider")
        div2.setFixedHeight(1)
        layout.addWidget(div2)

        bottom = QLabel("v2.0  •  Cafe Pro")
        bottom.setFont(QFont("Segoe UI", 9))
        bottom.setObjectName("sidebar_bottom")
        bottom.setContentsMargins(24, 12, 0, 16)
        layout.addWidget(bottom)

    def _on_click(self, index):
        for i, btn in enumerate(self.buttons):
            btn.setChecked(i == index)
        self.page_changed.emit(index)


class TopBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("topbar")
        self.setFixedHeight(64)
        self._cust_win = None
        self._build()

    def _build(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(28, 0, 28, 0)
        layout.setSpacing(10)

        self.page_title = QLabel("Dashboard")
        self.page_title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        self.page_title.setObjectName("page_title")
        layout.addWidget(self.page_title)
        layout.addStretch()

        # Clock
        from PyQt5.QtCore import QTimer, QDateTime
        self.time_lbl = QLabel()
        self.time_lbl.setFont(QFont("Segoe UI", 11))
        self.time_lbl.setObjectName("topbar_time")

        def update_time():
            now = QDateTime.currentDateTime()
            self.time_lbl.setText(now.toString("ddd, dd MMM  hh:mm AP"))

        timer = QTimer(self)
        timer.timeout.connect(update_time)
        timer.start(30000)
        update_time()
        layout.addWidget(self.time_lbl)
        layout.addSpacing(16)

        # Customer View shortcut
        self.cust_btn = QPushButton("👤  Customer View")
        self.cust_btn.setFixedHeight(34)
        self.cust_btn.setCursor(Qt.PointingHandCursor)
        self.cust_btn.setFont(QFont("Segoe UI", 10, QFont.Bold))
        self.cust_btn.setStyleSheet("""
            QPushButton {
                background: #8B1A2A; color: white;
                border: none; border-radius: 8px;
                padding: 0 14px; font-weight: bold;
            }
            QPushButton:hover { background: #A01F32; }
        """)
        self.cust_btn.clicked.connect(self._open_customer)
        layout.addWidget(self.cust_btn)
        layout.addSpacing(10)

        # Avatar
        avatar = QLabel("A")
        avatar.setFixedSize(38, 38)
        avatar.setAlignment(Qt.AlignCenter)
        avatar.setObjectName("avatar")
        avatar.setFont(QFont("Segoe UI", 13, QFont.Bold))
        layout.addWidget(avatar)

    def _open_customer(self):
        from customer_window import CustomerWindow
        if self._cust_win and self._cust_win.isVisible():
            self._cust_win.raise_()
            self._cust_win.activateWindow()
            return
        self._cust_win = CustomerWindow()
        self._cust_win.show()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Café Pro — Management System")
        self.setMinimumSize(1200, 720)
        self.resize(1300, 800)
        self.setStyleSheet(STYLESHEET)
        self._build()

    def _build(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.sidebar = Sidebar()
        root.addWidget(self.sidebar)

        main_col = QVBoxLayout()
        main_col.setContentsMargins(0, 0, 0, 0)
        main_col.setSpacing(0)

        self.topbar = TopBar()
        main_col.addWidget(self.topbar)

        self.stack = QStackedWidget()
        self.stack.setObjectName("content_area")

        self.dash_page     = DashboardPage()
        self.menu_page     = MenuPage()
        self.bill_page     = BillingPage()
        self.orders_page   = OrdersPage()
        self.feedback_page = FeedbackPage()

        self.stack.addWidget(self.dash_page)      # 0
        self.stack.addWidget(self.menu_page)      # 1
        self.stack.addWidget(self.bill_page)      # 2
        self.stack.addWidget(self.orders_page)    # 3
        self.stack.addWidget(self.feedback_page)  # 4

        main_col.addWidget(self.stack)
        root.addLayout(main_col)

        self.sidebar.page_changed.connect(self._switch_page)
        self.bill_page.order_placed.connect(self._on_order_placed)

    def _switch_page(self, index):
        self.stack.setCurrentIndex(index)
        titles = ["Dashboard", "Menu Manager", "Billing", "Orders", "Feedback"]
        self.topbar.page_title.setText(titles[index])
        if index == 0:
            self.dash_page.refresh()
        if index == 3:
            self.orders_page.load_orders()
        if index == 4:
            self.feedback_page.load()

    def _on_order_placed(self):
        self.orders_page.load_orders()
        self.dash_page.refresh()