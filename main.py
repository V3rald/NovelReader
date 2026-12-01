import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6.QtCore import Qt


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("NovelReader")

    window = QMainWindow()
    window.setWindowTitle("NovelReader")
    window.resize(1100, 650)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()