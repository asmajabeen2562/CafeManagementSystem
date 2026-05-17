from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QTextEdit, QMessageBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
import database

class CustomerFeedbackPage(QWidget):
    done = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._order_id = None
        self._rating = 0
        self._build()

    def set_order(self, order_id):
        self._order_id = order_id
        self._rating = 0
        self._update_stars(0)
        self.comment_box.clear()

    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("background:#FDF6E8;")

        card = QFrame()
        card.setFixedWidth(560)
        card.setStyleSheet("""
            QFrame {
                background:#FFFFFF;
                border:1px solid #E8C99A;
                border-radius:24px;
            }
        """)
        c_lay = QVBoxLayout(card)
        c_lay.setContentsMargins(48, 40, 48, 40)
        c_lay.setSpacing(18)
        c_lay.setAlignment(Qt.AlignCenter)

        icon = QLabel("⭐")
        icon.setFont(QFont("Segoe UI Emoji", 48))
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("background:transparent; border:none;")

        title = QLabel("How was your experience?")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color:#2C0D14; background:transparent; border:none;")

        sub = QLabel("Your feedback helps us serve you better!")
        sub.setFont(QFont("Segoe UI", 11))
        sub.setAlignment(Qt.AlignCenter)
        sub.setStyleSheet("color:#9B7A5A; background:transparent; border:none;")

        # Stars
        star_frame = QFrame()
        star_frame.setStyleSheet("background:transparent; border:none;")
        star_lay = QHBoxLayout(star_frame)
        star_lay.setAlignment(Qt.AlignCenter)
        star_lay.setSpacing(10)
        self.star_btns = []
        for i in range(1, 6):
            btn = QPushButton("☆")
            btn.setFixedSize(52, 52)
            btn.setFont(QFont("Segoe UI Emoji", 26))
            btn.setCursor(Qt.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton {
                    background:transparent; border:none;
                    color:#E8C99A; font-size:28px;
                }
                QPushButton:hover { color:#C4971A; }
            """)
            btn.clicked.connect(lambda _, r=i: self._set_rating(r))
            star_lay.addWidget(btn)
            self.star_btns.append(btn)

        self.rating_lbl = QLabel("Tap a star to rate")
        self.rating_lbl.setFont(QFont("Segoe UI", 11))
        self.rating_lbl.setAlignment(Qt.AlignCenter)
        self.rating_lbl.setStyleSheet("color:#C4A882; background:transparent; border:none;")

        # Comment
        comment_lbl = QLabel("Leave a comment (optional)")
        comment_lbl.setFont(QFont("Segoe UI", 11, QFont.Medium))
        comment_lbl.setStyleSheet("color:#9B7A5A; background:transparent; border:none;")

        self.comment_box = QTextEdit()
        self.comment_box.setPlaceholderText("Tell us what you loved or how we can improve...")
        self.comment_box.setFixedHeight(100)
        self.comment_box.setFont(QFont("Segoe UI", 12))
        self.comment_box.setStyleSheet("""
            QTextEdit {
                background:#FFFAF0; border:1px solid #E8C99A;
                border-radius:10px; color:#2C0D14; padding:10px;
            }
            QTextEdit:focus { border:2px solid #8B1A2A; }
        """)

        # Buttons
        btn_row = QHBoxLayout()
        skip_btn = QPushButton("Skip")
        skip_btn.setFixedHeight(44)
        skip_btn.setCursor(Qt.PointingHandCursor)
        skip_btn.setFont(QFont("Segoe UI", 11))
        skip_btn.setStyleSheet("""
            QPushButton {
                background:transparent; color:#9B7A5A;
                border:1px solid #E8C99A; border-radius:10px;
            }
            QPushButton:hover { background:#FFF0DC; color:#8B1A2A; border-color:#8B1A2A; }
        """)
        skip_btn.clicked.connect(self.done.emit)

        submit_btn = QPushButton("Submit Feedback ✓")
        submit_btn.setFixedHeight(44)
        submit_btn.setCursor(Qt.PointingHandCursor)
        submit_btn.setFont(QFont("Segoe UI", 12, QFont.Bold))
        submit_btn.setStyleSheet("""
            QPushButton {
                background:#8B1A2A; color:white;
                border:none; border-radius:10px; font-weight:bold;
            }
            QPushButton:hover { background:#A01F32; }
        """)
        submit_btn.clicked.connect(self._submit)

        btn_row.addWidget(skip_btn, 1)
        btn_row.addWidget(submit_btn, 2)

        c_lay.addWidget(icon)
        c_lay.addWidget(title)
        c_lay.addWidget(sub)
        c_lay.addWidget(star_frame)
        c_lay.addWidget(self.rating_lbl)
        c_lay.addWidget(comment_lbl)
        c_lay.addWidget(self.comment_box)
        c_lay.addLayout(btn_row)

        root.addWidget(card, 0, Qt.AlignCenter)

    def _set_rating(self, rating):
        self._rating = rating
        self._update_stars(rating)
        labels = {1:"😞 Poor", 2:"😐 Fair", 3:"🙂 Good", 4:"😊 Great", 5:"🤩 Excellent!"}
        self.rating_lbl.setText(labels.get(rating, ""))
        self.rating_lbl.setStyleSheet("color:#C4971A; background:transparent; border:none; font-weight:bold;")

    def _update_stars(self, rating):
        for i, btn in enumerate(self.star_btns):
            if i < rating:
                btn.setText("★")
                btn.setStyleSheet("""
                    QPushButton { background:transparent; border:none; color:#C4971A; font-size:28px; }
                """)
            else:
                btn.setText("☆")
                btn.setStyleSheet("""
                    QPushButton { background:transparent; border:none; color:#E8C99A; font-size:28px; }
                    QPushButton:hover { color:#C4971A; }
                """)

    def _submit(self):
        if self._rating == 0:
            QMessageBox.warning(self, "Rating", "Please select a star rating!")
            return
        comment = self.comment_box.toPlainText().strip()
        database.save_feedback(self._order_id, self._rating, comment)
        QMessageBox.information(self, "Thank You! ⭐",
            f"Thank you for your {self._rating}-star rating!\nWe appreciate your feedback! ☕")
        self.done.emit()