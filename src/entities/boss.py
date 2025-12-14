# src/boss.py
import pygame
from src.core.settings import *
from src.entities.enemy import Enemy
from src.items.item import Item, Pickup 

class Boss(Enemy):
    def __init__(self, pos, groups, obstacle_sprites, grant_callback, pickups_group, boss_type="warrior", audio_manager=None):
        super().__init__(pos, groups, obstacle_sprites, grant_callback)
        
        self.audio_manager = audio_manager
        self.boss_type = boss_type
        self.pickups_group = pickups_group 
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-10, -10)
        
        # НАСТРОЙКИ БОССОВ
        if self.boss_type == "warrior":
            self.name = "Забытый Воин"
            self.image = pygame.Surface((64, 96))
            self.image.fill('#4B0082') # Индиго
            self.max_hp = 20 
            self.damage = 2 
            self.reward_item = "ability:double_jump"
            self.reward_name = "Свиток Двойного Прыжка"
            
        elif self.boss_type == "keeper":
            self.name = "Хранитель Забытого"
            self.image = pygame.Surface((80, 80)) # Шире, но ниже
            self.image.fill('#006400') # Темно-зеленый
            self.max_hp = 25 
            self.damage = 1 
            self.reward_item = "ability:dash"
            self.reward_name = "Эссенция Рывка"

        self.hp = self.max_hp
        self.speed = 60 
        self.attack_cooldown = 2.5
        self.phase = 1
        self.notice_radius = 600
        self.attack_radius = 100

    def check_phase(self):
        # Фаза 2 (Ярость) на 50% HP
        if self.hp <= self.max_hp * 0.5 and self.phase == 1:
            self.phase = 2
            self.speed *= 1.5 
            self.attack_cooldown *= 0.5 
            self.image.fill('#8B0000') # Красный в ярости
            print(f"--- {self.name}: ФАЗА 2! ---")

    def take_damage(self, amount):
        if self.is_alive:
            super().take_damage(amount)
            self.check_phase()

            # ЗВУК ПОПАДАНИЯ ПО ВРАГУ
            if self.audio_manager:
                self.audio_manager.play_sfx('enemy_hit')

    def die(self):
        print(f"БОСС {self.name} ПОВЕРЖЕН!")
        if self.grant_callback:
            self.grant_callback(souls_amount=300, coins_amount=150)
            
        # --- СПАВН НАГРАДЫ ---
        # Описание зависит от типа
        desc = "Позволяет прыгать в воздухе" if self.boss_type == "warrior" else "SHIFT для рывка"
        
        ability_item = Item(self.reward_name, desc, 0, self.reward_item)
        
        camera_group = None
        for g in self.groups():
            if hasattr(g, 'custom_draw'):
                camera_group = g
                break
        if not camera_group: camera_group = self.groups()[0]

        Pickup(self.rect.center, 
               [camera_group, self.pickups_group], 
               ability_item,
               item_type='ability') 
               
        self.kill()

    def perform_attack(self):
        self.image.fill('white') # Мигание перед ударом
        dist, _ = self.get_player_distance_direction()
        if dist < self.attack_radius + 30: 
            self.player_ref.get_damage() 
        self.can_attack = False
        
    def update(self, dt):
        super().update(dt)
        if self.is_alive and self.can_attack:
            # Возврат цвета
            color = '#8B0000' if self.phase == 2 else ('#4B0082' if self.boss_type == "warrior" else '#006400')
            if self.image.get_at((0,0)) != pygame.Color(color) and self.image.get_at((0,0)) != pygame.Color('white'):
                 self.image.fill(color)