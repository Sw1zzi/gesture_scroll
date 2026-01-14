# gesture_detector.py
import cv2
import time
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision


class GestureDetector:
    """Детектор жестов рук с использованием MediaPipe Tasks API"""

    def __init__(self, model_path="models/hand_landmarker.task"):
        self.model_path = model_path
        self.detector = None
        self.start_time = time.time()
        self.last_gesture_time = 0
        self.gesture_cooldown = 0.5

        # Инициализация детектора
        self._initialize_detector()

    def _initialize_detector(self):
        """Инициализировать детектор MediaPipe"""
        try:
            BaseOptions = python.BaseOptions
            HandLandmarker = vision.HandLandmarker
            HandLandmarkerOptions = vision.HandLandmarkerOptions
            VisionRunningMode = vision.RunningMode

            options = HandLandmarkerOptions(
                base_options=BaseOptions(model_asset_path=self.model_path),
                running_mode=VisionRunningMode.VIDEO,
                num_hands=2
            )

            self.detector = HandLandmarker.create_from_options(options)
            print("✅ Детектор MediaPipe инициализирован")

        except Exception as e:
            print(f"❌ Ошибка инициализации MediaPipe: {e}")
            print("⚠️ Использую упрощенный детектор")
            self.detector = None

    def detect(self, frame):
        """Обнаружить жесты на кадре"""
        if self.detector is None:
            return [], frame

        # Зеркальное отражение
        frame = cv2.flip(frame, 1)

        # Конвертируем в RGB
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Создаем MP Image
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        # Таймстамп
        timestamp_ms = int((time.time() - self.start_time) * 1000)

        # Детекция
        result = self.detector.detect_for_video(mp_image, timestamp_ms)

        gestures = []

        if result.hand_landmarks:
            # НУЖНО ПРАВИЛЬНО ПРОХОДИТЬ ПО РЕЗУЛЬТАТАМ!
            # result.hand_landmarks - список landmarks для каждой руки
            # result.handedness - список информации о руке для каждой руки
            for i in range(len(result.hand_landmarks)):
                hand_landmarks = result.hand_landmarks[i]

                # Получаем информацию о руке (правая/левая)
                if i < len(result.handedness):
                    handedness_list = result.handedness[i]
                    if handedness_list:
                        hand_label = handedness_list[0].category_name
                        # Инвертируем из-за зеркала
                        hand_label = "Left" if hand_label == "Right" else "Right"
                    else:
                        hand_label = "Unknown"
                else:
                    hand_label = "Unknown"

                # Классифицируем жест
                gesture = self._classify_gesture(hand_landmarks, hand_label)
                if gesture:
                    gestures.append(gesture)

                # Рисуем точки для наглядности
                for lm in hand_landmarks:
                    h, w, _ = frame.shape
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    color = (0, 255, 0) if hand_label == "Left" else (0, 0, 255)
                    cv2.circle(frame, (cx, cy), 5, color, -1)

                # Подписываем руку
                if hand_landmarks:
                    h, w, _ = frame.shape
                    x_center = int(hand_landmarks[0].x * w)
                    y_center = int(hand_landmarks[0].y * h)
                    cv2.putText(frame, hand_label, (x_center - 30, y_center - 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

        return gestures, frame

    def _classify_gesture(self, hand_landmarks, hand_label):
        """Классифицировать жест"""
        current_time = time.time()

        # Проверка кулдауна
        if current_time - self.last_gesture_time < self.gesture_cooldown:
            return None

        # Проверяем жесты
        if self._is_fist(hand_landmarks):
            self.last_gesture_time = current_time
            return "fist"
        elif self._is_open_palm(hand_landmarks):
            self.last_gesture_time = current_time
            return "open_palm"
        elif self._is_index_up(hand_landmarks):
            self.last_gesture_time = current_time
            # Возвращаем жест с указанием руки
            return f"{hand_label.lower()}_index_up"

        return None

    def _is_fist(self, hand_landmarks):
        """Проверить, является ли жест кулаком"""
        try:
            wrist_y = hand_landmarks[0].y
            fingertips = [8, 12, 16, 20]  # кончики 4 пальцев

            for tip in fingertips:
                if hand_landmarks[tip].y > wrist_y:  # пальцы опущены
                    return False
            return True
        except:
            return False

    def _is_open_palm(self, hand_landmarks):
        """Проверить, открыта ли ладонь"""
        try:
            wrist_y = hand_landmarks[0].y
            fingertips = [8, 12, 16, 20]

            opened_fingers = 0
            for tip in fingertips:
                if hand_landmarks[tip].y < wrist_y:  # пальцы подняты
                    opened_fingers += 1

            # Если хотя бы 3 пальца подняты - ладонь открыта
            return opened_fingers >= 3
        except:
            return False

    def _is_index_up(self, hand_landmarks):
        """Проверить, поднят ли указательный палец"""
        try:
            index_tip = hand_landmarks[8]
            index_pip = hand_landmarks[6]
            middle_tip = hand_landmarks[12]

            # Указательный палец должен быть выше среднего и своего сустава
            return (index_tip.y < middle_tip.y and
                    index_tip.y < index_pip.y)
        except:
            return False

    def release(self):
        """Освободить ресурсы"""
        if self.detector:
            self.detector.close()