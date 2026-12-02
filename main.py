import sys
import os

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QScrollArea
)

from pdf_reader import PDFReader

DARK_BG = "#0d1117"
SIDEBAR_BG = "#13181f"
ACCENT = "#c9a84c"
TEXT_PRIMARY = "#ffffff"
TEXT_MUTED = "#6b7280"


class Sidebar(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedWidth(200)
        self.setStyleSheet(f"background-color: {SIDEBAR_BG};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 24, 16, 24)
        layout.setSpacing(8)

        logo = QLabel("🎧 NovelReader")
        logo.setStyleSheet(f"color: {ACCENT}; font-size: 16px; font-weight: bold;")
        layout.addWidget(logo)
        layout.addSpacing(24)

        for item in ["▶️ Now Playing", "📚  Library", "🕐  History", "⚙  Settings"]:
            btn = QPushButton(item)
            btn.setStyleSheet(f"""
                QPushButton {{
                    color: {TEXT_MUTED};
                    background: transparent;
                    border: none;
                    text-align: left;
                    padding: 10px 8px;
                    font-size: 13px;
                    border-radius: 6px;
                }}
                QPushButton:hover {{
                    color: {TEXT_PRIMARY};
                    background-color: #1e2530;
                }}
            """)
            layout.addWidget(btn)

        layout.addStretch()


class ContentArea(QWidget):
    def __init__(self, reader: PDFReader):
        super().__init__()
        self.setStyleSheet(f"background-color: {DARK_BG};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(64, 32, 64, 32)
        layout.setSpacing(8)

        if reader is None:
            return

        title = QLabel(reader.title)
        title.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 30px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        chapter = QLabel(reader.chapters[4]["title"] if reader.chapters else "")
        chapter.setStyleSheet(f"color: {ACCENT}; font-size: 15px;")
        chapter.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(chapter)

        layout.addSpacing(8)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none;")

        raw_text = reader.get_page_text(8)
        cleaned_text = "\n".join(line for line in raw_text.splitlines() if line.strip())

        text_label = QLabel(cleaned_text)
        text_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 20px; background-color: {DARK_BG}; padding-top: 16px; padding-bottom: 16px;")
        text_label.setWordWrap(True)
        text_label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        scroll.setWidget(text_label)
        layout.addWidget(scroll)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NovelReader")
        self.resize(1280, 760)
        self.setStyleSheet(f"background-color: {SIDEBAR_BG};")

        novels = [f for f in os.listdir("novels") if f.endswith(".pdf")]
        reader = None
        if novels:
            reader = PDFReader(f"novels/{novels[0]}")

        central = QWidget()
        self.setCentralWidget(central)

        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(Sidebar())
        layout.addWidget(ContentArea(reader))


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("NovelReader")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
