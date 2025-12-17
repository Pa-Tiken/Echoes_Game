# src/systems/particles.py
import pygame
import random

class Particle(pygame.sprite.Sprite):
    """Одиночная частица (пыль, искра)."""
    def __init__(self, pos, groups, p_type='spark'):
        super().__init__(groups)
        self.p_type = p_type
        
        # [ИСПРАВЛЕНИЕ] Гарантируем наличие базовых атрибутов для камеры
        self.image = pygame.Surface((1, 1), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=pos)
        
        if self.p_type == 'spark':
            # Маленькая искра (для ударов, лечения)
            self.image = pygame.Surface((4, 4))
            self.image.fill('white')
            self.rect = self.image.get_rect(center=pos)
            self.direction = pygame.math.Vector2(random.uniform(-1, 1), random.uniform(-1, 1)).normalize()
            self.speed = random.randint(100, 300)
            self.timer = 0.3 
            self.color = 'gold'
            
        elif self.p_type == 'dust':
            # Пыль (бег, прыжки)
            size = random.randint(4, 8)
            self.image = pygame.Surface((size, size))
            self.image.fill('white')
            self.rect = self.image.get_rect(center=pos)
            self.direction = pygame.math.Vector2(random.uniform(-0.5, 0.5), random.uniform(-1, -0.5)).normalize()
            self.speed = random.randint(50, 100)
            self.timer = 0.4
            self.start_color = (200, 200, 200)
            self.life_duration = 0.4

        elif self.p_type == 'land':
            size = random.randint(6, 10)
            self.image = pygame.Surface((size, size))
            self.rect = self.image.get_rect(center=pos)
            self.direction = pygame.math.Vector2(random.uniform(-1, 1), random.uniform(-0.5, 0)).normalize()
            self.speed = random.randint(100, 200)
            self.timer = 0.5
            self.start_color = (220, 220, 220)
            self.life_duration = 0.5
            
        elif self.p_type == 'run':
            size = random.randint(3, 6)
            self.image = pygame.Surface((size, size))
            self.rect = self.image.get_rect(center=pos)
            self.direction = pygame.math.Vector2(random.uniform(-0.2, 0.2), random.uniform(-1, -0.5))
            self.speed = random.randint(20, 60)
            self.timer = 0.2
            self.start_color = (150, 150, 150)
            self.life_duration = 0.2

        elif self.p_type == 'wall':
            size = random.randint(3, 5)
            self.image = pygame.Surface((size, size))
            self.rect = self.image.get_rect(center=pos)
            self.direction = pygame.math.Vector2(random.uniform(-0.5, 0.5), -1)
            self.speed = random.randint(30, 80)
            self.timer = 0.3
            self.start_color = (100, 100, 100)
            self.life_duration = 0.3

        # Убеждаемся, что позиция установлена для Vector2 логики
        self.pos = pygame.math.Vector2(self.rect.center)
        if not hasattr(self, 'life_duration'):
            self.life_duration = self.timer

    def update(self, dt):
        """Обновление позиции и прозрачности."""
        
        self.pos += self.direction * self.speed * dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        
        self.timer -= dt
        if self.timer <= 0:
            self.kill()
        else:
            # Логика исчезновения (Fade out)
            life_ratio = self.timer / self.life_duration
            
            # Меняем прозрачность
            self.image.set_alpha(int(255 * life_ratio))
            
            # Для не-искр обновляем цвет (затемнение)
            if self.p_type != 'spark' and hasattr(self, 'start_color'):
                color_intensity = int(self.start_color[0] * life_ratio)
                self.image.fill((color_intensity, color_intensity, color_intensity))

class AfterImage(pygame.sprite.Sprite):
    """Эффект 'Эха' при рывке."""
    def __init__(self, player, groups):
        super().__init__(groups)
        self.image = player.image.copy()
        self.rect = player.rect.copy() #
        self.timer = 0.2 
        self.image.set_alpha(150)

        self.image.fill((100, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)

    def update(self, dt):
        self.timer -= dt
        if self.timer <= 0: self.kill()
        else:
            self.image.set_alpha(int(150 * (self.timer / 0.2)))