# src/item.py
import pygame
import math # <--- ОБЯЗАТЕЛЬНО ИСПОЛЬЗУЕМ MATH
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
    def __init__(self, pos, groups, item_data, item_type='item'):
        super().__init__(groups)
        self.image = pygame.Surface((32, 32))
        
        if item_type == 'ability':
            self.image.fill('#FFD700') # Золотой
        else:
            self.image.fill('cyan') # Голубой
            
        self.rect = self.image.get_rect(center=pos)
        self.hitbox = self.rect.inflate(-10, -10)
        
        self.item_data = item_data 
        self.item_type = item_type 
        
        self.float_timer = 0
        self.base_y = pos[1]

    def update(self, dt):
        self.float_timer += dt * 5
        # ИСПРАВЛЕНИЕ: math.sin вместо pygame.math.sin
        self.rect.centery = self.base_y + math.sin(self.float_timer) * 5