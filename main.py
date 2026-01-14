import cv2
import time
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import math
import pyautogui
import tkinter as tk
from tkinter import messagebox

# Пути к картинкам
FIST_IMG_PATH = "media/monkey/fist_monkey.jpg"
HAND_IMG_PATH = "media/monkey/hand_monkey.jpg"
RIGHT_HAND_IMG_PATH = "media/monkey/right_hand_monkey.jpg"
LEFT_HAND_IMG_PATH = "media/monkey/left_hand_monkey.jpg"

# Загружаем картинки
fist_img = cv2.imread(FIST_IMG_PATH)
hand_img = cv2.imread(HAND_IMG_PATH)
right_hand_img = cv2.imread(RIGHT_HAND_IMG_PATH)
left_hand_img = cv2.imread(LEFT_HAND_IMG_PATH)

# Проверка загрузки изображений
images = [fist_img, hand_img, right_hand_img, left_hand_img]
image_names = ["fist_img", "hand_img", "right_hand_img", "left_hand_img"]
for img, name in zip(images, image_names):
    if img is None:
        print(f"Ошибка: не удалось загрузить {name}")

MODEL_PATH = "models/hand_landmarker.task"

BaseOptions = python.BaseOptions
HandLandmarker = vision.HandLandmarker
HandLandmarkerOptions = vision.HandLandmarkerOptions
VisionRunningMode = vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=2
)

detector = HandLandmarker.create_from_options(options)


# Функция для выбора режима
def select_mode():
    root = tk.Tk()
    root.withdraw()  # Скрываем основное окно

    choice = messagebox.askquestion("Выбор режима",
                                    "Выберите режим работы:\n\n"
                                    "Да - Режим обезьянки (показ картинок)\n"
                                    "Нет - Режим TikTok (скроллинг)")

    root.destroy()
    return choice == "yes"  # True - обезьянка, False - TikTok


# Выбираем режим
monkey_mode = select_mode()

print(f"Режим: {'Обезьянка' if monkey_mode else 'TikTok'}")

# Переменные для управления скроллингом
last_scroll_time = 0
scroll_cooldown = 1.0  # секунды между скроллами
scroll_distance = 400  # пикселей для скролла

cap = cv2.VideoCapture(0)
start_time = time.time()


def is_palm_open(hand_landmarks):
    """
    Проверяет, открыта ли ладонь.
    Ладонь считается открытой, если:
    1. Все пальцы вытянуты (кончики выше основания)
    2. Пальцы не согнуты слишком сильно
    """
    # Точки запястья и основания пальцев
    wrist = hand_landmarks[0]

    # Индексы точек для каждого пальца (MCP, PIP, TIP)
    finger_indices = [
        [1, 2, 3, 4],  # большой палец
        [5, 6, 7, 8],  # указательный
        [9, 10, 11, 12],  # средний
        [13, 14, 15, 16],  # безымянный
        [17, 18, 19, 20]  # мизинец
    ]

    open_fingers_count = 0

    for finger in finger_indices:
        mcp = hand_landmarks[finger[1]]  # основание
        pip = hand_landmarks[finger[2]]  # средний сустав
        tip = hand_landmarks[finger[3]]  # кончик

        # Для большого пальца проверяем иначе
        if finger[0] == 1:  # большой палец
            # Для большого проверяем, что он оттопырен
            if tip.x < mcp.x:  # большой палец отведен в сторону
                open_fingers_count += 1
        else:
            # Для остальных пальцев
            # 1. Кончик должен быть выше основания
            if tip.y < mcp.y:
                # 2. Палец должен быть достаточно прямым
                v1 = (pip.x - mcp.x, pip.y - mcp.y)
                v2 = (tip.x - pip.x, tip.y - pip.y)
                angle = get_angle_between_vectors(v1, v2)

                if angle < 45:  # палец достаточно прямой
                    open_fingers_count += 1

    # Ладонь считается открытой, если хотя бы 4 пальца вытянуты
    return open_fingers_count >= 4


def is_index_finger_up(hand_landmarks):
    """
    Проверяет, направлен ли указательный палец вверх.
    Только указательный палец поднят, остальные опущены.
    """
    # Точки указательного пальца
    index_tip = hand_landmarks[8]
    index_mcp = hand_landmarks[5]
    index_pip = hand_landmarks[6]

    # Точки других пальцев (должны быть опущены)
    middle_tip = hand_landmarks[12]
    middle_mcp = hand_landmarks[9]

    ring_tip = hand_landmarks[16]
    ring_mcp = hand_landmarks[13]

    pinky_tip = hand_landmarks[20]
    pinky_mcp = hand_landmarks[17]

    # 1. Проверяем, что указательный палец поднят
    if index_tip.y >= index_mcp.y:
        return False

    # 2. Проверяем, что указательный палец прямой
    v1 = (index_pip.x - index_mcp.x, index_pip.y - index_mcp.y)
    v2 = (index_tip.x - index_pip.x, index_tip.y - index_pip.y)
    angle = get_angle_between_vectors(v1, v2)

    if angle > 30:
        return False

    # 3. Проверяем, что средний палец опущен
    if middle_tip.y < middle_mcp.y:
        return False

    # 4. Проверяем, что безымянный палец опущен
    if ring_tip.y < ring_mcp.y:
        return False

    # 5. Проверяем, что мизинец опущен
    if pinky_tip.y < pinky_mcp.y:
        return False

    # 6. Проверяем, что указательный выше других пальцев
    if index_tip.y >= middle_tip.y or index_tip.y >= ring_tip.y or index_tip.y >= pinky_tip.y:
        return False

    return True


def get_angle_between_vectors(v1, v2):
    """Вычисляет угол между двумя векторами в градусах."""
    dot_product = v1[0] * v2[0] + v1[1] * v2[1]
    mag_v1 = math.sqrt(v1[0] ** 2 + v1[1] ** 2)
    mag_v2 = math.sqrt(v2[0] ** 2 + v2[1] ** 2)

    if mag_v1 * mag_v2 == 0:
        return 180

    cos_angle = dot_product / (mag_v1 * mag_v2)
    cos_angle = max(min(cos_angle, 1), -1)
    angle = math.degrees(math.acos(cos_angle))

    return angle


def is_fist(hand_landmarks):
    """
    Проверяет, сжата ли рука в кулак.
    Кулак = все кончики пальцев близко к ладони.
    """
    # Берем точку ладони (примерно центр)
    palm_x = hand_landmarks[0].x
    palm_y = hand_landmarks[0].y

    # Кончики пальцев
    fingertips = [4, 8, 12, 16, 20]

    for tip_idx in fingertips:
        tip = hand_landmarks[tip_idx]
        distance = math.sqrt((tip.x - palm_x) ** 2 + (tip.y - palm_y) ** 2)

        if distance > 0.15:
            return False

    return True


while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    timestamp_ms = int((time.time() - start_time) * 1000)

    result = detector.detect_for_video(mp_image, timestamp_ms)

    # Отображаем текущий режим
    mode_text = "Режим: Обезьянка" if monkey_mode else "Режим: TikTok"
    cv2.putText(frame, mode_text, (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

    image_to_show = None
    one_finger_detected = False
    palm_detected = False
    fist_detected = False

    if result.hand_landmarks:
        for hand_landmarks, handedness_list in zip(result.hand_landmarks, result.handedness):
            hand_label = handedness_list[0].category_name
            hand_label = "Left" if hand_label == "Right" else "Right"

            # Определяем жесты
            one_finger = is_index_finger_up(hand_landmarks)
            palm = is_palm_open(hand_landmarks)
            fist = is_fist(hand_landmarks)

            if one_finger:
                one_finger_detected = True
            elif palm:
                palm_detected = True
            elif fist:
                fist_detected = True

            if monkey_mode:
                # Режим обезьянки
                if one_finger:
                    if hand_label == "Right":
                        image_to_show = right_hand_img
                        cv2.putText(frame, "RIGHT INDEX UP", (50, 250),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    elif hand_label == "Left":
                        image_to_show = left_hand_img
                        cv2.putText(frame, "LEFT INDEX UP", (50, 300),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                elif palm:
                    image_to_show = hand_img
                elif fist:
                    image_to_show = fist_img
            else:
                # Режим TikTok - ТОЛЬКО 2 ЖЕСТА
                current_time = time.time()

                # Жест 1: 1 палец вверх - скролл ВНИЗ
                if one_finger:
                    if current_time - last_scroll_time > scroll_cooldown:
                        try:
                            pyautogui.scroll(-scroll_distance)  # Скролл вниз
                            last_scroll_time = current_time
                            cv2.putText(frame, "СКРОЛЛ ВНИЗ", (frame.shape[1] // 2 - 100, 100),
                                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
                            print(f"Скролл вниз: {scroll_distance}px")
                        except Exception as e:
                            print(f"Ошибка скролла: {e}")
                    else:
                        cooldown_left = scroll_cooldown - (current_time - last_scroll_time)
                        cv2.putText(frame, f"КД: {cooldown_left:.1f}с", (50, 250),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

                # Жест 2: открытая ладонь - скролл ВВЕРХ
                elif palm:
                    if current_time - last_scroll_time > scroll_cooldown:
                        try:
                            pyautogui.scroll(scroll_distance)  # Скролл вверх
                            last_scroll_time = current_time
                            cv2.putText(frame, "СКРОЛЛ ВВЕРХ", (frame.shape[1] // 2 - 100, 100),
                                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 200, 255), 3)
                            print(f"Скролл вверх: {scroll_distance}px")
                        except Exception as e:
                            print(f"Ошибка скролла: {e}")
                    else:
                        cooldown_left = scroll_cooldown - (current_time - last_scroll_time)
                        cv2.putText(frame, f"КД: {cooldown_left:.1f}с", (50, 250),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

                # Кулак - ничего не делаем (отдых)
                elif fist:
                    cv2.putText(frame, "ОТДЫХ (КУЛАК)", (frame.shape[1] // 2 - 100, 150),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

            # Визуализация точек руки
            for lm in hand_landmarks:
                h, w, _ = frame.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                color = (0, 255, 0) if hand_label == "Left" else (0, 0, 255)
                cv2.circle(frame, (cx, cy), 3, color, -1)

            # Подсвечиваем точки указательного пальца
            index_points = [5, 6, 7, 8]
            for idx in index_points:
                lm = hand_landmarks[idx]
                h, w, _ = frame.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                cv2.circle(frame, (cx, cy), 6, (0, 0, 255), -1)

        # Для режима обезьянки: если ничего не обнаружено, показываем кулак
        if monkey_mode and not one_finger_detected and not palm_detected and result.hand_landmarks:
            image_to_show = fist_img

    # Инструкция для TikTok режима
    if not monkey_mode:
        instructions = [
            "1 палец вверх: Скролл ВНИЗ",
            "Открытая ладонь: Скролл ВВЕРХ",
            "Кулак: Отдых (ничего не делать)"
        ]

        for i, text in enumerate(instructions):
            y_pos = 70 + i * 30
            cv2.putText(frame, text, (10, y_pos),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)

    # Отображение активного жеста
    if not monkey_mode:
        gesture_text = ""
        gesture_color = (255, 255, 255)

        if one_finger_detected:
            gesture_text = "ЖЕСТ: 1 ПАЛЕЦ ВВЕРХ"
            gesture_color = (0, 255, 0)
        elif palm_detected:
            gesture_text = "ЖЕСТ: ОТКРЫТАЯ ЛАДОНЬ"
            gesture_color = (0, 200, 255)
        elif fist_detected:
            gesture_text = "ЖЕСТ: КУЛАК (ОТДЫХ)"
            gesture_color = (255, 255, 255)

        if gesture_text:
            cv2.putText(frame, gesture_text, (frame.shape[1] // 2 - 150, frame.shape[0] - 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, gesture_color, 2)

    # Окно с обезьянкой (только в режиме обезьянки)
    if monkey_mode:
        if image_to_show is not None:
            cv2.imshow("Monkey Popup", image_to_show)
        else:
            if cv2.getWindowProperty("Monkey Popup", cv2.WND_PROP_VISIBLE) >= 1:
                cv2.destroyWindow("Monkey Popup")
    else:
        # Закрываем окно с обезьянкой если оно было открыто
        if cv2.getWindowProperty("Monkey Popup", cv2.WND_PROP_VISIBLE) >= 1:
            cv2.destroyWindow("Monkey Popup")

    cv2.imshow("Hands Detection Test", frame)

    # Обработка клавиш
    key = cv2.waitKey(1) & 0xFF

    if key == 27:  # ESC - выход
        break
    elif key == ord('m'):  # M - смена режима
        monkey_mode = not monkey_mode
        print(f"Смена режима на: {'Обезьянка' if monkey_mode else 'TikTok'}")
    elif key == ord('+'):  # Увеличить скролл
        scroll_distance = min(1000, scroll_distance + 100)
        print(f"Скролл увеличен до: {scroll_distance}px")
    elif key == ord('-'):  # Уменьшить скролл
        scroll_distance = max(100, scroll_distance - 100)
        print(f"Скролл уменьшен до: {scroll_distance}px")
    elif key == ord('1'):  # 1 - тестовый скролл вниз
        try:
            pyautogui.scroll(-scroll_distance)
            print(f"Тестовый скролл вниз: {scroll_distance}px")
        except:
            pass
    elif key == ord('2'):  # 2 - тестовый скролл вверх
        try:
            pyautogui.scroll(scroll_distance)
            print(f"Тестовый скролл вверх: {scroll_distance}px")
        except:
            pass

    # Проверка закрытия окна
    if cv2.getWindowProperty("Hands Detection Test", cv2.WND_PROP_VISIBLE) < 1:
        break

cap.release()
cv2.destroyAllWindows()