# src/systems/particles.py
import pygame
import random

class Particle(pygame.sprite.Sprite):
    def __init__(self, pos, groups, p_type='spark'):
        super().__init__(groups)
        self.p_type = p_type
        
        if self.p_type == 'spark':
            self.image = pygame.Surface((4, 4))
            self.image.fill('white')
            self.rect = self.image.get_rect(center=pos)
            self.direction = pygame.math.Vector2(random.uniform(-1, 1), random.uniform(-1, 1)).normalize()
            self.speed = random.randint(100, 300)
            self.timer = 0.3 # Время жизни (сек)
            self.color = 'gold'
            
        elif self.p_type == 'dust':
            size = random.randint(4, 8)
            self.image = pygame.Surface((size, size))
            self.image.fill('white') # Будем красить в update
            self.rect = self.image.get_rect(center=pos)
            self.direction = pygame.math.Vector2(random.uniform(-0.5, 0.5), random.uniform(-1, -0.5)).normalize()
            self.speed = random.randint(50, 100)
            self.timer = 0.4
            self.start_color = (200, 200, 200) # Светло-серый
            
        elif self.p_type == 'land':
            size = random.randint(6, 10)
            self.image = pygame.Surface((size, size))
            self.rect = self.image.get_rect(center=(pos[0], pos[1]))
            # Разлетаются в стороны и немного вверх
            self.direction = pygame.math.Vector2(random.uniform(-1, 1), random.uniform(-0.5, 0)).normalize()
            self.speed = random.randint(100, 200)
            self.timer = 0.5
            self.start_color = (220, 220, 220)
            
        elif self.p_type == 'run':
            size = random.randint(3, 6)
            self.image = pygame.Surface((size, size))
            self.rect = self.image.get_rect(center=pos)
            # Вылетают немного вверх и назад (направление зададим снаружи или случайно вверх)
            self.direction = pygame.math.Vector2(random.uniform(-0.2, 0.2), random.uniform(-1, -0.5))
            self.speed = random.randint(20, 60)
            self.timer = 0.2
            self.start_color = (150, 150, 150)

        elif self.p_type == 'wall':
            size = random.randint(3, 5)
            self.image = pygame.Surface((size, size))
            self.rect = self.image.get_rect(center=pos)
            # Падают вниз
            self.direction = pygame.math.Vector2(random.uniform(-0.5, 0.5), -1) # "Вверх" потому что частица вылетает из под ног, но визуально это пыль от трения
            self.speed = random.randint(30, 80)
            self.timer = 0.3
            self.start_color = (100, 100, 100)

        self.life_duration = self.timer

    def update(self, dt):
        self.timer -= dt
        if self.timer <= 0:
            self.kill()
        else:
            # Движение
            self.rect.x += self.direction.x * self.speed * dt
            self.rect.y += self.direction.y * self.speed * dt
            
            # Эффекты (прозрачность/цвет)
            life_ratio = self.timer / self.life_duration
            
            if self.p_type == 'spark':
                self.image.set_alpha(int(255 * life_ratio))
                # Если бы мы использовали спрайты, можно менять цвет через fill c флагом BLEND
                
            elif self.p_type in ('dust', 'land', 'run', 'wall'):
                # Уменьшение размера
                current_size = int(self.image.get_width() * life_ratio)
                if current_size <= 0: current_size = 1
                
                # Создаем новую поверхность (это затратно, но для прототипа OK)
                color_intensity = int(self.start_color[0] * life_ratio)
                color = (color_intensity, color_intensity, color_intensity)
                
                self.image.fill(color)
                self.image.set_alpha(int(255 * life_ratio))

class AfterImage(pygame.sprite.Sprite):
    def __init__(self, player, groups):
        super().__init__(groups)
        self.image = player.image.copy()
        self.rect = player.rect.copy()
        self.timer = 0.2 # Время исчезновения
        self.image.set_alpha(150)
        self.image.fill((100, 255, 255), special_flags=pygame.BLEND_RGBA_MULT) # Голубой тинт

    def update(self, dt):
        self.timer -= dt
        if self.timer <= 0:
            self.kill()
        else:
            alpha = int(150 * (self.timer / 0.2))
            self.image.set_alpha(alpha)