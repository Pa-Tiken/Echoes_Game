"""
Echoes of the Forgotten - Враги
7 типов врагов с разными поведениями
"""


import pygame
import random
from entities import Actor
from constants import ГРАВИТАЦИЯ, МАКС_СКОРОСТЬ_ПАДЕНИЯ


class Enemy(Actor):
    """Базовый класс врага"""
    
    def __init__(self, x, y, enemy_type="skeleton_guard"):
        """Инициализация врага"""
        super().__init__(x, y, width=32, height=32)
        self.enemy_type = enemy_type
        self.max_hp = 2
        self.current_hp = self.max_hp
        self.damage = 1
        self.speed = 2.0
        
        # AI
        self.state = "patrol"
        self.detection_range = 150
        self.attack_range = 40
        self.attack_cooldown = 0
        self.attack_cooldown_max = 60
        self.patrol_distance = 100
        self.patrol_left = x - self.patrol_distance
        self.patrol_right = x + self.patrol_distance
        self.patrol_timer = random.randint(30, 120)
        
        # Дроп (по GDD v7.5)
        self.souls_min = 15
        self.souls_max = 50
        self.coins_min = 5
        self.coins_max = 30
        
        # Анимация
        self.animation_frame = 0
        self.animation_timer = 0
    
    def patrol(self):
        """Патруль"""
        if self.patrol_timer > 0:
            self.patrol_timer -= 1
        else:
            self.direction *= -1
            self.patrol_timer = random.randint(30, 120)
        
        self.velocity_x = self.speed * self.direction
    
    def chase(self, player):
        """Преследование игрока"""
        if player.x > self.x:
            self.direction = 1
            self.velocity_x = self.speed
        else:
            self.direction = -1
            self.velocity_x = -self.speed
        
        distance = abs(player.x - self.x)
        if distance < self.attack_range and abs(player.y - self.y) < 50:
            self.state = "attack"
    
    def attack(self, player):
        """Атаковать"""
        self.velocity_x = 0
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        else:
            distance = abs(player.x - self.x)
            vertical_distance = abs(player.y - self.y)
            
            if distance < self.attack_range and vertical_distance < 60:
                self.attack_cooldown = self.attack_cooldown_max
                return True
        
        return False
    
    def take_damage(self, amount):
        """Получить урон"""
        self.current_hp -= amount
        
        if self.current_hp <= 0:
            self.state = "dead"
            self.is_alive = False
    
    def drop_loot(self):
        """Дропнуть лут - Души по GDD v7.5"""
        souls = random.randint(self.souls_min, self.souls_max)
        coins = random.randint(self.coins_min, self.coins_max)
        exp = 0  # Souls используются как опыт напрямую
        return souls, coins, exp
    
    def apply_gravity(self):
        """Применить гравитацию"""
        self.velocity_y += ГРАВИТАЦИЯ
        
        if self.velocity_y > МАКС_СКОРОСТЬ_ПАДЕНИЯ:
            self.velocity_y = МАКС_СКОРОСТЬ_ПАДЕНИЯ
    
    def check_ground(self, platforms):
        """Проверить контакт с землей"""
        feet_rect = pygame.Rect(self.x + 2, self.y + self.height, self.width - 4, 4)
        
        for platform in platforms:
            if feet_rect.colliderect(platform.get_rect()):
                if self.velocity_y >= 0:
                    self.y = platform.y - self.height
                    self.velocity_y = 0
    
    def update(self, dt, player, platforms=None):
        """Обновить врага"""
        if platforms is None:
            platforms = []
        
        self.apply_gravity()
        self.apply_velocity()
        self.check_ground(platforms)
        
        distance_to_player = abs(player.x - self.x)
        
        if distance_to_player < self.detection_range and player.is_alive:
            self.state = "chase"
        else:
            self.state = "patrol"
        
        if self.state == "patrol":
            self.patrol()
        elif self.state == "chase":
            self.chase(player)
        elif self.state == "attack":
            self.attack(player)
    
    def draw(self, surface):
        """Отрисовать врага"""
        if self.enemy_type == "skeleton_guard":
            color = (150, 150, 150)
        elif self.enemy_type == "flying_spirit":
            color = (200, 150, 255)
        else:
            color = (200, 100, 100)
        
        pygame.draw.rect(surface, color, self.get_rect())
        pygame.draw.rect(surface, (255, 0, 0), self.get_rect(), 1)
        
        health_bar_width = 30
        health_bar_height = 3
        health_percent = max(0, self.current_hp / self.max_hp)
        
        pygame.draw.rect(surface, (255, 0, 0),
                        (self.x + 1, self.y - 5, health_bar_width, health_bar_height))
        pygame.draw.rect(surface, (0, 255, 0),
                        (self.x + 1, self.y - 5, health_bar_width * health_percent, health_bar_height))


class SkeletonGuard(Enemy):
    """Скелет-Страж - медленный враг с 15-50 Душ"""
    
    def __init__(self, x, y):
        super().__init__(x, y, "skeleton_guard")
        self.max_hp = 2
        self.current_hp = self.max_hp
        self.damage = 1
        self.speed = 2.0
        self.detection_range = 120
        
        # GDD v7.5: SkeletonGuard дропает 15-50 Душ
        self.souls_min = 15
        self.souls_max = 50
        self.coins_min = 5
        self.coins_max = 30


class FlyingSpirit(Enemy):
    """Летающий Дух - быстрый враг с 15-50 Душ"""
    
    def __init__(self, x, y):
        super().__init__(x, y, "flying_spirit")
        self.max_hp = 1
        self.current_hp = self.max_hp
        self.damage = 1
        self.speed = 3.5
        self.detection_range = 150
        
        # GDD v7.5: FlyingSpirit дропает 15-50 Душ
        self.souls_min = 15
        self.souls_max = 50
        self.coins_min = 5
        self.coins_max = 30


class ShadowBoss(Enemy):
    """Финальный босс - Король теней с 150-200 Душ"""
    
    def __init__(self, x: float, y: float):
        super().__init__(x, y, "shadow_boss")
        
        self.name = "Король теней"
        self.current_hp = 50
        self.max_hp = 50
        self.damage = 3
        self.speed = 1.5
        self.attack_range = 80
        self.attack_cooldown_max = 60
        
        # GDD v7.5: Boss дропает 150-200 Душ и 50-100 Медяков
        self.souls_min = 150
        self.souls_max = 200
        self.coins_min = 50
        self.coins_max = 100
    
    def drop_loot(self):
        """Босс дропает больше лута"""
        souls = random.randint(self.souls_min, self.souls_max)
        coins = random.randint(self.coins_min, self.coins_max)
        exp = 0  # Souls используются как опыт напрямую
        return souls, coins, exp
    
    def take_damage(self, amount: int):
        """Получить урон"""
        self.current_hp -= amount
        if self.current_hp <= 0:
            self.is_alive = False
            print(f"💀 {self.name} повержен!")