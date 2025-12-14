# src/checkpoint.py
import pygame
from src.core.settings import *

class Checkpoint(pygame.sprite.Sprite):
    def __init__(self, pos, groups):
        super().__init__(groups)
        # Визуально - высокий столб света / арка
        self.image = pygame.Surface((40, 120))
        self.image.fill('#FFD700') # Золотой цвет
        self.image.set_alpha(150)  # Полупрозрачность (свет)
        self.rect = self.image.get_rect(bottomleft=pos)
        self.active = False # Активирован ли сейчас

    def activate(self):
        """Визуальный эффект активации"""
        self.active = True
        self.image.set_alpha(255) # Становится ярче
        print("--- ЧЕРТОГ СВЕТА: Прогресс сохранен, Свечи восстановлены ---")