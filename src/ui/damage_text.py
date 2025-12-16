# src/ui/damage_text.py
import pygame
import random
from src.core.settings import UI_FONT

class DamageText(pygame.sprite.Sprite):
    """
    Класс для отображения всплывающих чисел урона, лечения или промахов.
    Текст появляется, подпрыгивает и исчезает.
    """
    def __init__(self, pos, value, groups, type='damage'):
        super().__init__(groups)
        
        # Шрифт чуть больше стандартного для читаемости
        self.font = pygame.font.Font(UI_FONT, 20) 
        
        # Настройка цвета и текста в зависимости от типа события
        if type == 'damage':
            color = 'white'
            text = str(int(value))
            # Критический урон (или просто большой) выделяем золотым и размером
            if value > 3: 
                color = '#FFD700' 
                self.font = pygame.font.Font(UI_FONT, 26) 
                text = f"{int(value)}!"
        elif type == 'heal':
            color = '#00FF00'
            # Обработка лечения: может быть числом или строкой "RESTORED"
            if isinstance(value, (int, float)):
                text = f"+{int(value)}"
            else:
                text = str(value) 
        elif type == 'miss':
            color = 'gray'
            text = "Miss"
            
        # Рендеринг основного текста
        self.image = self.font.render(text, True, color)
        
        # Создание черной обводки (тени) для контраста на любом фоне
        self.stroke = self.font.render(text, True, 'black')
        
        # Собираем итоговую поверхность: тень со смещением + текст
        final_surf = pygame.Surface((self.image.get_width() + 2, self.image.get_height() + 2), pygame.SRCALPHA)
        final_surf.blit(self.stroke, (2, 2))
        final_surf.blit(self.image, (0, 0))
        self.image = final_surf
        
        self.rect = self.image.get_rect(center=pos)
        
        # Физика "подскока"
        self.pos = pygame.math.Vector2(self.rect.topleft)
        # Случайный разброс по горизонтали и начальный импульс вверх
        self.direction = pygame.math.Vector2(random.uniform(-1, 1), -3)
        self.speed = 2
        self.alpha = 255
        self.timer = 0.8 # Время жизни текста (секунды)

    def update(self, dt):
        """Обновление позиции и прозрачности."""
        # Движение
        self.pos += self.direction * self.speed
        self.rect.topleft = self.pos
        
        # Эмуляция гравитации: замедление движения вверх и начало падения
        if self.timer < 0.4:
            self.direction.y += dt * 5
            
        self.timer -= dt
        if self.timer <= 0:
            self.kill()
        else:
            # Плавное исчезновение (Fade out)
            if self.timer < 0.3:
                self.alpha -= 10
                self.image.set_alpha(max(0, self.alpha))