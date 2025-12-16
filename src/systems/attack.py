# src/systems/attack.py
import pygame
from src.core.settings import *

class Attack(pygame.sprite.Sprite):
    def __init__(self, player_rect, direction, groups, damage, duration, size, color):
        super().__init__(groups)
        
        # [НОВОЕ] Визуализация "Слэша" вместо квадрата
        self.image = pygame.Surface(size, pygame.SRCALPHA) # Прозрачный фон
        
        # Рисуем "взмах" (треугольник/сектор)
        w, h = size
        
        if direction == 1: # Вправо
            # Треугольник: от (0, center) к (width, 0) и (width, height)
            points = [(0, h//2), (w, 0), (w, h)]
        else: # Влево
            # Треугольник: от (width, center) к (0, 0) и (0, height)
            points = [(w, h//2), (0, 0), (0, h)]
            
        pygame.draw.polygon(self.image, color, points)
        
        # Делаем чуть прозрачным
        self.image.set_alpha(180)
        
        self.rect = self.image.get_rect()
        
        if direction == 1: 
            self.rect.midleft = player_rect.midright
            self.rect.x -= 10 
        else: 
            self.rect.midright = player_rect.midleft
            self.rect.x += 10
            
        self.damage = damage
        self.timer = duration
        
    def update(self, dt):
        self.timer -= dt
        if self.timer <= 0:
            self.kill()
        else:
            # [НОВОЕ] Эффект исчезновения (Fade out)
            # Чем меньше времени осталось, тем прозрачнее
            alpha = int(180 * (self.timer / 0.1)) # 0.1 = ATTACK_DURATION
            self.image.set_alpha(alpha)