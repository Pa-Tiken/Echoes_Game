# src/items/item.py
import pygame
import math 
from src.core.settings import TILE_SIZE

class Item:
    # [ИСПРАВЛЕНИЕ] Добавлен item_type='misc'
    def __init__(self, name, description, cost, item_type='misc', effect=None):
        self.name = name
        self.description = description
        self.cost = cost
        self.item_type = item_type
        self.effect = effect
        
    def __repr__(self):
        return f"{self.name} ({self.item_type})"

class Pickup(pygame.sprite.Sprite):
    def __init__(self, pos, groups, item_data, item_type='item', uid=None):
        super().__init__(groups)
        self.image = pygame.Surface((32, 32))
        
        # Визуализация по типу
        if item_data.item_type == 'ability': # Смотрим внутрь data
            self.image.fill('#FFD700') # Золотой
        elif item_data.item_type == 'BossItem':
            self.image.fill('#00FFFF') # Циан
        elif item_data.item_type == 'consumable':
            self.image.fill('#00FF00') # Зеленый
        elif item_data.item_type == 'victory':
            self.image.fill('white')
        else:
            self.image.fill('purple') 
            
        self.rect = self.image.get_rect(center=pos)
        self.hitbox = self.rect.inflate(-10, -10)
        
        self.item_data = item_data 
        self.item_type = item_type # Это тип самого пикапа (технический)
        self.uid = uid 
        
        self.float_timer = 0
        self.base_y = pos[1]

    def update(self, dt):
        self.float_timer += dt * 5
        self.rect.centery = self.base_y + math.sin(self.float_timer) * 5