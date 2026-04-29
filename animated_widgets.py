from PyQt5.QtWidgets import QWidget, QFrame, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt, QPropertyAnimation, QRect, pyqtProperty, QEasingCurve, QTimer
from PyQt5.QtGui import QPainter, QColor, QPen, QFont, QConicalGradient, QBrush

class AnimatedTaskCard(QFrame):
    """A premium task card with glassmorphism-like hover and shadow effects."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("taskCard")
        self.setFrameShape(QFrame.StyledPanel)
        self._is_dark = True
        self._bg_color = QColor("#1e293b")
        self._border_color = QColor("rgba(255, 255, 255, 0.05)")
        
        self.anim = QPropertyAnimation(self, b"backgroundColor")
        self.anim.setDuration(400)
        self.anim.setEasingCurve(QEasingCurve.OutExpo)

    def set_dark(self, is_dark: bool):
        self._is_dark = is_dark
        if is_dark:
            self._bg_color = QColor("#1e293b")
            self._border_color = QColor("rgba(255, 255, 255, 0.05)")
        else:
            self._bg_color = QColor("#FFFFFF")
            self._border_color = QColor("#E2E8F0")
        self.update_style()

    @pyqtProperty(QColor)
    def backgroundColor(self):
        return self._bg_color

    @backgroundColor.setter
    def backgroundColor(self, color):
        self._bg_color = color
        self.update_style()

    def update_style(self, hover=False):
        accent = "#8b5cf6" if hover else "rgba(255, 255, 255, 0.15)"
        if not self._is_dark:
            accent = "#6366f1" if hover else "#E2E8F0"
            
        bg = self._bg_color.name()
        if self._is_dark:
            # More opaque background for better visibility
            bg = f"rgba({self._bg_color.red()}, {self._bg_color.green()}, {self._bg_color.blue()}, 0.8)"
            
        self.setStyleSheet(f"""
            QFrame#taskCard {{
                background-color: {bg};
                border: 2px solid {accent};
                border-radius: 16px;
                margin: 4px;
            }}
        """)

    def enterEvent(self, event):
        self.anim.stop()
        self.anim.setStartValue(self._bg_color)
        target = QColor("#334155") if self._is_dark else QColor("#F8FAFC")
        self.anim.setEndValue(target) 
        self.anim.start()
        self.update_style(hover=True)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.anim.stop()
        self.anim.setStartValue(self._bg_color)
        target = QColor("#1e293b") if self._is_dark else QColor("#FFFFFF")
        self.anim.setEndValue(target)
        self.anim.start()
        self.update_style(hover=False)
        super().leaveEvent(event)


class AnimatedCircularProgress(QWidget):
    """A highly interactive circular progress bar for real-time targets."""
    def __init__(self, parent=None, size=150):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self._value = 0
        self._target_value = 0
        self.max_value = 100
        self.anim = QPropertyAnimation(self, b"progressValue")
        self.anim.setDuration(800)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)

    @pyqtProperty(float)
    def progressValue(self):
        return self._value

    @progressValue.setter
    def progressValue(self, val):
        self._value = val
        self.update()

    def set_value(self, val, max_val=None):
        if max_val is not None:
            self.max_value = max_val if max_val > 0 else 1
        self._target_value = min(max(val, 0), self.max_value)
        self.anim.stop()
        self.anim.setStartValue(self._value)
        self.anim.setEndValue(self._target_value)
        self.anim.start()

    def paintEvent(self, event):
        width = self.width()
        height = self.height()
        margin = 15
        
        # Calculate angle
        progress_ratio = self._value / self.max_value if self.max_value > 0 else 0
        angle = int(progress_ratio * 360)
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Background Track
        pen = QPen()
        pen.setWidth(12)
        pen.setColor(QColor(40, 40, 40))
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        painter.drawArc(margin, margin, width - margin*2, height - margin*2, 0, 360 * 16)
        
        # Progress Arc
        if angle > 0:
            if progress_ratio >= 1.0:
                color = QColor("#2ecc71") # Green if target met
            else:
                color = QColor("#5e7ce0") # Blue otherwise
                
            pen.setColor(color)
            painter.setPen(pen)
            # drawArc takes (x, y, w, h, startAngle, spanAngle). 
            # 90 * 16 makes it start at the top
            painter.drawArc(margin, margin, width - margin*2, height - margin*2, 90 * 16, -angle * 16)
            
        # Draw Text
        painter.setPen(Qt.NoPen)
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QColor(255, 255, 255))
        font = QFont("Arial", 16, QFont.Bold)
        painter.setFont(font)
        
        text = f"{int(self._value)}/{self.max_value}"
        painter.drawText(self.rect(), Qt.AlignCenter, text)
        
        # Small subtitle
        font.setPointSize(8)
        font.setBold(False)
        painter.setFont(font)
        subtitle_rect = QRect(0, height//2 + 10, width, 30)
        painter.setPen(QColor(150, 150, 150))
        painter.drawText(subtitle_rect, Qt.AlignCenter, "Completed")
        
        painter.end()
