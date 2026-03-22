import sys
import os
import pygame
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QIcon

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.gui import MainWindow, apply_dark_palette

def main():
    pygame.mixer.init()
    app = QApplication(sys.argv)
    apply_dark_palette(app)

    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS if hasattr(sys, '_MEIPASS') else os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.dirname(__file__))
    icon_path = os.path.join(base_path, "icon.ico")
    if os.path.exists(icon_path):
        icon = QIcon(icon_path)
        app.setWindowIcon(icon)

    window = MainWindow()
    if os.path.exists(icon_path):
        window.setWindowIcon(icon)
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()