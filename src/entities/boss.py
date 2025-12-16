# src/entities/boss.py
import pygame
from src.core.settings import *
from src.entities.enemy import Enemy
from src.items.item import Item, Pickup 

class Boss(Enemy):
    # [НОВОЕ] Добавлен uid
    def __init__(self, pos, groups, obstacle_sprites, grant_callback, pickups_group, boss_type="warrior", audio_manager=None, uid=None, shake_callback=None):
        super().__init__(pos, groups, obstacle_sprites, grant_callback, audio_manager, shake_callback)
        
        self.audio_manager = audio_manager
        self.boss_type = boss_type
        self.pickups_group = pickups_group 
        self.uid = uid # ID для сохранения смерти
        
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-10, -10)
        
        if self.boss_type == "warrior":
            self.name = "Забытый Воин"; self.image = pygame.Surface((64, 96)); self.image.fill('#4B0082') 
            self.max_hp = 15; self.damage = 2; self.reward_item = "ability:double_jump"; self.reward_name = "Свиток Двойного Прыжка"
        elif self.boss_type == "keeper":
            self.name = "Хранитель Забытого"; self.image = pygame.Surface((80, 80)); self.image.fill('#006400') 
            self.max_hp = 18; self.damage = 1; self.reward_item = "ability:dash"; self.reward_name = "Эссенция Рывка"
        elif self.boss_type == "empty_soul":
            self.name = "Пустая Душа"; self.image = pygame.Surface((70, 100)); self.image.fill('#555555') 
            self.max_hp = 20; self.damage = 1; self.reward_item = "item:Броня Пустоты"; self.reward_name = "Броня Пустоты"
        elif self.boss_type == "progenitor":
            self.name = "Прородитель Потерь"; self.image = pygame.Surface((100, 120)); self.image.fill('#000000') 
            self.max_hp = 30; self.damage = 2; self.reward_item = "WIN_GAME"; self.reward_name = "Конец"

        self.hp = self.max_hp
        self.speed = 60; self.attack_cooldown = 2.5; self.phase = 1; self.notice_radius = 600; self.attack_radius = 100

    def check_phase(self):
        if self.hp <= self.max_hp * 0.5 and self.phase == 1:
            self.phase = 2; self.speed *= 1.5; self.attack_cooldown *= 0.5 
            if self.boss_type == 'progenitor': self.image.fill('#330000') 
            elif self.boss_type == 'empty_soul': self.image.fill('#888888') 
            else: self.image.fill('#8B0000') 
            print(f"--- {self.name}: ФАЗА 2! ---")

    def take_damage(self, amount):
        if self.is_alive:
            super().take_damage(amount)
            self.check_phase()
            if self.audio_manager: self.audio_manager.play_sfx('enemy_hit')

    def die(self):
        # [НОВОЕ] Сильная тряска при смерти босса
        if self.shake_callback: self.shake_callback(intensity=20, duration=60)
        
        print(f"БОСС {self.name} ПОВЕРЖЕН!")
        
        # [НОВОЕ] Добавляем ID босса в список мертвых у игрока
        if self.uid and self.player_ref:
            self.player_ref.world_state.append(self.uid)
            print(f"Состояние мира обновлено: {self.uid} мертв")

        reward_souls = 150
        if self.boss_type == "progenitor": reward_souls = 500
        if self.grant_callback: self.grant_callback(souls_amount=reward_souls, coins_amount=100)
            
        camera_group = None
        for g in self.groups():
            if hasattr(g, 'custom_draw'): camera_group = g; break
        if not camera_group: camera_group = self.groups()[0]

        if self.boss_type == "empty_soul":
            armor_item = Item("Броня Пустоты", "Шанс 30% блок урона", 0, "Armor_Buff")
            # Генерируем ID для дропа, чтобы его тоже нельзя было брать бесконечно, 
            # хотя для босс-дропа это менее критично, если босс не спавнится.
            Pickup(self.rect.center, [camera_group, self.pickups_group], armor_item, item_type='item')
            
        elif self.boss_type == "progenitor":
            saved = 0
            if self.player_ref: saved = self.player_ref.saved_npcs_count
            if saved >= 7:
                win_item = Item("Свет Эмоций", "Вы спасли город!", 0, "WIN_GAME")
                Pickup(self.rect.center, [camera_group, self.pickups_group], win_item, item_type='victory')
            else:
                bad_item = Item("Трон Забвения", "Вы стали новым злом...", 0, "WIN_GAME")
                Pickup(self.rect.center, [camera_group, self.pickups_group], bad_item, item_type='victory')
                
        else:
            desc = "Позволяет прыгать в воздухе" if self.boss_type == "warrior" else "SHIFT для рывка"
            ability_item = Item(self.reward_name, desc, 0, self.reward_item)
            Pickup(self.rect.center, [camera_group, self.pickups_group], ability_item, item_type='ability') 
               
        self.kill()

    def perform_attack(self):
        self.image.fill('white'); dist, _ = self.get_player_distance_direction()
        if dist < self.attack_radius + 30: self.player_ref.get_damage() 
        self.can_attack = False
        
    def update(self, dt):
        super().update(dt)
        if self.is_alive and self.can_attack:
            color = '#4B0082'
            if self.boss_type == "keeper": color = '#006400'
            elif self.boss_type == "empty_soul": color = '#555555'
            elif self.boss_type == "progenitor": color = '#000000'
            if self.phase == 2:
                if self.boss_type == 'progenitor': color = '#330000'
                else: color = '#8B0000'
            if self.image.get_at((0,0)) != pygame.Color(color) and self.image.get_at((0,0)) != pygame.Color('white'):
                 self.image.fill(color)