from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
                             QHeaderView, QAbstractItemView, QPushButton, QHBoxLayout,
                             QSizePolicy)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QColor, QBrush, QFont, QCursor
import time

class TimersWidget(QWidget):
    def __init__(self, timer_manager, initial_pos=(20, 20), on_position_changed=None, on_sync=None):
        super().__init__()
        self.timer_manager = timer_manager
        self.on_position_changed = on_position_changed
        self.on_sync = on_sync
        self.setWindowTitle("Timers")
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, False)
        self.setStyleSheet("background-color: rgba(0, 0, 0, 200); color: white; border-radius: 5px;")
        self.setFixedSize(360, 180)
        self.move(*initial_pos)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(2)

        self.title_bar = QWidget()
        self.title_bar.setFixedHeight(26)
        self.title_bar.setCursor(QCursor(Qt.OpenHandCursor))

        title_layout = QHBoxLayout(self.title_bar)
        title_layout.setContentsMargins(4, 2, 4, 2)
        title_layout.setSpacing(4)

        self.sync_btn = QPushButton("🔄 Синхр.")
        self.sync_btn.setFixedHeight(20)
        self.sync_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(58,110,165,150);
                border-radius: 3px;
                padding: 2px 6px;
                font-size: 8pt;
            }
            QPushButton:hover {
                background-color: rgba(58,110,165,220);
            }
        """)
        self.sync_btn.clicked.connect(self.sync_with_dialog)

        self.btn_00 = QPushButton("00:00")
        self.btn_00.setFixedHeight(20)
        self.btn_00.setStyleSheet("background-color: rgba(58,110,165,150); border-radius: 3px; padding: 2px 4px; font-size: 8pt;")
        self.btn_00.clicked.connect(lambda: self.on_sync(0))

        self.btn_01 = QPushButton("01:00")
        self.btn_01.setFixedHeight(20)
        self.btn_01.setStyleSheet("background-color: rgba(58,110,165,150); border-radius: 3px; padding: 2px 4px; font-size: 8pt;")
        self.btn_01.clicked.connect(lambda: self.on_sync(60))

        self.btn_02 = QPushButton("02:00")
        self.btn_02.setFixedHeight(20)
        self.btn_02.setStyleSheet("background-color: rgba(58,110,165,150); border-radius: 3px; padding: 2px 4px; font-size: 8pt;")
        self.btn_02.clicked.connect(lambda: self.on_sync(120))

        self.drag_handle = QWidget()
        self.drag_handle.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.drag_handle.setCursor(QCursor(Qt.OpenHandCursor))

        self.close_btn = QPushButton("✕")
        self.close_btn.setFixedSize(16, 16)
        self.close_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255,0,0,100);
                border-radius: 8px;
                color: white;
                font-size: 10pt;
                padding: 0;
            }
            QPushButton:hover {
                background-color: rgba(255,0,0,200);
            }
        """)
        self.close_btn.clicked.connect(self.close)

        title_layout.addWidget(self.sync_btn)
        title_layout.addWidget(self.btn_00)
        title_layout.addWidget(self.btn_01)
        title_layout.addWidget(self.btn_02)
        title_layout.addWidget(self.drag_handle, 1)
        title_layout.addWidget(self.close_btn)

        layout.addWidget(self.title_bar)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Событие", "Линия", "Осталось"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.NoSelection)
        self.table.setFocusPolicy(Qt.NoFocus)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: transparent;
                color: white;
                gridline-color: rgba(255,255,255,30);
                font-size: 10pt;
            }
            QHeaderView::section {
                background-color: rgba(0,0,0,150);
                color: white;
                padding: 1px;
                border: none;
                font-size: 8pt;
            }
            QTableWidget::item {
                padding: 2px;
            }
        """)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_table)
        self.update_timer.start(500)
        self.update_table()

        self.drag_active = False

        self.drag_handle.mousePressEvent = self.start_drag
        self.drag_handle.mouseMoveEvent = self.do_drag
        self.drag_handle.mouseReleaseEvent = self.stop_drag
        self.title_bar.mousePressEvent = self.start_drag
        self.title_bar.mouseMoveEvent = self.do_drag
        self.title_bar.mouseReleaseEvent = self.stop_drag

    def start_drag(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_active = True
            self.drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def do_drag(self, event):
        if self.drag_active:
            self.move(event.globalPos() - self.drag_pos)
            event.accept()

    def stop_drag(self, event):
        if event.button() == Qt.LeftButton and self.drag_active:
            self.drag_active = False
            if self.on_position_changed:
                self.on_position_changed((self.x(), self.y()))
            event.accept()

    def format_time(self, seconds):
        if seconds < 0:
            return "00:00"
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins:02d}:{secs:02d}"

    def update_table(self):
        events = []
        now = time.time()
        for rem in self.timer_manager.reminders:
            if not rem.enabled or rem.next_event_time is None:
                continue
            seconds = rem.next_event_time - now
            if seconds < 0:
                seconds = 0
            events.append((rem, seconds))

        events.sort(key=lambda x: x[1])

        self.table.setRowCount(len(events))
        for i, (rem, seconds) in enumerate(events):
            item_name = QTableWidgetItem(rem.name)
            item_name.setForeground(QBrush(QColor("white")))
            line_str = rem.line if rem.line != "any" else ""
            side_str = rem.side if rem.side != "any" else ""
            line_side = f"{line_str} {side_str}".strip() or "—"
            item_line = QTableWidgetItem(line_side)
            item_line.setForeground(QBrush(QColor("lightgray")))
            time_str = self.format_time(seconds)
            item_time = QTableWidgetItem(time_str)
            if 0 < seconds < 10:
                font = QFont()
                font.setBold(True)
                item_time.setFont(font)
                item_time.setForeground(QBrush(QColor("red")))
            elif seconds == 0:
                item_time.setForeground(QBrush(QColor("green")))
            else:
                item_time.setForeground(QBrush(QColor("white")))
            self.table.setItem(i, 0, item_name)
            self.table.setItem(i, 1, item_line)
            self.table.setItem(i, 2, item_time)

        self.table.resizeRowsToContents()

    def sync_with_dialog(self):
        if self.on_sync:
            self.on_sync()

    def on_sync(self, seconds=None):
        if self.on_sync:
            self.on_sync(seconds)

    def closeEvent(self, event):
        self.update_timer.stop()
        event.accept()