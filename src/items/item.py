# src/items/item.py
import pygame
import math 
from src.core.settings import TILE_SIZE

class Item:
    def __init__(self, name, description, cost, effect):
        self.name = name
        self.description = description
        self.cost = cost
        self.effect = effect
        
    def __repr__(self):
        return f"{self.name} (Цена: {self.cost})"

class Pickup(pygame.sprite.Sprite):
    # [НОВОЕ] Добавлен аргумент uid (уникальный ID предмета на карте)
    def __init__(self, pos, groups, item_data, item_type='item', uid=None):
        super().__init__(groups)
        self.image = pygame.Surface((32, 32))
        
        if item_type == 'ability':
            self.image.fill('#FFD700') 
        elif item_type == 'victory':
            self.image.fill('white')
        else:
            self.image.fill('cyan') 
            
        self.rect = self.image.get_rect(center=pos)
        self.hitbox = self.rect.inflate(-10, -10)
        
        self.item_data = item_data 
        self.item_type = item_type 
        self.uid = uid # ID для сохранения
        
        self.float_timer = 0
        self.base_y = pos[1]

    def update(self, dt):
        self.float_timer += dt * 5
        self.rect.centery = self.base_y + math.sin(self.float_timer) * 5