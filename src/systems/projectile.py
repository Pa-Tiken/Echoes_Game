# src/systems/projectile.py
import pygame
from src.core.settings import *

class Projectile(pygame.sprite.Sprite):
    """
    Класс для всех летящих объектов (магия игрока, выстрелы врагов).
    """
    def __init__(self, pos, direction, groups, obstacles, damage=1, speed=300, color='cyan', owner_type='enemy'):
        super().__init__(groups)
        
        # Рисуем круглый снаряд с обводкой
        self.image = pygame.Surface((14, 14), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (7, 7), 6)
        pygame.draw.circle(self.image, 'white', (7, 7), 6, 1) # Белая обводка
        
        self.rect = self.image.get_rect(center=pos)
        
        # Нормализация вектора направления
        if direction.length() == 0: self.direction = pygame.math.Vector2(1, 0)
        else: self.direction = direction.normalize()
            
        self.pos = pygame.math.Vector2(self.rect.center)
        self.speed = speed
        self.damage = damage
        self.obstacles = obstacles # Группа стен для проверки столкновений
        self.timer = 4.0 # Максимальное время жизни (если улетит в пустоту)
        self.owner_type = owner_type # 'player' или 'enemy' (чтобы не бить своих)

    def update(self, dt):
        """Движение и проверка коллизий со стенами."""
        self.pos += self.direction * self.speed * dt
        self.rect.center = round(self.pos.x), round(self.pos.y)
        
        # Удаление по таймеру
        self.timer -= dt
        if self.timer <= 0: self.kill()
            
        # Удаление при ударе о стену
        if pygame.sprite.spritecollide(self, self.obstacles, False):
            self.kill()