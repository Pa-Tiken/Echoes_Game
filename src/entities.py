"""
Echoes of the Forgotten - Базовая сущность
Родительский класс для всех игровых объектов
"""

import pygame
from abc import ABC, abstractmethod


class Entity(ABC):
    """Базовый класс для всех игровых объектов"""
    
    def __init__(self, x, y, width, height):
        """Инициализация сущности
        
        Args:
            x: Позиция по X
            y: Позиция по Y
            width: Ширина
            height: Высота
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect(x, y, width, height)
        self.active = True
    
    @abstractmethod
    def update(self, dt):
        """Обновить состояние сущности
        
        Args:
            dt: Дельта-время
        """
        pass
    
    @abstractmethod
    def draw(self, surface):
        """Отрисовать сущность
        
        Args:
            surface: Поверхность для отрисовки
        """
        pass
    
    def get_rect(self):
        """Получить прямоугольник коллизии"""
        self.rect.x = self.x
        self.rect.y = self.y
        return self.rect
    
    def collides_with(self, other):
        """Проверить столкновение с другой сущностью
        
        Args:
            other: Другая сущность
            
        Returns:
            True если есть столкновение
        """
        return self.get_rect().colliderect(other.get_rect())
    
    def is_on_screen(self, screen_width, screen_height, camera_x=0, camera_y=0):
        """Проверить видимость на экране (Frustum Culling)
        
        Args:
            screen_width: Ширина экрана
            screen_height: Высота экрана
            camera_x: Позиция камеры X
            camera_y: Позиция камеры Y
            
        Returns:
            True если объект видим
        """
        return (self.x + self.width > camera_x and 
                self.x < camera_x + screen_width and
                self.y + self.height > camera_y and
                self.y < camera_y + screen_height)


class Actor(Entity):
    """Подвижные объекты (персонаж, враги, боссы)"""
    
    def __init__(self, x, y, width, height):
        """Инициализация подвижной сущности"""
        super().__init__(x, y, width, height)
        self.velocity_x = 0
        self.velocity_y = 0
        self.speed = 5.0
        self.direction = 1  # 1 = вправо, -1 = влево
        self.is_alive = True
    
    def move(self, dx, dy):
        """Переместить объект
        
        Args:
            dx: Изменение X
            dy: Изменение Y
        """
        self.x += dx
        self.y += dy
    
    def apply_velocity(self):
        """Применить скорость к позиции"""
        self.x += self.velocity_x
        self.y += self.velocity_y
    
    def stop_velocity(self):
        """Остановить движение"""
        self.velocity_x = 0
        self.velocity_y = 0


class Platform(Entity):
    """Неподвижная платформа"""
    
    def __init__(self, x, y, width, height, color=(100, 100, 100)):
        """Инициализация платформы"""
        super().__init__(x, y, width, height)
        self.color = color
    
    def update(self, dt):
        """Платформы не обновляются"""
        pass
    
    def draw(self, surface):
        """Отрисовать платформу"""
        pygame.draw.rect(surface, self.color, self.get_rect())
        pygame.draw.rect(surface, (255, 255, 255), self.get_rect(), 1)


class Hazard(Entity):
    """Опасность (шипы, лава и т.д.)"""
    
    def __init__(self, x, y, width, height, hazard_type="spikes"):
        """Инициализация опасности
        
        Args:
            hazard_type: Тип опасности (spikes, lava, etc)
        """
        super().__init__(x, y, width, height)
        self.hazard_type = hazard_type
        self.damage = 1
    
    def update(self, dt):
        """Опасности не обновляются"""
        pass
    
    def draw(self, surface):
        """Отрисовать опасность"""
        if self.hazard_type == "spikes":
            # Рисуем шипы
            color = (200, 50, 50)
        elif self.hazard_type == "lava":
            # Рисуем лаву
            color = (255, 100, 0)
        else:
            color = (150, 0, 150)
        
        pygame.draw.rect(surface, color, self.get_rect())
        pygame.draw.rect(surface, (255, 0, 0), self.get_rect(), 2)