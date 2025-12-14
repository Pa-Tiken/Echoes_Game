# src/attack.py
import pygame
from src.core.settings import *

class Attack(pygame.sprite.Sprite):
    def __init__(self, player_rect, direction, groups, damage):
        super().__init__(groups)
        
        # Используем переменные из settings.py (теперь они там есть)
        self.image = pygame.Surface((ATTACK_RANGE_X, ATTACK_RANGE_Y))
        self.image.fill('red')
        self.image.set_alpha(100) 
        
        self.rect = self.image.get_rect()
        
        # Позиционирование
        if direction == 1: 
            self.rect.midleft = player_rect.midright
        else: 
            self.rect.midright = player_rect.midleft
            
        self.damage = damage
        self.timer = ATTACK_DURATION # Инициализируем таймер
        
    def update(self, dt):
        # Используем self.timer, а не self.lifetime
        self.timer -= dt
        if self.timer <= 0:
            self.kill()