# src/entities/boss.py
import pygame
import random
from src.core.settings import *
from src.entities.enemy import Enemy
from src.items.item import Item, Pickup 
from src.systems.projectile import Projectile 

class Boss(Enemy):
    def __init__(self, pos, groups, obstacle_sprites, grant_callback, pickups_group, boss_type="warrior", audio_manager=None, uid=None, shake_callback=None):
        super().__init__(pos, groups, obstacle_sprites, grant_callback, audio_manager, shake_callback)
        
        self.audio_manager = audio_manager
        self.boss_type = boss_type
        self.pickups_group = pickups_group 
        self.uid = uid 
        
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-10, -10)
        
        # --- Конфигурация Босса по типу ---
        if self.boss_type == "warrior":
            self.name = "Забытый Воин"; self.image = pygame.Surface((64, 96)); self.image.fill('#8B0000') 
            self.max_hp = 30; self.damage = 2; 
        elif self.boss_type == "keeper":
            self.name = "Хранитель Тайн"; self.image = pygame.Surface((80, 80)); self.image.fill('#4B0082') 
            self.max_hp = 25; self.damage = 1; 
        elif self.boss_type == "empty_soul":
            self.name = "Пустая Душа"; self.image = pygame.Surface((70, 100)); self.image.fill('#2F4F4F') 
            self.max_hp = 40; self.damage = 1; 
        elif self.boss_type == "progenitor":
            self.name = "Прородитель"; self.image = pygame.Surface((100, 120)); self.image.fill('#000000') 
            self.max_hp = 50; self.damage = 2; 
        else:
            self.name = "Нечто"; self.image = pygame.Surface((64,64)); self.image.fill('pink')
            self.max_hp = 10; self.damage = 1

        self.hp = self.max_hp
        self.speed = 60; self.attack_cooldown = 2.0; self.phase = 1; self.notice_radius = 600; self.attack_radius = 100
        self.skill_timer = 0; self.skill_cooldown = 5.0 

    def check_phase(self):
        """Переход во вторую фазу (Enrage) при <50% HP."""
        if self.hp <= self.max_hp * 0.5 and self.phase == 1:
            self.phase = 2; self.speed *= 1.3; self.attack_cooldown *= 0.7
            if self.boss_type != 'progenitor': self.image.fill('red')
            print(f"--- {self.name}: ФАЗА 2! ---")

    def take_damage(self, amount):
        if self.is_alive:
            super().take_damage(amount)
            self.check_phase()

    def actions(self, dt):
        """Уникальная логика поведения для разных боссов."""
        dist, direction_vec = self.get_player_distance_direction()
        self.skill_timer += dt
        
        # Спец. атака по таймеру
        if self.skill_timer >= self.skill_cooldown:
            self.skill_timer = 0
            self.use_special_skill()
            return

        if self.boss_type == 'keeper': 
            # Маг: кайтит игрока (держит дистанцию)
            if dist < 200: self.direction = -direction_vec 
            elif dist > 450: self.direction = direction_vec 
            else: 
                self.direction = pygame.math.Vector2()
                if self.can_attack: self.perform_attack()
        else: 
            # Ближний бой: преследование
            if dist < self.attack_radius:
                self.direction = pygame.math.Vector2()
                if self.can_attack: self.perform_attack()
            elif dist < self.notice_radius:
                self.direction = direction_vec
            else:
                self.direction = pygame.math.Vector2()

    def use_special_skill(self):
        """Активация уникальной способности."""
        if self.boss_type == 'warrior':
            # Рывок на игрока
            _, dir_vec = self.get_player_distance_direction()
            self.direction = dir_vec * 4
        elif self.boss_type == 'keeper': 
            # Телепортация
            if self.player_ref:
                self.rect.x = self.player_ref.rect.x + random.choice([-150, 150])
                self.rect.y = self.player_ref.rect.y - 100 
                self.hitbox.center = self.rect.center
                self.pos = pygame.math.Vector2(self.rect.topleft)

    def get_camera_group(self):
        for g in self.groups():
            if hasattr(g, 'custom_draw'): return g
        return self.groups()[0]

    def perform_attack(self):
        """Атака (ближняя или дальняя)."""
        if self.boss_type == 'keeper':
            _, dir_vec = self.get_player_distance_direction()
            target_group = [self.get_camera_group()]
            Projectile(self.rect.center, dir_vec, target_group, self.obstacle_sprites, damage=1, color='#8A2BE2', owner_type='enemy')
            self.can_attack = False
        else:
            super().perform_attack()

    def die(self):
        """Смерть босса: дроп ключевого предмета и способностей."""
        if self.shake_callback: self.shake_callback(intensity=20, duration=60)
        print(f"БОСС {self.name} ПОВЕРЖЕН!")
        self.is_alive = False
        
        # Сохраняем смерть навсегда (в отличие от обычных врагов)
        if self.uid and self.player_ref: self.player_ref.world_state.append(self.uid)

        # Выбор награды
        item_name = "Душа"; effect = "SOUL"; i_type = "consumable"
        if self.boss_type == "warrior": item_name = "Руна Прыжка"; effect = "ABILITY:double_jump"; i_type = "ability"
        elif self.boss_type == "keeper": item_name = "Плащ Теней"; effect = "ABILITY:dash"; i_type = "ability"
        elif self.boss_type == "empty_soul": item_name = "Броня Пустоты"; effect = "Armor_Buff"; i_type = "item"
        elif self.boss_type == "progenitor": item_name = "Конец"; effect = "WIN_GAME"; i_type = "victory"

        # Создание предмета
        item_data = Item(item_name, "Древняя сила", 0, i_type, effect)
        camera_group = self.get_camera_group()
        Pickup(self.rect.center, [camera_group, self.pickups_group], item_data, item_type=i_type)
        
        if self.grant_callback: self.grant_callback(100, 50)
        self.kill()