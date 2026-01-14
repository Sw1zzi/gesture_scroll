# modes/monkey_mode.py
import cv2
import os
import numpy as np
from modes.base_mode import BaseMode


class MonkeyMode(BaseMode):
    """Режим с показом обезьянок"""

    def __init__(self):
        super().__init__()
        self.name = "🎮 Игровой режим"

        # Загружаем картинки как в твоем примере
        self.images = {}
        self._load_images()

        self.current_image = None

    def _load_images(self):
        """Загрузить все изображения обезьянок"""
        image_paths = {
            'fist': "media/monkey/fist_monkey.jpg",
            'open_palm': "media/monkey/hand_monkey.jpg",
            'right_index_up': "media/monkey/right_hand_monkey.jpg",
            'left_index_up': "media/monkey/left_hand_monkey.jpg"
        }

        for gesture_name, path in image_paths.items():
            if os.path.exists(path):
                img = cv2.imread(path)
                if img is not None:
                    self.images[gesture_name] = img
                    print(f"✅ Загружено: {path}")
                else:
                    print(f"⚠️ Не удалось загрузить: {path}")
                    self.images[gesture_name] = self._create_placeholder(gesture_name)
            else:
                print(f"⚠️ Файл не найден: {path}")
                self.images[gesture_name] = self._create_placeholder(gesture_name)

    def _create_placeholder(self, text):
        """Создать заглушку если изображение не найдено"""
        img = 128 * np.ones((300, 400, 3), dtype=np.uint8)
        text_display = text.replace('_', ' ')
        cv2.putText(img, text_display, (50, 150),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(img, "monkey image", (50, 200),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        return img

    def process_gestures(self, gestures):
        """Обработать жесты и показать соответствующую картинку"""
        for gesture in gestures:
            if gesture in self.images:
                self.current_image = self.images[gesture]
                print(f"🐵 Жест: {gesture}")

                # Показываем изображение
                if self.current_image is not None:
                    cv2.imshow("Monkey Reaction", self.current_image)
            else:
                print(f"⚠️ Нет картинки для жеста: {gesture}")

    def run(self):
        """Запустить режим"""
        print("\n" + "=" * 50)
        print(self.name)
        print("=" * 50)
        print("\nЖесты и картинки:")
        for gesture, img in self.images.items():
            print(f"  {gesture.replace('_', ' ')} -> {gesture}.jpg")

        print("\nНажмите 'q' в окне камеры для выхода")

        # Запускаем приложение
        import sys
        sys.path.append('.')
        from app import GestureApp

        app = GestureApp()
        app.start(self)