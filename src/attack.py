# src/attack.py
import pygame
from src.settings import *

class Attack(pygame.sprite.Sprite):
    def __init__(self, player_rect, direction, groups, damage):
        super().__init__(groups)
        
        # 1. Визуальное представление (красный квадрат для отладки)
        self.image = pygame.Surface((ATTACK_RANGE_X, ATTACK_RANGE_Y))
        self.image.fill('red')
        
        # 2. Позиция хитбокса
        # Хитбокс смещается вправо или влево от игрока
        x = player_rect.right if direction == 1 else player_rect.left - ATTACK_RANGE_X
        y = player_rect.centery - ATTACK_RANGE_Y / 2 # Центрируем по высоте игрока
        
        self.rect = self.image.get_rect(topleft=(x, y))
        
        # 3. Боевые параметры
        self.damage = damage
        self.lifetime = ATTACK_DURATION
        
    def update(self, dt):
        # Таймер жизни хитбокса
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill() # Удалить спрайт из всех групп