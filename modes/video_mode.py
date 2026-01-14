# modes/video_mode.py
from modes.base_mode import BaseMode
import keyboard


class VideoMode(BaseMode):
    """Режим управления видео плеером"""

    def __init__(self):
        super().__init__()
        self.name = "🎬 Управление видео"
        self.gesture_actions = {
            'fist': self._play_pause,
            'open_palm': self._toggle_fullscreen,
            'index_up': self._volume_up,
            'victory': self._next_video
        }

    def _play_pause(self):
        """Пауза/продолжение воспроизведения"""
        print("⏯ Пауза/Продолжить")
        keyboard.press_and_release('space')

    def _toggle_fullscreen(self):
        """Полноэкранный режим"""
        print("🖥 Полноэкранный режим")
        keyboard.press_and_release('f')

    def _volume_up(self):
        """Увеличить громкость"""
        print("🔊 Увеличить громкость")
        keyboard.press_and_release('up')

    def _volume_down(self):
        """Уменьшить громкость"""
        print("🔉 Уменьшить громкость")
        keyboard.press_and_release('down')

    def _next_video(self):
        """Следующее видео"""
        print("⏭ Следующее видео")
        keyboard.press_and_release('shift+n')

    def _prev_video(self):
        """Предыдущее видео"""
        print("⏮ Предыдущее видео")
        keyboard.press_and_release('shift+p')

    def process_gestures(self, gestures):
        """Обработать жесты и выполнить действия"""
        for gesture in gestures:
            if gesture in self.gesture_actions:
                self.gesture_actions[gesture]()

    def run(self):
        """Запустить режим"""
        print("\n" + "=" * 50)
        print(self.name)
        print("=" * 50)
        print("\nУправление жестами:")
        print("  👊 Кулак -> Пауза/Продолжить (пробел)")
        print("  🖐 Открытая ладонь -> Полный экран (F)")
        print("  ☝️ Указательный вверх -> Громкость вверх (стрелка вверх)")
        print("  ✌️ Жест 'V' -> Следующее видео (Shift+N)")
        print("\n⚠️ Убедитесь, что видео плеер активен!")
        print("Нажмите 'q' в окне камеры для выхода")

        # Импортируем здесь чтобы избежать циклического импорта
        import sys
        sys.path.append('.')
        from app import GestureApp

        # Запускаем приложение
        app = GestureApp()
        app.start(self)