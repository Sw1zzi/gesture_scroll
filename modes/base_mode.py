# modes/base_mode.py
from abc import ABC, abstractmethod


class BaseMode(ABC):
    """Базовый класс для всех режимов"""

    def __init__(self):
        self.name = "Базовый режим"
        self.app = None  # Ссылка на основное приложение

    @abstractmethod
    def process_gestures(self, gestures):
        """Обработать жесты"""
        pass

    @abstractmethod
    def run(self):
        """Запустить режим"""
        pass