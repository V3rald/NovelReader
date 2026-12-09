import sys
import os
import threading

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QScrollArea
)

from pdf_reader import PDFReader
from tts import TTSEngine
from text_utils import clean_page_text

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
        self.reader = reader
        self.current_page = 1
        self.setStyleSheet(f"background-color: {DARK_BG};")

        self.layout_ = QVBoxLayout(self)
        self.layout_.setContentsMargins(64, 32, 64, 32)
        self.layout_.setSpacing(8)

        if reader is None:
            return

        self.tts = None
        self.reading = False

        self.read_button = QPushButton("Read")
        self.read_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.read_button.setStyleSheet(f"""
            QPushButton {{
                color: {ACCENT};
                border: 1px solid {ACCENT};
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 14px;
            }}
            QPushButton:hover {{ background-color: #1e2530; }}
        """)
        self.read_button.clicked.connect(self.toggle_reading)
        self.layout_.addWidget(self.read_button, alignment=Qt.AlignmentFlag.AlignCenter)





        self.title_label = QLabel(reader.title)
        self.title_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 30px; font-weight: bold;")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout_.addWidget(self.title_label)

        self.chapter_label = QLabel("")
        self.chapter_label.setStyleSheet(f"color: {ACCENT}; font-size: 15px;")
        self.chapter_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout_.addWidget(self.chapter_label)

        self.layout_.addSpacing(8)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("""
            QScrollArea { border: none; }
            QScrollBar:vertical { width: 0px; }
        """)

        self.text_label = QLabel()
        self.text_label.setStyleSheet(f"color: {TEXT_PRIMARY}; font-size: 20px; background-color: {DARK_BG}; padding-top: 16px; padding-bottom: 16px;")
        self.text_label.setWordWrap(True)
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        self.scroll.setWidget(self.text_label)
        self.layout_.addWidget(self.scroll)

        self.load_page(1)

    def load_page(self, page_number):
        if self.reader is None:
            return
        self.current_page = max(1, min(page_number, self.reader.get_page_count()))
        raw_text = self.reader.get_page_text(self.current_page)
        cleaned_text = clean_page_text(raw_text)
        self.text_label.setText(cleaned_text)
        self.scroll.verticalScrollBar().setValue(0)

        self.current_text = cleaned_text
        self.stop_reading()

        chapter_title = ""
        for ch in reversed(self.reader.chapters):
            if self.current_page >= ch["page"]:
                chapter_title = ch["title"]
                break
        self.chapter_label.setText(chapter_title)

    def next_page(self):
        self.load_page(self.current_page + 1)

    def prev_page(self):
        self.load_page(self.current_page - 1)

    def toggle_reading(self):
        if self.reading:
            self.stop_reading()
        else:
            self.start_reading()

    def start_reading(self):
        self.reading = True
        self.read_button.setText("Stop")
        threading.Thread(target=self._read_worker, args=(self.current_text,), daemon=True).start()

    def _read_worker(self, text):
        if self.tts is None:
            self.tts = TTSEngine()
        self.tts.speak(text)

    def stop_reading(self):
        self.reading = False
        if self.tts:
            self.tts.stop()
        if hasattr(self, "read_button"):
            self.read_button.setText("Read")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NovelReader")
        self.resize(1280, 760)
        self.setStyleSheet(f"background-color: {SIDEBAR_BG};")

        novels = [f for f in os.listdir("novels") if f.endswith(".pdf")]
        self.reader = PDFReader(f"novels/{novels[0]}") if novels else None

        central = QWidget()
        self.setCentralWidget(central)

        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(Sidebar())

        self.content_area = ContentArea(self.reader)
        layout.addWidget(self.content_area)

    def keyPressEvent(self, event):
        key = event.key()
        scroll_bar = self.content_area.scroll.verticalScrollBar()

        if key == Qt.Key.Key_Down:
            scroll_bar.setValue(scroll_bar.value() + 40)
        elif key == Qt.Key.Key_Up:
            scroll_bar.setValue(scroll_bar.value() - 40)
        elif key == Qt.Key.Key_Right:
            self.content_area.next_page()
        elif key == Qt.Key.Key_Left:
            self.content_area.prev_page()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("NovelReader")

    window = MainWindow()
    window.show()

    window.setFocus()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()