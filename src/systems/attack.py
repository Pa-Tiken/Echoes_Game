# src/systems/attack.py
import pygame
from src.core.settings import *

class Attack(pygame.sprite.Sprite):
    """
    Временный объект, представляющий хитбокс и визуализацию удара оружием.
    Существует только в момент атаки (ATTACK_DURATION).
    """
    def __init__(self, player_rect, direction, groups, damage, duration, size, color):
        super().__init__(groups)
        
        # Создаем прозрачную поверхность для рисования "взмаха"
        self.image = pygame.Surface(size, pygame.SRCALPHA) 
        
        # Рисуем "взмах" в виде треугольника/сектора
        w, h = size
        
        if direction == 1: # Вправо
            # Точки треугольника: от центра игрока (слева) к краям оружия (справа)
            points = [(0, h//2), (w, 0), (w, h)]
        else: # Влево
            # Точки треугольника: от центра игрока (справа) к краям оружия (слева)
            points = [(w, h//2), (0, 0), (0, h)]
            
        pygame.draw.polygon(self.image, color, points)
        
        # Устанавливаем прозрачность (немного просвечивает)
        self.image.set_alpha(180)
        
        self.rect = self.image.get_rect()
        
        # Позиционируем атаку относительно игрока
        if direction == 1: 
            self.rect.midleft = player_rect.midright
            self.rect.x -= 10 # Небольшое перекрытие с игроком
        else: 
            self.rect.midright = player_rect.midleft
            self.rect.x += 10
            
        self.damage = damage
        self.timer = duration # Время жизни объекта

    def update(self, dt):
        """Уменьшаем таймер жизни и удаляем объект."""
        self.timer -= dt
        if self.timer <= 0:
            self.kill()
        else:
            # Эффект исчезновения (Fade out)
            current_alpha = int(255 * (self.timer / ATTACK_DURATION))
            self.image.set_alpha(current_alpha)