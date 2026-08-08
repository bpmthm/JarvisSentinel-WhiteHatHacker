import sys
import psutil
import os
import random
from PyQt5.QtWidgets import QApplication, QWidget
from PyQt5.QtCore import QTimer, Qt, QPoint, QRect
from PyQt5.QtGui import QPainter, QColor, QPen

# File komunikasi
STATUS_FILE = "/tmp/jarvis_state"

class JarvisHUD(QWidget):
    def __init__(self):
        super().__init__()
        
        # --- KONFIGURASI JENDELA ---
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # POSISI: Pojok Kanan Atas
        self.screen_width = QApplication.desktop().screenGeometry().width()
        self.setGeometry(self.screen_width - 250, 50, 200, 200)
        
        self.angle = 0
        self.cpu_usage = 0
        self.status = "IDLE"
        self.pulse = 0 # Variabel buat efek detak/audio
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_status)
        self.timer.start(50) # Refresh rate (makin kecil makin halus)

    def get_jarvis_status(self):
        try:
            if os.path.exists(STATUS_FILE):
                with open(STATUS_FILE, "r") as f:
                    return f.read().strip()
        except:
            pass
        return "IDLE"

    def update_status(self):
        self.cpu_usage = psutil.cpu_percent()
        self.status = self.get_jarvis_status()
        
        # --- LOGIKA GERAKAN ---
        if self.status == "THINKING":
            # Pas Mikir: Muter kenceng banget stabil
            speed = 30
            self.pulse = 0
        elif self.status == "LISTENING" or self.status == "SPEAKING":
            # Pas Denger/Ngomong: Muter pelan, tapi BERDENYUT (Simulasi Suara)
            speed = 2
            # Bikin angka acak antara 0 sampe 15 buat simulasi volume suara
            self.pulse = random.randint(0, 15)
        else:
            # Idle: Ikutin CPU
            speed = 5 + int(self.cpu_usage / 5)
            self.pulse = 0
            
        self.angle = (self.angle - speed) % 360
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # --- LOGIKA WARNA ---
        if self.status == "LISTENING":
            base_color = QColor(0, 255, 0)     # HIJAU
            text_status = "LISTENING"
            
        elif self.status == "THINKING":
            base_color = QColor(255, 0, 0)     # MERAH
            text_status = "PROCESSING"
            
        elif self.status == "SPEAKING":
            base_color = QColor(0, 200, 255)   # BIRU MUDA (Jarvis Bicara)
            text_status = "SPEAKING"
            
        else:
            base_color = QColor(0, 255, 255)   # CYAN (Idle)
            text_status = f"CPU: {int(self.cpu_usage)}%"

        # --- GAMBAR VISUAL UTAMA ---
        pen = QPen(base_color)
        
        # Ketebalan garis berubah sesuai "Pulse" (Efek Audio)
        # Kalau LISTENING, tebalnya bakal goyang-goyang antara 8 sampe 23
        current_width = 8 + self.pulse
        pen.setWidth(current_width)
        
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        
        # Lingkaran Luar (Arc Reactor)
        # Ukuran lingkaran juga sedikit berdenyut biar dinamis
        size_offset = self.pulse / 2
        rect = QRect(int(20 - size_offset), int(20 - size_offset), int(160 + (size_offset*2)), int(160 + (size_offset*2)))
        
        painter.drawArc(rect, self.angle * 16, 300 * 16)
        
        # --- TEKS TENGAH ---
        painter.setPen(QColor(255, 255, 255))
        font = self.font()
        font.setPointSize(10)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(QRect(0, 0, 200, 200), Qt.AlignCenter, text_status)

        # --- LINGKARAN DALAM (Static) ---
        pen.setWidth(2)
        # Warna transparan dikit
        pen.setColor(QColor(255, 255, 255, 50)) 
        painter.setPen(pen)
        painter.drawEllipse(50, 50, 100, 100)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    hud = JarvisHUD()
    hud.show()
    sys.exit(app.exec_())
