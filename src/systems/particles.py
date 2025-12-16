# src/systems/particles.py
import pygame
import random

class Particle(pygame.sprite.Sprite):
    """Одиночная частица (пыль, искра)."""
    def __init__(self, pos, groups, p_type='spark'):
        super().__init__(groups)
        self.p_type = p_type
        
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

    def update(self, dt):
        """Обновление позиции и прозрачности."""
        self.pos = pygame.math.Vector2(self.rect.center)
        self.pos += self.direction * self.speed * dt
        self.rect.center = self.pos
        
        self.timer -= dt
        if self.timer <= 0:
            self.kill()
        else:
            # Логика исчезновения (Fade out)
            if hasattr(self, 'life_duration'):
                life_ratio = self.timer / self.life_duration
            else: 
                life_ratio = self.timer / 0.3
            
            # Меняем прозрачность
            self.image.set_alpha(int(255 * life_ratio))

class AfterImage(pygame.sprite.Sprite):
    """Эффект 'Эха' при рывке (статичная копия спрайта игрока)."""
    def __init__(self, player, groups):
        super().__init__(groups)
        self.image = player.image.copy()
        self.rect = player.rect.copy()
        self.timer = 0.2 
        self.image.set_alpha(150)
        # Подкрашиваем в голубой (Cyan)
        self.image.fill((100, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)

    def update(self, dt):
        self.timer -= dt
        if self.timer <= 0: self.kill()
        else:
            self.image.set_alpha(int(150 * (self.timer / 0.2)))