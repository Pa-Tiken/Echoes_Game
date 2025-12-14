# src/traps.py
import pygame
from src.core.settings import *

class Trap(pygame.sprite.Sprite):
    def __init__(self, pos, groups, trap_type='spikes'):
        super().__init__(groups)
        self.trap_type = trap_type
        
        if self.trap_type == 'spikes':
            # Рисуем треугольники (шипы)
            self.image = pygame.Surface((TILE_SIZE, TILE_SIZE // 2), pygame.SRCALPHA)
            # Рисуем 4 шипа
            w = TILE_SIZE // 4
            h = TILE_SIZE // 2
            for i in range(4):
                p1 = (i * w, h)
                p2 = (i * w + w // 2, 0)
                p3 = ((i + 1) * w, h)
                pygame.draw.polygon(self.image, '#AAAAAA', [p1, p2, p3])
            
            # Смещаем вниз клетки, так как шипы обычно на полу
            self.rect = self.image.get_rect(bottomleft=(pos[0], pos[1] + TILE_SIZE))
            
            # Хитбокс чуть меньше, чтобы было честно
            self.hitbox = self.rect.inflate(-10, -10)
            self.damage = 1