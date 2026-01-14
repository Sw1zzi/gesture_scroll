# app.py
import cv2
import time
from enum import Enum


class AppState(Enum):
    """Состояния приложения"""
    STOPPED = 0
    RUNNING = 1
    PAUSED = 2


class GestureApp:
    """Основное приложение управления жестами"""

    def __init__(self):
        self.state = AppState.STOPPED
        self.current_mode = None
        self.camera = None
        self.gesture_detector = None
        self.running = False

    def start(self, mode):
        """Запустить приложение в выбранном режиме"""
        print(f"\n🚀 Запуск режима: {mode.__class__.__name__}")

        try:
            # Инициализация камеры
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                print("❌ Не удалось открыть камеру!")
                return

            print("📷 Камера инициализирована")

            # Инициализация детектора жестов
            from gesture_detector import GestureDetector
            self.gesture_detector = GestureDetector()
            print("✋ Детектор жестов готов")

            # Инициализация режима
            self.current_mode = mode
            self.current_mode.app = self
            print(f"🎯 Режим '{mode.name}' активирован")

            # Запуск основного цикла
            self.running = True
            self.state = AppState.RUNNING
            self._main_loop()

        except Exception as e:
            print(f"❌ Ошибка при запуске: {e}")
            import traceback
            traceback.print_exc()
            self.stop()

    def stop(self):
        """Остановить приложение"""
        print("\n🛑 Остановка приложения...")
        self.running = False
        self.state = AppState.STOPPED

        if self.camera:
            self.camera.release()
            print("📷 Камера освобождена")

        if self.gesture_detector:
            self.gesture_detector.release()
            print("✋ Детектор жестов освобожден")

        cv2.destroyAllWindows()
        print("✅ Приложение остановлено")

    def _main_loop(self):
        """Главный цикл обработки"""
        print("\n▶️ Начинаю отслеживание жестов...")
        print("Нажмите 'q' для выхода, 'p' для паузы")

        try:
            while self.running:
                # Чтение кадра
                ret, frame = self.camera.read()
                if not ret:
                    print("❌ Не удалось получить кадр с камеры")
                    break

                # Обнаружение жестов
                if self.gesture_detector:
                    gestures, processed_frame = self.gesture_detector.detect(frame)

                    # Обработка жестов в текущем режиме
                    if self.current_mode and gestures:
                        self.current_mode.process_gestures(gestures)

                    # Отображение информации
                    self._display_info(processed_frame, gestures)

                    # Отображение кадра
                    cv2.imshow("Gesture Control", processed_frame)
                else:
                    cv2.imshow("Gesture Control", frame)

                # Обработка клавиш
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('p'):
                    self._toggle_pause()

        except KeyboardInterrupt:
            print("\n\n⏹ Прервано пользователем")
        except Exception as e:
            print(f"\n❌ Ошибка в основном цикле: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.stop()

    def _display_info(self, frame, gestures):
        """Отобразить информацию на кадре"""
        # Фон для текста
        h, w = frame.shape[:2]
        cv2.rectangle(frame, (10, 10), (400, 120), (0, 0, 0), -1)

        # Информация о режиме
        mode_text = f"Режим: {self.current_mode.name}"
        cv2.putText(frame, mode_text, (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Состояние
        state_text = f"Состояние: {self.state.name}"
        cv2.putText(frame, state_text, (20, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)

        # Жесты
        if gestures:
            gesture_text = f"Жесты: {', '.join(gestures)}"
            cv2.putText(frame, gesture_text, (20, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 165, 0), 2)
        else:
            cv2.putText(frame, "Жесты: не обнаружены", (20, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (128, 128, 128), 2)

    def _toggle_pause(self):
        """Переключить паузу"""
        if self.state == AppState.RUNNING:
            self.state = AppState.PAUSED
            print("\n⏸ Пауза")
        elif self.state == AppState.PAUSED:
            self.state = AppState.RUNNING
            print("\n▶️ Продолжение")