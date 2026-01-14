from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QLabel, QStackedWidget, QFrame, QSizePolicy)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QIcon, QAction, QPixmap
from ui.mode_selector import ModeSelector
from ui.styles.colors import Colors


class TitleBar(QWidget):
    """Кастомная панель заголовка"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self._setup_ui()

    def _setup_ui(self):
        self.setFixedHeight(50)
        self.setStyleSheet(f"background-color: {Colors.BACKGROUND};")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 0, 15, 0)
        layout.setSpacing(10)

        # Иконка приложения
        icon_label = QLabel("🎮")
        icon_label.setStyleSheet("font-size: 20px;")
        layout.addWidget(icon_label)

        # Название приложения
        title_label = QLabel("Gesture Control")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY};")
        layout.addWidget(title_label)

        layout.addStretch()

        # Кнопки управления окном
        self.minimize_btn = QPushButton("─")
        self.minimize_btn.setFixedSize(30, 30)
        self.minimize_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                color: {Colors.TEXT_SECONDARY};
                font-size: 20px;
                border-radius: 4px;
            }}
            QPushButton:hover {{
                background-color: {Colors.CARD_BG};
            }}
        """)
        self.minimize_btn.clicked.connect(self.parent.showMinimized)

        self.close_btn = QPushButton("×")
        self.close_btn.setFixedSize(30, 30)
        self.close_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: none;
                color: {Colors.TEXT_SECONDARY};
                font-size: 24px;
                border-radius: 4px;
            }}
            QPushButton:hover {{
                background-color: {Colors.ERROR};
                color: white;
            }}
        """)
        self.close_btn.clicked.connect(self.parent.close)

        layout.addWidget(self.minimize_btn)
        layout.addWidget(self.close_btn)


class SideBar(QWidget):
    """Боковая панель навигации"""
    mode_changed = pyqtSignal(str)
    show_settings = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.current_mode = None
        self._setup_ui()

    def _setup_ui(self):
        self.setFixedWidth(250)
        self.setStyleSheet(f"background-color: {Colors.CARD_BG};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(5)

        # Логотип
        logo_layout = QHBoxLayout()
        logo_label = QLabel("🎮")
        logo_label.setStyleSheet("font-size: 32px; margin-left: 20px;")
        logo_layout.addWidget(logo_label)

        app_name = QLabel("Gesture\nControl")
        app_name_font = QFont()
        app_name_font.setPointSize(16)
        app_name_font.setBold(True)
        app_name.setFont(app_name_font)
        app_name.setStyleSheet(f"color: {Colors.TEXT_PRIMARY};")
        logo_layout.addWidget(app_name)

        layout.addLayout(logo_layout)
        layout.addSpacing(30)

        # Разделитель
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet(f"color: {Colors.BORDER};")
        layout.addWidget(line)
        layout.addSpacing(20)

        # Кнопки навигации
        nav_items = [
            ("🏠", "Главная", "home"),
            ("🎮", "Игровой режим", "monkey"),
            ("🎬", "Управление видео", "video"),
            ("⚙️", "Настройки", "settings"),
            ("📊", "Статистика", "stats"),
            ("❓", "Помощь", "help"),
        ]

        self.nav_buttons = {}

        for icon, text, mode in nav_items:
            btn = QPushButton(f"  {icon}  {text}")
            btn.setFixedHeight(45)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    border: none;
                    color: {Colors.TEXT_SECONDARY};
                    font-size: 14px;
                    text-align: left;
                    padding-left: 20px;
                }}
                QPushButton:hover {{
                    background-color: {Colors.CARD_BG_HOVER};
                    color: {Colors.TEXT_PRIMARY};
                }}
                QPushButton:checked {{
                    background-color: {Colors.PRIMARY};
                    color: white;
                    border-left: 3px solid white;
                }}
            """)
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)

            if mode == "settings":
                btn.clicked.connect(lambda: self.show_settings.emit())
            else:
                btn.clicked.connect(lambda checked, m=mode: self._change_mode(m))

            self.nav_buttons[mode] = btn
            layout.addWidget(btn)

        layout.addStretch()

        # Статус
        self.status_label = QLabel("Статус: Неактивно")
        self.status_label.setStyleSheet(f"""
            color: {Colors.TEXT_SECONDARY};
            font-size: 12px;
            padding: 10px 20px;
            background-color: {Colors.BACKGROUND};
            border-radius: 6px;
            margin: 0 10px;
        """)
        layout.addWidget(self.status_label)

        # Кнопка запуска/остановки
        self.toggle_btn = QPushButton("▶ Запустить")
        self.toggle_btn.setObjectName("primary")
        self.toggle_btn.setFixedHeight(45)
        self.toggle_btn.setStyleSheet("margin: 0 10px;")
        layout.addWidget(self.toggle_btn)

    def _change_mode(self, mode):
        """Изменение режима"""
        if self.current_mode:
            self.nav_buttons[self.current_mode].setChecked(False)

        self.current_mode = mode
        self.nav_buttons[mode].setChecked(True)
        self.mode_changed.emit(mode)

    def set_status(self, active, status_text=None):
        """Установить статус работы"""
        if active:
            self.status_label.setText("Статус: Активно")
            self.status_label.setStyleSheet(f"""
                color: {Colors.SUCCESS};
                font-size: 12px;
                padding: 10px 20px;
                background-color: rgba(16, 185, 129, 0.1);
                border-radius: 6px;
                margin: 0 10px;
            """)
            self.toggle_btn.setText("⏹ Остановить")
            self.toggle_btn.setObjectName("danger")
        else:
            self.status_label.setText("Статус: Неактивно")
            self.status_label.setStyleSheet(f"""
                color: {Colors.TEXT_SECONDARY};
                font-size: 12px;
                padding: 10px 20px;
                background-color: {Colors.BACKGROUND};
                border-radius: 6px;
                margin: 0 10px;
            """)
            self.toggle_btn.setText("▶ Запустить")
            self.toggle_btn.setObjectName("primary")

        if status_text:
            self.status_label.setText(f"Статус: {status_text}")


class MainContent(QWidget):
    """Основная область контента"""

    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Стек виджетов для разных режимов
        self.stack = QStackedWidget()

        # Виджет выбора режима (первый экран)
        self.mode_selector = ModeSelector()
        self.stack.addWidget(self.mode_selector)

        # Заглушки для других режимов
        self.home_widget = self._create_placeholder("🏠", "Главная панель", "Здесь будет обзор системы")
        self.monkey_widget = self._create_placeholder("🎮", "Игровой режим", "Режим с обезьянками")
        self.video_widget = self._create_placeholder("🎬", "Управление видео", "Управление видео-плеером")
        self.settings_widget = self._create_placeholder("⚙️", "Настройки", "Настройки приложения")
        self.stats_widget = self._create_placeholder("📊", "Статистика", "Статистика использования")
        self.help_widget = self._create_placeholder("❓", "Помощь", "Справка и руководство")

        self.stack.addWidget(self.home_widget)
        self.stack.addWidget(self.monkey_widget)
        self.stack.addWidget(self.video_widget)
        self.stack.addWidget(self.settings_widget)
        self.stack.addWidget(self.stats_widget)
        self.stack.addWidget(self.help_widget)

        layout.addWidget(self.stack)

    def _create_placeholder(self, emoji, title, description):
        """Создать заглушку для режима"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        emoji_label = QLabel(emoji)
        emoji_label.setStyleSheet("font-size: 64px;")
        emoji_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel(title)
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; margin-top: 20px;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        desc_label = QLabel(description)
        desc_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 16px; margin-top: 10px;")
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(emoji_label)
        layout.addWidget(title_label)
        layout.addWidget(desc_label)

        return widget

    def show_mode_selector(self):
        """Показать выбор режима"""
        self.stack.setCurrentWidget(self.mode_selector)

    def show_mode(self, mode_name):
        """Показать конкретный режим"""
        mode_widgets = {
            "home": self.home_widget,
            "monkey": self.monkey_widget,
            "video": self.video_widget,
            "settings": self.settings_widget,
            "stats": self.stats_widget,
            "help": self.help_widget
        }

        if mode_name in mode_widgets:
            self.stack.setCurrentWidget(mode_widgets[mode_name])

    def get_mode_selector(self):
        """Получить виджет выбора режима"""
        return self.mode_selector


class MainWindow(QMainWindow):
    """Главное окно приложения"""
    mode_selected = pyqtSignal(str)
    toggle_camera = pyqtSignal(bool)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gesture Control App")
        self.setGeometry(100, 100, 1200, 800)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)

        # Установка стилей
        with open("ui/styles/style.css", "r") as f:
            self.setStyleSheet(f.read())

        self._setup_ui()

    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Основной layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Панель заголовка
        self.title_bar = TitleBar(self)

        # Боковая панель
        self.sidebar = SideBar()

        # Основной контент
        self.main_content = MainContent()

        # Вертикальный layout для заголовка и контента
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        content_layout.addWidget(self.title_bar)
        content_layout.addWidget(self.main_content)

        # Добавляем всё в главный layout
        main_layout.addWidget(self.sidebar)
        main_layout.addLayout(content_layout)

        # Подключаем сигналы
        self.sidebar.mode_changed.connect(self._on_mode_changed)
        self.sidebar.show_settings.connect(self._show_settings)
        self.main_content.get_mode_selector().mode_selected.connect(self._on_mode_selected)

    def _on_mode_changed(self, mode):
        """Обработка смены режима"""
        self.main_content.show_mode(mode)

    def _on_mode_selected(self, mode):
        """Обработка выбора режима из селектора"""
        self.mode_selected.emit(mode)
        self.sidebar._change_mode(mode)

    def _show_settings(self):
        """Показать настройки"""
        self.main_content.show_mode("settings")

    def mousePressEvent(self, event):
        """Обработка клика для перетаскивания окна"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint()
            event.accept()

    def mouseMoveEvent(self, event):
        """Обработка перемещения мыши для перетаскивания окна"""
        if hasattr(self, 'drag_pos'):
            self.move(self.pos() + event.globalPosition().toPoint() - self.drag_pos)
            self.drag_pos = event.globalPosition().toPoint()
            event.accept()