# src/systems/attack.py
import pygame
from src.core.settings import *

class Attack(pygame.sprite.Sprite):
    def __init__(self, player_rect, direction, groups, damage, duration, size, color):
        super().__init__(groups)
        
        # [GDD] Размер и цвет зависят от типа оружия
        self.image = pygame.Surface(size)
        self.image.fill(color)
        self.image.set_alpha(150) 
        
        self.rect = self.image.get_rect()
        
        # Позиционирование с учетом размера оружия
        if direction == 1: 
            self.rect.midleft = player_rect.midright
            # Небольшая коррекция, чтобы хитбокс не "висел" далеко, если оружие короткое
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