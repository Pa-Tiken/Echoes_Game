# src/particles.py
import pygame
import random
from src.core.settings import *

class Particle(pygame.sprite.Sprite):
    def __init__(self, pos, groups, p_type='spark'):
        super().__init__(groups)
        self.p_type = p_type
        
        if self.p_type == 'spark':
            self.image = pygame.Surface((10, 10)) # Чуть больше размер
            self.image.fill('yellow') # Яркий цвет
            self.lifetime = 0.4
            self.speed = random.randint(200, 400)
            self.direction = pygame.math.Vector2(random.uniform(-1, 1), random.uniform(-1, 1))
            if self.direction.length() > 0:
                self.direction = self.direction.normalize()
            
        elif self.p_type == 'dust':
            self.image = pygame.Surface((12, 6))
            self.image.fill('white') # Белая пыль
            self.lifetime = 0.3
            self.speed = 50
            self.direction = pygame.math.Vector2(0, -1) 
            
        self.rect = self.image.get_rect(center=pos)
        self.pos = pygame.math.Vector2(self.rect.center)
        self.timer = self.lifetime

    def update(self, dt):
        self.timer -= dt
        if self.timer <= 0:
            self.kill()
        else:
            self.pos += self.direction * self.speed * dt
            self.rect.center = round(self.pos.x), round(self.pos.y)
            
            # Эффект исчезновения (простое уменьшение прозрачности)
            alpha = int(255 * (self.timer / self.lifetime))
            self.image.set_alpha(alpha)

class AfterImage(pygame.sprite.Sprite):
    """Эхо игрока при рывке"""
    def __init__(self, player, groups):
        super().__init__(groups)
        # Просто копируем изображение
        self.image = player.image.copy()
        
        # Делаем его голубоватым (заливаем цветом с флагом MULT, сохраняя форму)
        # Если это просто квадрат, он станет голубым. Если спрайт - затонируется.
        tint_surf = pygame.Surface(self.image.get_size())
        tint_surf.fill((100, 200, 255)) 
        self.image.blit(tint_surf, (0, 0), special_flags=pygame.BLEND_MULT)
        
        self.rect = self.image.get_rect(topleft=player.rect.topleft)
        
        self.lifetime = 0.3 # Время жизни эха
        self.timer = self.lifetime
        self.start_alpha = 180 # Начальная прозрачность

    def update(self, dt):
        self.timer -= dt
        if self.timer <= 0:
            self.kill()
        else:
            # Линейное затухание
            ratio = self.timer / self.lifetime
            current_alpha = int(self.start_alpha * ratio)
            self.image.set_alpha(current_alpha)