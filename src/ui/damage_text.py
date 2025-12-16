# src/ui/damage_text.py
import pygame
import random
from src.core.settings import UI_FONT

class DamageText(pygame.sprite.Sprite):
    def __init__(self, pos, value, groups, type='damage'):
        super().__init__(groups)
        
        # Настройки шрифта
        self.font = pygame.font.Font(UI_FONT, 20) 
        
        # Цвет и текст в зависимости от типа
        if type == 'damage':
            color = 'white'
            text = str(int(value))
            if value > 3: # Критический/Сильный удар
                color = '#FFD700' # Золотой
                self.font = pygame.font.Font(UI_FONT, 26) # Покрупнее
                text = f"{int(value)}!"
        elif type == 'heal':
            color = '#00FF00' # Зеленый
            text = f"+{int(value)}"
        elif type == 'miss':
            color = 'gray'
            text = "Miss"
            
        self.image = self.font.render(text, True, color)
        # Добавляем обводку (тень) для читаемости
        self.stroke = self.font.render(text, True, 'black')
        
        # Создаем поверхность с учетом тени
        final_surf = pygame.Surface((self.image.get_width() + 2, self.image.get_height() + 2), pygame.SRCALPHA)
        final_surf.blit(self.stroke, (2, 2))
        final_surf.blit(self.image, (0, 0))
        self.image = final_surf
        
        self.rect = self.image.get_rect(center=pos)
        
        # Физика "подскока"
        self.pos = pygame.math.Vector2(self.rect.topleft)
        # Случайный разброс по горизонтали и движение вверх
        self.direction = pygame.math.Vector2(random.uniform(-1, 1), -3)
        self.speed = 2
        self.alpha = 255
        self.timer = 0.8 # Время жизни

    def update(self, dt):
        # Движение
        self.pos += self.direction * self.speed
        self.rect.topleft = self.pos
        
        # Замедление движения вверх (как гравитация для текста)
        self.direction.y += dt * 5 
        
        # Исчезновение
        self.timer -= dt
        if self.timer <= 0:
            self.kill()
        else:
            # Fade out в конце жизни
            if self.timer < 0.3:
                self.alpha = int(255 * (self.timer / 0.3))
                self.image.set_alpha(self.alpha)