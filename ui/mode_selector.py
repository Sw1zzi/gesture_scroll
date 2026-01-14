# ui/mode_selector.py
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QFrame, QGridLayout, QSpacerItem, QSizePolicy)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QIcon, QPixmap
from ui.styles.colors import Colors


class ModeCard(QFrame):
    """Карточка выбора режима"""
    clicked = pyqtSignal(str)  # Сигнал с именем режима

    def __init__(self, title, description, mode_name, icon_path=None):
        super().__init__()
        self.mode_name = mode_name
        self._setup_ui(title, description, icon_path)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def _setup_ui(self, title, description, icon_path):
        self.setObjectName("card")
        self.setMinimumHeight(180)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Заголовок с иконкой
        title_layout = QHBoxLayout()

        if icon_path:
            icon_label = QLabel()
            pixmap = QPixmap(icon_path)
            if not pixmap.isNull():
                icon_label.setPixmap(pixmap.scaled(32, 32, Qt.AspectRatioMode.KeepAspectRatio))
            title_layout.addWidget(icon_label)

        title_label = QLabel(title)
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY};")
        title_layout.addWidget(title_label)
        title_layout.addStretch()

        layout.addLayout(title_layout)

        # Описание
        desc_label = QLabel(description)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY};")
        layout.addWidget(desc_label)

        # Индикатор выбора
        self.selection_indicator = QFrame()
        self.selection_indicator.setMaximumHeight(3)
        self.selection_indicator.setStyleSheet(f"background-color: {Colors.PRIMARY}; border-radius: 2px;")
        self.selection_indicator.hide()
        layout.addWidget(self.selection_indicator)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.mode_name)

    def set_selected(self, selected):
        """Установить состояние выбора"""
        if selected:
            self.setStyleSheet(f"""
                QFrame#card {{
                    background-color: {Colors.CARD_BG_HOVER};
                    border: 2px solid {Colors.PRIMARY};
                    border-radius: 12px;
                }}
            """)
            self.selection_indicator.show()
        else:
            self.setStyleSheet(f"""
                QFrame#card {{
                    background-color: {Colors.CARD_BG};
                    border: 1px solid {Colors.BORDER};
                    border-radius: 12px;
                }}
            """)
            self.selection_indicator.hide()


class ModeSelector(QWidget):
    """Виджет выбора режима"""
    mode_selected = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.current_mode = None
        self.mode_cards = {}
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(25)

        # Заголовок
        title_label = QLabel("Выберите режим работы")
        title_font = QFont()
        title_font.setPointSize(28)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {Colors.TEXT_PRIMARY}; margin-bottom: 10px;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Подзаголовок
        subtitle_label = QLabel("Выберите один из доступных режимов для управления жестами")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: 16px; margin-bottom: 30px;")
        layout.addWidget(subtitle_label)

        # Карточки режимов
        grid_layout = QGridLayout()
        grid_layout.setSpacing(20)

        # Режим 1: Обезьянки (Развлекательный)
        monkey_card = ModeCard(
            "🎮 Игровой режим",
            "Забавные обезьянки реагируют на ваши жесты. Идеально для демонстрации и развлечения.",
            "monkey",
            None  # Можно добавить путь к иконке
        )
        monkey_card.clicked.connect(lambda: self._select_mode("monkey"))

        # Режим 2: Управление видео
        video_card = ModeCard(
            "🎬 Режим управления видео",
            "Управляйте видео-плеером жестами рук. Пауза, громкость, перемотка и другие функции.",
            "video",
            None
        )
        video_card.clicked.connect(lambda: self._select_mode("video"))

        # Режим 3: По умолчанию (универсальный)
        default_card = ModeCard(
            "⚙️ Универсальный режим",
            "Настраиваемое управление любыми приложениями. Создайте свои комбинации жестов.",
            "default",
            None
        )
        default_card.clicked.connect(lambda: self._select_mode("default"))

        # Добавляем карточки в сетку
        grid_layout.addWidget(monkey_card, 0, 0)
        grid_layout.addWidget(video_card, 0, 1)
        grid_layout.addWidget(default_card, 1, 0, 1, 2)  # Занимает две колонки

        self.mode_cards = {
            "monkey": monkey_card,
            "video": video_card,
            "default": default_card
        }

        layout.addLayout(grid_layout)

        # Кнопка подтверждения
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.confirm_button = QPushButton("Продолжить")
        self.confirm_button.setObjectName("primary")
        self.confirm_button.setMinimumSize(180, 50)
        self.confirm_button.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.confirm_button.setEnabled(False)
        self.confirm_button.clicked.connect(self._on_confirm)

        button_layout.addWidget(self.confirm_button)
        button_layout.addStretch()

        layout.addLayout(button_layout)
        layout.addStretch()

    def _select_mode(self, mode_name):
        """Выбор режима"""
        if self.current_mode:
            self.mode_cards[self.current_mode].set_selected(False)

        self.current_mode = mode_name
        self.mode_cards[mode_name].set_selected(True)
        self.confirm_button.setEnabled(True)

    def _on_confirm(self):
        """Подтверждение выбора"""
        if self.current_mode:
            self.mode_selected.emit(self.current_mode)

    def get_selected_mode(self):
        """Получить выбранный режим"""
        return self.current_mode