# src/items/item.py
import pygame
import math 
from src.core.settings import TILE_SIZE

class Item:
    """Базовый класс данных предмета (не спрайт)."""
    def __init__(self, name, description, cost, item_type='misc', effect=None):
        self.name = name
        self.description = description
        self.cost = cost
        self.item_type = item_type # 'consumable', 'ability', 'quest', 'misc'
        self.effect = effect
        
    def __repr__(self):
        return f"{self.name} ({self.item_type})"

class Pickup(pygame.sprite.Sprite):
    """Спрайт предмета, лежащего на земле."""
    def __init__(self, pos, groups, item_data, item_type='item', uid=None):
        super().__init__(groups)
        self.image = pygame.Surface((32, 32))
        
        # Цветовое кодирование типа предмета
        if item_data.item_type == 'ability': # Способность (Рывок, Прыжок)
            self.image.fill('#FFD700') 
        elif item_data.item_type == 'BossItem': # Дроп с босса
            self.image.fill('#00FFFF') 
        elif item_data.item_type == 'consumable': # Расходник
            self.image.fill('#00FF00') 
        elif item_data.item_type == 'victory': # Финальный триггер
            self.image.fill('white')
        else: # Квестовый/Обычный
            self.image.fill('purple') 
            
        self.rect = self.image.get_rect(center=pos)
        self.hitbox = self.rect.inflate(-10, -10)
        
        self.item_data = item_data 
        self.item_type = item_type
        self.uid = uid # ID для сохранения (чтобы не подбирать дважды)
        
        # Анимация парения
        self.float_timer = 0
        self.base_y = pos[1]

    def update(self, dt):
        self.float_timer += dt * 5
        self.rect.centery = self.base_y + math.sin(self.float_timer) * 5