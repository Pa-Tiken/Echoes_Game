# src/world/background.py
import pygame
import random
from src.core.settings import *

class ParallaxLayer:
    """Один слой фона с эффектом параллакса."""
    def __init__(self, count, speed_factor, color, size_range):
        self.speed_factor = speed_factor # Чем меньше, тем дальше кажется слой
        self.color = color
        self.objects = []
        self.display_surface = pygame.display.get_surface()
        
        # Генерация "звезд" или частиц фона
        for _ in range(count):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(*size_range)
            self.objects.append([x, y, size])

    def draw(self, camera_offset):
        """
        Отрисовка с учетом смещения камеры.
        Используется техника "зацикливания" координат, чтобы фон был бесконечным.
        """
        # Рассчитываем смещение слоя (оно меньше, чем у камеры)
        shift_x = (camera_offset.x * self.speed_factor) % SCREEN_WIDTH
        shift_y = (camera_offset.y * self.speed_factor) % SCREEN_HEIGHT
        
        for obj in self.objects:
            # Вычисляем позицию на экране
            draw_x = (obj[0] - shift_x) 
            draw_y = (obj[1] - shift_y)
            
            # Если ушло за левый край, рисуем справа (и наоборот)
            if draw_x < 0: draw_x += SCREEN_WIDTH
            if draw_y < 0: draw_y += SCREEN_HEIGHT
            
            pygame.draw.circle(self.display_surface, self.color, (draw_x, draw_y), obj[2])

class Background:
    """Менеджер слоев фона."""
    def __init__(self):
        # 3 слоя с разной скоростью и размером частиц
        self.layer1 = ParallaxLayer(count=100, speed_factor=0.1, color='#2a2a2a', size_range=(1, 2))
        self.layer2 = ParallaxLayer(count=50, speed_factor=0.3, color='#3a3a3a', size_range=(2, 3))
        self.layer3 = ParallaxLayer(count=20, speed_factor=0.6, color='#4a4a4a', size_range=(3, 5))

    def draw(self, camera_offset):
        # Рисуем от дальнего к ближнему
        self.layer1.draw(camera_offset)
        self.layer2.draw(camera_offset)
        self.layer3.draw(camera_offset)