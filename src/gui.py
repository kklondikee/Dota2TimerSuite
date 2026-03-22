import sys
import os
import time
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLabel, QMessageBox, QDialog, QLineEdit,
                             QFormLayout, QDialogButtonBox, QApplication, QShortcut,
                             QScrollArea, QFrame, QFileDialog, QComboBox, QTableWidget,
                             QTableWidgetItem, QHeaderView, QAbstractItemView, QCheckBox,
                             QSizePolicy, QInputDialog, QSpinBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPalette, QColor, QIcon, QKeySequence

from src.reminder import Reminder, set_global_volume
from src.timer_manager import TimerManager
from src.config import load_config, save_config, PROFILES
from src.widget import TimersWidget
from src.updater import UpdateChecker

BUILD_VERSION = "1.0.1"  # <-- версия программы, должна совпадать с тегом на GitHub
AUTHOR = "September | ДаняXXL"
GITHUB_REPO_OWNER = "ваш_логин"
GITHUB_REPO_NAME = "Dota2TimerSuite"  # название репозитория


def apply_dark_palette(app):
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(18, 18, 18))
    palette.setColor(QPalette.WindowText, QColor(240, 240, 240))
    palette.setColor(QPalette.Base, QColor(25, 25, 25))
    palette.setColor(QPalette.AlternateBase, QColor(30, 30, 30))
    palette.setColor(QPalette.ToolTipBase, QColor(30, 30, 30))
    palette.setColor(QPalette.ToolTipText, QColor(240, 240, 240))
    palette.setColor(QPalette.Text, QColor(240, 240, 240))
    palette.setColor(QPalette.Button, QColor(42, 42, 42))
    palette.setColor(QPalette.ButtonText, QColor(240, 240, 240))
    palette.setColor(QPalette.BrightText, QColor(255, 80, 80))
    palette.setColor(QPalette.Highlight, QColor(42, 110, 165))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    app.setPalette(palette)


class SyncDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Синхронизация таймеров")
        self.setModal(True)
        self.resize(300, 150)

        layout = QFormLayout(self)

        self.time_edit = QLineEdit()
        self.time_edit.setPlaceholderText("Например: 02:30")
        layout.addRow("Текущее игровое время (MM:SS):", self.time_edit)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_time_seconds(self):
        text = self.time_edit.text().strip()
        if not text:
            return None
        parts = text.split(':')
        if len(parts) == 2:
            try:
                mins = int(parts[0])
                secs = int(parts[1])
                return mins * 60 + secs
            except:
                return None
        return None


class InstructionsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добро пожаловать в Dota 2 Timer Suite")
        self.setModal(True)
        self.resize(540, 500)
        self.setStyleSheet("background-color: #121212; color: #e0e0e0;")

        layout = QVBoxLayout(self)

        text = QLabel("""
        <h2 style="color:#3a6ea5;">Dota 2 Timer Suite</h2>
        <p style="font-size:12pt;">Профессиональный таймер для саппортов</p>
        <hr>
        <ul style="font-size:11pt;">
        <li><b>Выбор профиля:</b> нажмите кнопку с вашей позицией и линией – таймеры активируются.</li>
        <li><b>Предупреждения:</b> звук стака звучит за 5 секунд до события, отвода – за 3 секунды, руны – за 10 секунд.</li>
        <li><b>Настройка звуков:</b> нажмите кнопку "Настройки" в главном меню, выберите напоминание и укажите свой звук.</li>
        <li><b>Синхронизация:</b> на виджете есть кнопки «00:00», «01:00», «02:00» и «Синхр.» – нажмите на время, которое показывает табло в игре.</li>
        <li><b>Виджет:</b> показывает обратный отсчёт до ближайших событий. Перемещение: тяните за свободную область в заголовке.</li>
        <li><b>Горячая клавиша:</b> Ctrl+Shift+T – показать/скрыть виджет.</li>
        <li><b>Секрет:</b> дважды кликни по надписи внизу справа 😉</li>
        <li><b>Сборка:</b> 2026.03.23 | Автор: September | ДаняXXL</li>
        </ul>
        <p style="font-size:10pt; color:#aaa;">Если не хотите видеть это окно в следующий раз, поставьте галочку ниже.</p>
        """)
        text.setWordWrap(True)
        text.setTextFormat(Qt.RichText)
        layout.addWidget(text)

        self.cb_dont_show = QCheckBox("Понял, больше не показывать")
        layout.addWidget(self.cb_dont_show)

        btn_box = QDialogButtonBox(QDialogButtonBox.Ok)
        btn_box.accepted.connect(self.accept)
        layout.addWidget(btn_box)

    def dont_show(self):
        return self.cb_dont_show.isChecked()


class ReminderEditDialog(QDialog):
    """Диалог для добавления/редактирования напоминания"""
    def __init__(self, parent, reminder=None):
        super().__init__(parent)
        self.reminder = reminder
        self.setWindowTitle("Напоминание" if not reminder else "Редактировать")
        self.setModal(True)
        self.resize(450, 400)

        layout = QFormLayout(self)

        self.name_edit = QLineEdit()
        if reminder:
            self.name_edit.setText(reminder.name)
        layout.addRow("Название:", self.name_edit)

        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(1, 3600)
        self.interval_spin.setSuffix(" сек")
        if reminder:
            self.interval_spin.setValue(reminder.interval)
        else:
            self.interval_spin.setValue(60)
        layout.addRow("Интервал:", self.interval_spin)

        self.offset_spin = QSpinBox()
        self.offset_spin.setRange(0, 3600)
        self.offset_spin.setSuffix(" сек")
        if reminder:
            self.offset_spin.setValue(reminder.offset)
        else:
            self.offset_spin.setValue(0)
        layout.addRow("Смещение (первая задержка):", self.offset_spin)

        self.advance_spin = QSpinBox()
        self.advance_spin.setRange(0, 60)
        self.advance_spin.setSuffix(" сек")
        if reminder:
            self.advance_spin.setValue(reminder.advance_notice)
        else:
            self.advance_spin.setValue(5)
        layout.addRow("Предупреждение за (сек):", self.advance_spin)

        self.line_combo = QComboBox()
        self.line_combo.addItems(["любая", "верх", "центр", "низ"])
        if reminder:
            line_map = {"any": "любая", "верх": "верх", "центр": "центр", "низ": "низ"}
            self.line_combo.setCurrentText(line_map.get(reminder.line, "любая"))
        layout.addRow("Линия:", self.line_combo)

        self.side_combo = QComboBox()
        self.side_combo.addItems(["любая", "Radiant", "Dire"])
        if reminder:
            side_map = {"any": "любая", "Radiant": "Radiant", "Dire": "Dire"}
            self.side_combo.setCurrentText(side_map.get(reminder.side, "любая"))
        layout.addRow("Сторона:", self.side_combo)

        self.min_start_spin = QSpinBox()
        self.min_start_spin.setRange(0, 10)
        self.min_start_spin.setSuffix(" минута")
        if reminder:
            self.min_start_spin.setValue(reminder.min_start)
        else:
            self.min_start_spin.setValue(0)
        layout.addRow("Начинать с минуты:", self.min_start_spin)

        self.sound_path_edit = QLineEdit()
        if reminder and reminder.sound_path:
            self.sound_path_edit.setText(reminder.sound_path)
        self.browse_btn = QPushButton("Обзор...")
        self.browse_btn.clicked.connect(self.browse_sound)
        sound_layout = QHBoxLayout()
        sound_layout.addWidget(self.sound_path_edit)
        sound_layout.addWidget(self.browse_btn)
        layout.addRow("Звуковой файл:", sound_layout)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def browse_sound(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите звуковой файл", "",
            "Звуковые файлы (*.wav *.mp3 *.ogg);;Все файлы (*.*)"
        )
        if file_path:
            self.sound_path_edit.setText(file_path)

    def get_reminder(self):
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка", "Название не может быть пустым")
            return None

        interval = self.interval_spin.value()
        offset = self.offset_spin.value()
        advance = self.advance_spin.value()
        min_start = self.min_start_spin.value()

        line_text = self.line_combo.currentText()
        line_map = {"любая": "any", "верх": "верх", "центр": "центр", "низ": "низ"}
        line = line_map[line_text]

        side_text = self.side_combo.currentText()
        side_map = {"любая": "any", "Radiant": "Radiant", "Dire": "Dire"}
        side = side_map[side_text]

        sound_path = self.sound_path_edit.text().strip()
        enabled = True
        if self.reminder:
            enabled = self.reminder.enabled

        return Reminder(name, interval, offset, sound_path, line, side, enabled, advance, min_start)


class SettingsDialog(QDialog):
    def __init__(self, parent, profiles, timer_manager):
        super().__init__(parent)
        self.setWindowTitle("Настройки напоминаний")
        self.setModal(True)
        self.resize(1000, 700)
        self.profiles = profiles
        self.timer_manager = timer_manager
        self.setup_ui()
        self.apply_styles()

    def apply_styles(self):
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(18, 18, 18))
        palette.setColor(QPalette.Base, QColor(30, 30, 30))
        palette.setColor(QPalette.AlternateBase, QColor(35, 35, 35))
        palette.setColor(QPalette.Text, QColor(240, 240, 240))
        palette.setColor(QPalette.Button, QColor(42, 42, 42))
        palette.setColor(QPalette.ButtonText, QColor(240, 240, 240))
        palette.setColor(QPalette.Highlight, QColor(42, 110, 165))
        palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
        self.setPalette(palette)

        self.setStyleSheet("""
            QDialog { background-color: #121212; }
            QTableWidget {
                background-color: #1e1e1e;
                alternate-background-color: #262626;
                gridline-color: #2e2e2e;
                selection-background-color: #3a6ea5;
                color: #e0e0e0;
            }
            QTableWidget::item { background-color: #1e1e1e; color: #e0e0e0; }
            QTableWidget::item:selected { background-color: #3a6ea5; color: white; }
            QHeaderView::section {
                background-color: #2a2a2a; color: #cccccc; padding: 6px; border: none; font-weight: bold;
            }
            QTableCornerButton::section { background-color: #2a2a2a; border: none; }
            QPushButton {
                background-color: #2a2a2a; border: none; border-radius: 6px; padding: 6px 12px; color: #e0e0e0;
            }
            QPushButton:hover { background-color: #3a6ea5; color: white; }
            QComboBox {
                background-color: #2a2a2a; border: 1px solid #3a3a3a; border-radius: 4px; padding: 4px; color: #e0e0e0;
            }
            QComboBox::drop-down { border: none; }
            QComboBox QAbstractItemView {
                background-color: #2a2a2a; selection-background-color: #3a6ea5; color: #e0e0e0;
            }
            QLabel { color: #e0e0e0; }
        """)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # выбор профиля
        profile_layout = QHBoxLayout()
        profile_layout.addWidget(QLabel("Профиль:"))
        self.profile_combo = QComboBox()
        self.profile_combo.addItems([p["name"] for p in self.profiles.values()])
        self.profile_combo.currentIndexChanged.connect(self.load_profile)
        profile_layout.addWidget(self.profile_combo)
        profile_layout.addStretch()
        layout.addLayout(profile_layout)

        # таблица
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Название", "Интервал", "Смещение", "Advance", "Линия", "Сторона", "Вкл"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        # панель кнопок управления таблицей
        btn_table_layout = QHBoxLayout()
        self.btn_add = QPushButton("➕ Добавить")
        self.btn_add.clicked.connect(self.add_reminder)
        self.btn_edit = QPushButton("✏️ Редактировать")
        self.btn_edit.clicked.connect(self.edit_reminder)
        self.btn_remove = QPushButton("🗑️ Удалить")
        self.btn_remove.clicked.connect(self.remove_reminder)
        btn_table_layout.addWidget(self.btn_add)
        btn_table_layout.addWidget(self.btn_edit)
        btn_table_layout.addWidget(self.btn_remove)
        btn_table_layout.addStretch()
        layout.addLayout(btn_table_layout)

        # кнопки звука и сохранения
        btn_layout = QHBoxLayout()
        self.btn_change_sound = QPushButton("Изменить звук")
        self.btn_change_sound.clicked.connect(self.change_sound)
        self.btn_toggle = QPushButton("Вкл/Выкл")
        self.btn_toggle.clicked.connect(self.toggle_enabled)
        self.btn_save = QPushButton("Сохранить")
        self.btn_save.clicked.connect(self.save)
        self.btn_close = QPushButton("Закрыть")
        self.btn_close.clicked.connect(self.close)

        btn_layout.addWidget(self.btn_change_sound)
        btn_layout.addWidget(self.btn_toggle)
        btn_layout.addWidget(self.btn_save)
        btn_layout.addWidget(self.btn_close)
        layout.addLayout(btn_layout)

        self.load_profile(0)

    def load_profile(self, index):
        profile_key = list(self.profiles.keys())[index]
        self.current_profile_key = profile_key
        self.current_reminders = self.profiles[profile_key]["reminders"]
        self.refresh_table()

    def refresh_table(self):
        self.table.setRowCount(len(self.current_reminders))
        for i, rem in enumerate(self.current_reminders):
            self.table.setItem(i, 0, QTableWidgetItem(rem.name))
            self.table.setItem(i, 1, QTableWidgetItem(str(rem.interval)))
            self.table.setItem(i, 2, QTableWidgetItem(str(rem.offset)))
            self.table.setItem(i, 3, QTableWidgetItem(str(rem.advance_notice)))
            self.table.setItem(i, 4, QTableWidgetItem(rem.line))
            self.table.setItem(i, 5, QTableWidgetItem(rem.side))
            self.table.setItem(i, 6, QTableWidgetItem("✔" if rem.enabled else "✘"))

    def add_reminder(self):
        dialog = ReminderEditDialog(self, None)
        if dialog.exec_() == QDialog.Accepted:
            new_rem = dialog.get_reminder()
            if new_rem:
                self.current_reminders.append(new_rem)
                self.refresh_table()

    def edit_reminder(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Информация", "Выберите напоминание для редактирования")
            return
        rem = self.current_reminders[row]
        dialog = ReminderEditDialog(self, rem)
        if dialog.exec_() == QDialog.Accepted:
            new_rem = dialog.get_reminder()
            if new_rem:
                self.current_reminders[row] = new_rem
                self.refresh_table()

    def remove_reminder(self):
        row = self.table.currentRow()
        if row < 0:
            return
        self.current_reminders.pop(row)
        self.refresh_table()

    def change_sound(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Информация", "Выберите напоминание")
            return
        rem = self.current_reminders[row]
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите звуковой файл", "",
            "Звуковые файлы (*.wav *.mp3 *.ogg);;Все файлы (*.*)"
        )
        if file_path:
            rem.sound_path = file_path
            self.refresh_table()

    def toggle_enabled(self):
        row = self.table.currentRow()
        if row < 0:
            return
        rem = self.current_reminders[row]
        rem.set_enabled(not rem.enabled)
        self.refresh_table()

    def save(self):
        QMessageBox.information(self, "Сохранено", "Настройки сохранены")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dota 2 Timer Suite")
        self.setMinimumSize(800, 500)
        self.setWindowIcon(QIcon("icon.ico") if os.path.exists("icon.ico") else QIcon())

        self.profiles, self.current_volume, self.show_instructions, self.widget_pos = load_config()
        set_global_volume(self.current_volume)

        self.timer_manager = TimerManager()
        self.current_active_profile = None
        self.widget = None

        self.setup_ui()
        self.apply_stylesheet()

        self.shortcut_widget = QShortcut(QKeySequence("Ctrl+Shift+T"), self)
        self.shortcut_widget.activated.connect(self.toggle_widget)

        if self.show_instructions:
            self.show_instructions_dialog()

        # Проверка обновлений (асинхронная)
        self.check_for_updates()

    def apply_stylesheet(self):
        self.setStyleSheet("""
            QMainWindow { background-color: #121212; }
            QWidget { background-color: #121212; color: #e0e0e0; font-family: 'Segoe UI'; font-size: 10pt; }
            QPushButton {
                background-color: #2a2a2a;
                border: none;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: normal;
                min-width: 100px;
            }
            QPushButton:hover { background-color: #3a6ea5; color: white; }
            QPushButton:pressed { background-color: #1e4a6e; }
            QLabel { color: #e0e0e0; }
        """)

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(20)

        title = QLabel("Dota 2 Timer Suite")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 24pt; font-weight: bold; color: #3a6ea5; margin: 10px;")
        layout.addWidget(title)

        subtitle = QLabel("Выберите вашу позицию и линию")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("font-size: 12pt; color: #aaa; margin-bottom: 20px;")
        layout.addWidget(subtitle)

        profiles_layout = QHBoxLayout()
        profiles_layout.setSpacing(15)

        btn_5_upper = QPushButton("🛡️ 5 позиция\n(верх)")
        btn_5_upper.clicked.connect(lambda: self.activate_profile("5_upper"))
        btn_5_upper.setToolTip("Активирует таймеры для 5-й позиции на верхней линии")
        profiles_layout.addWidget(btn_5_upper)

        btn_5_lower = QPushButton("🛡️ 5 позиция\n(низ)")
        btn_5_lower.clicked.connect(lambda: self.activate_profile("5_lower"))
        btn_5_lower.setToolTip("Активирует таймеры для 5-й позиции на нижней линии")
        profiles_layout.addWidget(btn_5_lower)

        btn_4_upper = QPushButton("⚔️ 4 позиция\n(верх)")
        btn_4_upper.clicked.connect(lambda: self.activate_profile("4_upper"))
        btn_4_upper.setToolTip("Активирует таймеры для 4-й позиции на верхней линии")
        profiles_layout.addWidget(btn_4_upper)

        btn_4_lower = QPushButton("⚔️ 4 позиция\n(низ)")
        btn_4_lower.clicked.connect(lambda: self.activate_profile("4_lower"))
        btn_4_lower.setToolTip("Активирует таймеры для 4-й позиции на нижней линии")
        profiles_layout.addWidget(btn_4_lower)

        layout.addLayout(profiles_layout)

        extra_layout = QHBoxLayout()
        self.btn_settings = QPushButton("⚙️ Настройки")
        self.btn_settings.clicked.connect(self.open_settings)
        self.btn_settings.setToolTip("Настроить звуки и включить/выключить напоминания")
        self.btn_close_widget = QPushButton("❌ Закрыть виджет")
        self.btn_close_widget.clicked.connect(self.close_widget)
        self.btn_close_widget.setToolTip("Закрыть плавающее окно с таймерами")
        self.btn_quit = QPushButton("🚪 Выход")
        self.btn_quit.clicked.connect(self.close)
        self.btn_quit.setToolTip("Закрыть приложение")

        extra_layout.addStretch()
        extra_layout.addWidget(self.btn_settings)
        extra_layout.addWidget(self.btn_close_widget)
        extra_layout.addWidget(self.btn_quit)
        extra_layout.addStretch()
        layout.addLayout(extra_layout)

        self.status_bar = QLabel("")
        self.status_bar.setStyleSheet("color: #aaa; font-size: 9pt; padding: 4px;")
        layout.addWidget(self.status_bar)

        self.bg_label = QLabel(f"Сборка: {BUILD_VERSION}   |   Автор: {AUTHOR}")
        self.bg_label.setAlignment(Qt.AlignRight | Qt.AlignBottom)
        self.bg_label.setStyleSheet("color: #666; font-size: 9pt; padding: 4px;")
        self.bg_label.setToolTip("Дважды кликни для сюрприза 🎁")
        self.bg_label.mouseDoubleClickEvent = self.show_easter_egg
        layout.addWidget(self.bg_label)

        for btn in [btn_5_upper, btn_5_lower, btn_4_upper, btn_4_lower,
                    self.btn_settings, self.btn_close_widget, self.btn_quit]:
            btn.enterEvent = lambda event, b=btn: self.status_bar.setText(b.toolTip())
            btn.leaveEvent = lambda event: self.status_bar.setText("")

    def show_easter_egg(self, event):
        QMessageBox.information(self, "Пасхалка 🎉",
                                "Ты нашёл тайное послание!\n\n"
                                "Я заебался это делать(памагите)😎\n"
                                "С любовью от XXXX❤️")

    def activate_profile(self, profile_key):
        try:
            self.timer_manager.stop_all()
            self.timer_manager.clear_all()
            profile = self.profiles[profile_key]
            for rem in profile["reminders"]:
                # Принудительно включаем напоминания (enabled=True)
                new_rem = Reminder(
                    rem.name, rem.interval, rem.offset, rem.sound_path,
                    rem.line, rem.side, True, rem.advance_notice, rem.min_start
                )
                self.timer_manager.add_reminder(new_rem)
            self.current_active_profile = profile_key
            self.show_widget()
            QMessageBox.information(self, "Профиль активирован",
                                    f"Профиль '{profile['name']}' загружен.\n"
                                    "Теперь синхронизируйте таймеры (кнопки на виджете).")
        except Exception as e:
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Ошибка", f"Не удалось активировать профиль:\n{str(e)}")

    def show_widget(self):
        if self.widget is None:
            self.widget = TimersWidget(
                self.timer_manager,
                initial_pos=self.widget_pos,
                on_position_changed=self.save_widget_position,
                on_sync=self.sync_timers
            )
            self.widget.show()
        else:
            if not self.widget.isVisible():
                self.widget.close()
                self.widget.deleteLater()
                self.widget = None
                self.show_widget()
            else:
                self.widget.raise_()
                self.widget.activateWindow()

    def close_widget(self):
        if self.widget:
            self.widget.close()
            self.widget.deleteLater()
            self.widget = None

    def toggle_widget(self):
        if self.widget and self.widget.isVisible():
            self.close_widget()
        else:
            self.show_widget()

    def save_widget_position(self, pos):
        self.widget_pos = [pos[0], pos[1]]
        self.save_config(silent=True)

    def sync_timers(self, seconds=None):
        if seconds is None:
            dialog = SyncDialog(self)
            if dialog.exec_() == QDialog.Accepted:
                seconds = dialog.get_time_seconds()
                if seconds is None:
                    QMessageBox.warning(self, "Ошибка", "Неверный формат времени. Используйте MM:SS")
                    return
        now = time.time()
        for rem in self.timer_manager.reminders:
            if not rem.enabled:
                continue
            sync_time = seconds
            minute = sync_time // 60
            if minute < rem.min_start:
                minute = rem.min_start
            candidate = minute * 60 + rem.offset
            if candidate < sync_time:
                candidate += rem.interval
            delay = candidate - sync_time
            rem.stop()
            rem.next_event_time = now + delay
            rem.next_warning_time = rem.next_event_time - rem.advance_notice
            if rem.next_warning_time <= now:
                rem.next_event_time += rem.interval
                rem.next_warning_time = rem.next_event_time - rem.advance_notice
            delay_to_warning = rem.next_warning_time - now
            if delay_to_warning > 0:
                rem._schedule(delay_to_warning)
            else:
                rem._schedule(1)
            rem.running = True
        QMessageBox.information(self, "Синхронизация", f"Таймеры синхронизированы на время {seconds//60:02d}:{seconds%60:02d}")

    def open_settings(self):
        dialog = SettingsDialog(self, self.profiles, self.timer_manager)
        if dialog.exec_() == QDialog.Accepted:
            self.save_config(silent=True)
            if self.current_active_profile:
                self.activate_profile(self.current_active_profile)

    def save_config(self, silent=False):
        if save_config(self.profiles, self.current_volume, self.show_instructions, self.widget_pos):
            if not silent:
                QMessageBox.information(self, "Сохранено", "Конфигурация сохранена")
        else:
            if not silent:
                QMessageBox.warning(self, "Ошибка", "Не удалось сохранить конфигурацию")

    def show_instructions_dialog(self):
        dialog = InstructionsDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            if dialog.dont_show():
                self.show_instructions = False
                self.save_config(silent=True)

    def check_for_updates(self):
        checker = UpdateChecker(BUILD_VERSION, GITHUB_REPO_OWNER, GITHUB_REPO_NAME)
        checker.update_available.connect(self.show_update_notification)
        checker.check()

    def show_update_notification(self, download_url):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Information)
        msg.setWindowTitle("Доступно обновление")
        msg.setText("Доступна новая версия программы!")
        msg.setInformativeText(f"Текущая версия: {BUILD_VERSION}\n"
                               f"Перейти на страницу загрузки?")
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setDefaultButton(QMessageBox.Yes)
        if msg.exec_() == QMessageBox.Yes:
            import webbrowser
            webbrowser.open(download_url)

    def closeEvent(self, event):
        self.timer_manager.stop_all()
        save_config(self.profiles, self.current_volume, self.show_instructions, self.widget_pos)
        if self.widget:
            self.widget.close()
        event.accept()