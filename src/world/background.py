# src/background.py
import pygame
import random
from src.core.settings import *

class ParallaxLayer:
    def __init__(self, count, speed_factor, color, size_range):
        self.speed_factor = speed_factor # 0.1 = далеко, 0.5 = близко
        self.color = color
        self.objects = []
        
        # Генерируем случайные частицы фона (звезды/пылинки)
        # Генерируем их в области, превышающей экран, чтобы при движении они не кончались сразу
        # Но для бесконечности используем технику "зацикливания"
        self.display_surface = pygame.display.get_surface()
        self.screen_w = SCREEN_WIDTH
        self.screen_h = SCREEN_HEIGHT
        
        # Создаем объекты: [x, y, radius]
        # Разбрасываем их по расширенной области мира (условно)
        # Для простоты сделаем их привязанными к экрану с циклическим сдвигом
        for _ in range(count):
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(*size_range)
            self.objects.append([x, y, size])

    def draw(self, camera_offset):
        # camera_offset - это вектор смещения камеры (camera.offset)
        
        for obj in self.objects:
            # Вычисляем смещение для этого слоя
            # Чем меньше speed_factor, тем меньше объект сдвигается -> кажется, что он дальше
            shift_x = (camera_offset.x * self.speed_factor) % SCREEN_WIDTH
            shift_y = (camera_offset.y * self.speed_factor) % SCREEN_HEIGHT
            
            # Реальная позиция на экране = Исходная - Смещение
            # Добавляем SCREEN_WIDTH, чтобы при уходе влево объект появлялся справа
            draw_x = (obj[0] - shift_x) 
            draw_y = (obj[1] - shift_y)
            
            # Коррекция зацикливания
            if draw_x < 0: draw_x += SCREEN_WIDTH
            if draw_y < 0: draw_y += SCREEN_HEIGHT
            
            pygame.draw.circle(self.display_surface, self.color, (draw_x, draw_y), obj[2])

class Background:
    def __init__(self):
        # 3 Слоя глубины
        # 1. Дальний (Почти не движется, мелкие тусклые точки)
        self.layer1 = ParallaxLayer(count=100, speed_factor=0.1, color='#2a2a2a', size_range=(1, 2))
        
        # 2. Средний (Движется чуть быстрее)
        self.layer2 = ParallaxLayer(count=50, speed_factor=0.3, color='#3a3a3a', size_range=(2, 4))
        
        # 3. Ближний (Еще быстрее, крупные "хлопья")
        self.layer3 = ParallaxLayer(count=20, speed_factor=0.6, color='#4a4a4a', size_range=(4, 6))

    def draw(self, camera_offset):
        # Рисуем от дальнего к ближнему
        self.layer1.draw(camera_offset)
        self.layer2.draw(camera_offset)
        self.layer3.draw(camera_offset)