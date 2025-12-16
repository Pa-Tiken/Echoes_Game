# src/world/objects.py
import pygame
from src.core.settings import *

class Tile(pygame.sprite.Sprite):
    """Базовый блок стены/пола."""
    def __init__(self, pos, size, groups):
        super().__init__(groups)
        self.image = pygame.Surface((size, size))
        self.image.fill(COLOR_GROUND)
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-4, -4)

class Trap(pygame.sprite.Sprite):
    """Ловушка (шипы)."""
    def __init__(self, pos, groups, trap_type='spikes'):
        super().__init__(groups)
        self.trap_type = trap_type
        if self.trap_type == 'spikes':
            self.image = pygame.Surface((TILE_SIZE, TILE_SIZE // 2), pygame.SRCALPHA)
            w = TILE_SIZE // 4; h = TILE_SIZE // 2
            # Рисуем 4 треугольника (шипа)
            for i in range(4):
                pygame.draw.polygon(self.image, '#AAAAAA', [(i*w, h), (i*w+w//2, 0), ((i+1)*w, h)])
            
            # Смещаем вниз тайла
            self.rect = self.image.get_rect(bottomleft=(pos[0], pos[1] + TILE_SIZE))
            self.hitbox = self.rect.inflate(-10, -10)
            self.damage = 1

class Bonfire(pygame.sprite.Sprite): 
    """Костер (точка сохранения и восстановления)."""
    def __init__(self, pos, groups):
        super().__init__(groups)
        self.image = pygame.Surface((48, 64), pygame.SRCALPHA)
        # Простая графика костра
        pygame.draw.ellipse(self.image, '#444444', (4, 50, 40, 14)) # Угли
        pygame.draw.polygon(self.image, '#FF4500', [(24, 0), (48, 40), (24, 64), (0, 40)]) # Огонь
        pygame.draw.circle(self.image, '#FFA500', (24, 40), 10) # Центр
        
        self.rect = self.image.get_rect(bottomleft=pos)
        self.active = False
        self.timer = 0

    def activate(self):
        """Активация с задержкой (чтобы не спамить лечение)."""
        if not self.active:
            self.active = True
            self.timer = 3000 # Костер активен 3 секунды
            return True
        return False

    def update(self, dt):
        if self.active:
            self.timer -= dt * 1000
            if self.timer <= 0:
                self.active = False

class Transition(pygame.sprite.Sprite):
    """Невидимая зона перехода на другой уровень."""
    def __init__(self, pos, size, target_level, groups):
        super().__init__(groups)
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        self.image.fill((0, 0, 255, 100)) # Полупрозрачный синий (для отладки виден)
        self.rect = self.image.get_rect(topleft=pos)
        self.target_level = target_level