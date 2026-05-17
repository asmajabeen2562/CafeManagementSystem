import sys
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QLinearGradient, QColor, QPainter

class LauncherWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Café Pro")
        self.setFixedSize(820, 540)
        self._build()

    def paintEvent(self, event):
        painter = QPainter(self)
        grad = QLinearGradient(0, 0, self.width(), self.height())
        grad.setColorAt(0.0, QColor("#2C0D14"))
        grad.setColorAt(0.5, QColor("#4A1525"))
        grad.setColorAt(1.0, QColor("#2C0D14"))
        painter.fillRect(self.rect(), grad)
        painter.end()

    def _build(self):
        main = QVBoxLayout(self)
        main.setContentsMargins(40, 40, 40, 30)
        main.setSpacing(0)
        main.setAlignment(Qt.AlignCenter)

        # Logo
        icon = QLabel("☕")
        icon.setFont(QFont("Segoe UI Emoji", 54))
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("background:transparent; color:white;")

        title = QLabel("CAFÉ PRO")
        title.setFont(QFont("Segoe UI", 32, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color:#F5D06A; background:transparent; letter-spacing:5px;")

        sub = QLabel("In-Store Order & Management System")
        sub.setFont(QFont("Segoe UI", 11))
        sub.setAlignment(Qt.AlignCenter)
        sub.setStyleSheet("color:#8B5A65; background:transparent;")

        main.addWidget(icon)
        main.addSpacing(6)
        main.addWidget(title)
        main.addSpacing(4)
        main.addWidget(sub)
        main.addSpacing(44)

        # Cards
        cards = QHBoxLayout()
        cards.setSpacing(28)
        cards.setAlignment(Qt.AlignCenter)
        cards.addWidget(self._card("👨‍💼", "Manager Panel",
            "Dashboard  •  Menu Manager\nBilling  •  Feedback Viewer",
            "#C4971A", self._open_admin))
        cards.addWidget(self._card("🖥️", "Customer Kiosk",
            "Browse Menu  •  Place Order\nToken Confirmation  •  Feedback",
            "#8B1A2A", self._open_customer))
        main.addLayout(cards)
        main.addSpacing(32)

        footer = QLabel("Café Pro v2.0  •  University Project  •  Physical In-Store System")
        footer.setFont(QFont("Segoe UI", 9))
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color:#5C2D38; background:transparent;")
        main.addWidget(footer)

    def _card(self, icon, title, desc, color, fn):
        card = QFrame()
        card.setFixedSize(300, 210)
        card.setStyleSheet("""
            QFrame {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(245,208,106,0.25);
                border-radius: 20px;
            }
            QFrame:hover {
                background: rgba(245,208,106,0.1);
                border: 1px solid rgba(245,208,106,0.6);
            }
        """)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(26, 20, 26, 20)
        lay.setSpacing(8)
        lay.setAlignment(Qt.AlignCenter)

        ic = QLabel(icon)
        ic.setFont(QFont("Segoe UI Emoji", 36))
        ic.setAlignment(Qt.AlignCenter)
        ic.setStyleSheet("background:transparent; border:none;")

        tl = QLabel(title)
        tl.setFont(QFont("Segoe UI", 14, QFont.Bold))
        tl.setAlignment(Qt.AlignCenter)
        tl.setStyleSheet("color:#F5D06A; background:transparent; border:none;")

        dl = QLabel(desc)
        dl.setFont(QFont("Segoe UI", 9))
        dl.setAlignment(Qt.AlignCenter)
        dl.setWordWrap(True)
        dl.setStyleSheet("color:#8B5A65; background:transparent; border:none;")

        btn = QPushButton("Enter →")
        btn.setFixedHeight(38)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFont(QFont("Segoe UI", 11, QFont.Bold))
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white; border: none;
                border-radius: 9px; font-weight: bold;
            }}
            QPushButton:hover {{ background-color: {'#D4A820' if color=='#C4971A' else '#A01F32'}; }}
        """)
        btn.clicked.connect(fn)

        lay.addWidget(ic)
        lay.addWidget(tl)
        lay.addWidget(dl)
        lay.addSpacing(4)
        lay.addWidget(btn)
        return card

    def _open_admin(self):
        from dashboard import MainWindow
        self.w = MainWindow()
        self.w.show()
        self.hide()
        self.w.closeEvent = lambda e: (e.accept(), self.show())

    def _open_customer(self):
        from customer_window import CustomerWindow
        self.w = CustomerWindow()
        self.w.show()
        self.hide()
        self.w.closeEvent = lambda e: (e.accept(), self.show())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setAttribute(Qt.AA_EnableHighDpiScaling)
    app.setStyle("Fusion")
    w = LauncherWindow()
    w.show()
    sys.exit(app.exec_())