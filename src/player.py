"""
Echoes of the Forgotten - Персонаж игрока
Управление движением, прыжками, атаками и здоровьем
"""

import pygame
from entities import Actor
from constants import (
    ГРАВИТАЦИЯ, СИЛА_ПРЫЖКА, МАКС_СКОРОСТЬ_ПАДЕНИЯ,
    СКОРОСТЬ_ПЕРСОНАЖА, БАЗОВЫЙ_УРОН, НАЧАЛЬНОЕ_КОЛИЧЕСТВО_СВЕЧЕЙ
)
from systems.health import HealthSystem
from systems.inventory import Inventory
from systems.progression import ProgressionSystem


class Player(Actor):
    """Главный персонаж игрока"""
    
    def __init__(self, x, y):
        """Инициализация персонажа
        
        Args:
            x: Начальная позиция X
            y: Начальная позиция Y
        """
        super().__init__(x, y, width=32, height=48)
        self.speed = СКОРОСТЬ_ПЕРСОНАЖА
        self.max_fall_speed = МАКС_СКОРОСТЬ_ПАДЕНИЯ
        
        # Прыжки
        self.is_jumping = False
        self.is_double_jump_available = False
        self.can_jump_again = False
        self.jump_power = СИЛА_ПРЫЖКА
        
        # Перекат
        self.is_rolling = False
        self.roll_timer = 0
        self.roll_duration = 30
        self.roll_direction = 1
        self.roll_speed = 8.0
        
        # Рывок (Dash)
        self.can_dash = False
        self.is_dashing = False
        self.dash_timer = 0
        self.dash_duration = 10
        self.dash_speed = 12.0
        self.dash_cooldown = 0
        self.dash_cooldown_max = 60
        
        # Боевые характеристики
        self.base_damage = БАЗОВЫЙ_УРОН
        self.total_damage = self.base_damage
        self.is_attacking = False
        self.attack_timer = 0
        self.attack_duration = 15
        self.attack_range = 40
        self.attack_cooldown = 0
        self.attack_cooldown_max = 30
        
        # Системы
        self.health_system = HealthSystem(НАЧАЛЬНОЕ_КОЛИЧЕСТВО_СВЕЧЕЙ)
        self.inventory = Inventory()
        self.progression = ProgressionSystem()

        # Здоровье (свойства для совместимости)
        self.is_invincible = False
        self.invincible_timer = 0
        self.invincible_duration = 120
        
        # Анимация
        self.animation_frame = 0
        self.animation_timer = 0
        self.current_animation = "idle"
        
        # Дебафы
        self.active_debuffs = []
        
        print(f"✅ Персонаж создан на позиции ({x}, {y})")
        print(f"   {self.health_system.debug_info()}")
    
    @property
    def current_hp(self):
        """Получить текущее здоровье"""
        return self.health_system.total_hp
    
    @property
    def max_hp(self):
        """Получить максимальное здоровье"""
        return self.health_system.max_hp
    
    @property
    def current_candles(self):
        """Получить текущее количество свечей"""
        return self.health_system.current_candles
    
    @property
    def max_candles(self):
        """Получить максимальное количество свечей"""
        return self.health_system.max_candles
    
    def handle_input(self, keys):
        """Обработка ввода игрока
        
        Args:
            keys: Нажатые клавиши
        """
        # Движение влево-вправо
        if keys[pygame.K_LEFT]:
            self.velocity_x = -self.speed
            self.direction = -1
        elif keys[pygame.K_RIGHT]:
            self.velocity_x = self.speed
            self.direction = 1
        else:
            self.velocity_x = 0
        
        # Прыжок
        if keys[pygame.K_SPACE] and not self.is_jumping:
            self.jump()
    
    def jump(self):
        """Прыгнуть"""
        if not self.is_jumping:
            self.is_jumping = True
            self.velocity_y = self.jump_power
            self.can_jump_again = self.is_double_jump_available
            self.current_animation = "jump"
    
    def double_jump(self):
        """Второй прыжок"""
        if self.can_jump_again and self.is_double_jump_available:
            self.can_jump_again = False
            self.velocity_y = self.jump_power
            self.current_animation = "jump"
    
    def apply_gravity(self):
        """Применить гравитацию"""
        self.velocity_y += ГРАВИТАЦИЯ
        
        if self.velocity_y > self.max_fall_speed:
            self.velocity_y = self.max_fall_speed
    
    def check_ground(self, platforms):
        """Проверить контакт с землей
        
        Args:
            platforms: Список платформ
        """
        feet_rect = pygame.Rect(self.x + 4, self.y + self.height, self.width - 8, 4)
        
        for platform in platforms:
            if feet_rect.colliderect(platform.get_rect()):
                if self.velocity_y >= 0:
                    self.y = platform.y - self.height
                    self.velocity_y = 0
                    self.is_jumping = False
                    self.can_jump_again = self.is_double_jump_available
                    self.current_animation = "idle"
    
    def update(self, dt, platforms=None):
        """Обновить персонажа
        
        Args:
            dt: Дельта-время
            platforms: Список платформ для коллизии
        """
        if platforms is None:
            platforms = []
        
        # Обновляем системы
        self.health_system.update(dt)
        
        # Применяем гравитацию
        self.apply_gravity()
        
        # Применяем скорость
        self.apply_velocity()
        
        # Проверяем землю
        self.check_ground(platforms)
        
        # Обновляем таймеры
        if self.is_invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.is_invincible = False
        
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1
        
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
    
    def take_damage(self, amount):
        """Получить урон
        
        Args:
            amount: Количество урона
        """
        if not self.is_invincible:
            is_dead = self.health_system.take_damage(amount)
            self.is_invincible = True
            self.invincible_timer = self.invincible_duration
            self.current_animation = "hurt"
            
            if is_dead:
                self.is_alive = False
                print("💀 Персонаж мёртв!")
            
            print(f"💔 Получен урон {amount}! {self.health_system.debug_info()}")
    
    def heal(self, amount):
        """Восстановить здоровье
        
        Args:
            amount: Количество исцеления
        """
        self.health_system.heal(amount)
        print(f"💚 Исцелено {amount} HP! {self.health_system.debug_info()}")
    
    def gain_experience(self, amount: int):
        """Получить опыт
        Args:
            amount: Количество опыта
        """
        leveled_up = self.progression.add_experience(amount)
        print(f"⭐ +{amount} опыта! {self.progression.debug_info()}")
        
        if leveled_up:
            # Пока просто выводим сообщение.
            # Позже здесь сделаем выбор: +Свеча или +Боевой Навык.
            print("⬆️ Новый уровень!")

    def draw(self, surface):
        """Отрисовать персонажа"""
        # Цвет персонажа зависит от состояния
        if self.is_invincible and self.invincible_timer % 10 < 5:
            color = (150, 200, 255)
        else:
            color = (100, 150, 200)
        
        # Рисуем тело
        pygame.draw.rect(surface, color, self.get_rect())
        
        # Рисуем контур
        pygame.draw.rect(surface, (255, 255, 255), self.get_rect(), 2)
        
        # Рисуем глаза
        eye_left = self.x + 10 + (self.direction + 1) * 3
        eye_y = self.y + 12
        pygame.draw.circle(surface, (0, 0, 0), (eye_left, eye_y), 2)
        pygame.draw.circle(surface, (0, 0, 0), (eye_left + 12, eye_y), 2)
