# src/entities/enemy.py
import pygame
import random 
from src.core.settings import *
from src.systems.projectile import Projectile 

class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos, groups, obstacle_sprites, grant_callback, audio_manager=None, shake_callback=None, uid=None):
        super().__init__(groups)
        self.uid = uid # Уникальный ID для сохранения состояния (жив/мертв)
        
        # Ссылки на системы
        self.audio_manager = audio_manager
        self.shake_callback = shake_callback
        
        # --- Визуал ---
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill('orange') # Базовый цвет (заглушка)
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-10, -10) # Хитбокс меньше спрайта для удобства
        self.pos = pygame.math.Vector2(self.rect.topleft)

        # --- Физика ---
        self.direction = pygame.math.Vector2()
        self.speed = 80
        self.gravity = 0.8
        self.jump_force = -14
        self.obstacle_sprites = obstacle_sprites
        self.on_ground = False
        
        # --- Логика ИИ ---
        self.player_ref = None # Ссылка на игрока
        self.notice_radius = 400 # Радиус "замечания" игрока
        self.attack_radius = 60  # Радиус атаки ближнего боя
        self.state = 'patrol'    # Состояния: patrol, chase, attack
        self.facing_right = True

        # --- Характеристики ---
        self.max_hp = 2 
        self.hp = self.max_hp 
        self.damage = 1
        self.is_alive = True
        self.grant_callback = grant_callback # Функция выдачи награды (души/монеты)
        
        # Боевые таймеры
        self.is_berserk = False # Режим ярости (ускорение при малом HP)
        self.can_attack = True
        self.attack_cooldown = 2.0 
        self.attack_timer = 0.0
        self.invincible = False; self.hit_time = 0
        
        # Патрулирование
        self.patrol_timer = 0; self.patrol_direction = 1 

    def import_player(self, player): 
        """Получение ссылки на игрока для отслеживания."""
        self.player_ref = player

    def get_player_distance_direction(self):
        """Вычисляет вектор и дистанцию до игрока."""
        if self.player_ref:
            enemy_vec = pygame.math.Vector2(self.rect.center)
            player_vec = pygame.math.Vector2(self.player_ref.rect.center)
            distance = (player_vec - enemy_vec).magnitude()
            if distance > 0: direction = (player_vec - enemy_vec).normalize()
            else: direction = pygame.math.Vector2()
            return (distance, direction)
        return (0, pygame.math.Vector2())

    def get_status(self):
        """Определение состояния ИИ (Патруль -> Преследование -> Атака)."""
        if self.player_ref:
            distance, _ = self.get_player_distance_direction()
            if distance < self.attack_radius: self.state = 'attack'
            elif distance < self.notice_radius: self.state = 'chase'
            else: self.state = 'patrol'

    def cooldowns(self, dt):
        """Обновление таймеров атаки и неуязвимости."""
        if not self.can_attack:
            self.attack_timer += dt
            if self.attack_timer >= self.attack_cooldown:
                self.can_attack = True
                self.attack_timer = 0.0
                if not self.invincible:
                    self.update_appearance()

    def update_appearance(self):
        """Смена цвета в зависимости от состояния (Ярость/Тип)."""
        if self.is_berserk: self.image.fill('#FF4500')
        elif isinstance(self, FlyingEnemy): self.image.fill('cyan')
        elif isinstance(self, ShieldEnemy): pass
        else: self.image.fill('orange')

    def perform_attack(self):
        """Логика атаки (простая проверка дистанции)."""
        self.image.fill('red') # Визуальная индикация замаха
        dist, _ = self.get_player_distance_direction()
        if dist < self.attack_radius + 10: 
            self.player_ref.get_damage()
        self.can_attack = False 

    def actions(self, dt):
        """Выполнение действий согласно состоянию."""
        if self.state == 'attack':
            self.direction.x = 0 
            if self.can_attack: self.perform_attack()
        elif self.state == 'chase':
            dist, direction_vec = self.get_player_distance_direction()
            self.direction.x = direction_vec.x 
            
            # Простая логика прыжков через препятствия
            if self.on_ground:
                wall_check_dist = 40
                check_rect = self.hitbox.copy()
                check_rect.x += self.direction.x * wall_check_dist
                
                # Прыгаем, если впереди стена
                for sprite in self.obstacle_sprites:
                    if sprite.rect.colliderect(check_rect):
                        self.jump()
                        break
                # Прыгаем, если игрок выше
                if self.player_ref.pos.y < self.pos.y - 100 and dist < 200:
                    self.jump()
        else:
            # Патрулирование туда-сюда
            self.patrol_timer += dt
            if self.patrol_timer > 2.0:
                self.patrol_direction *= -1
                self.patrol_timer = 0
            self.direction.x = self.patrol_direction

    def jump(self):
        if self.on_ground:
            self.direction.y = self.jump_force
            self.on_ground = False

    def apply_gravity(self): 
        self.direction.y += self.gravity

    def move(self, dt):
        """Физика движения и столкновения."""
        if self.direction.magnitude() != 0:
            if isinstance(self, FlyingEnemy): self.direction = self.direction.normalize()
        
        # Горизонталь
        self.pos.x += self.direction.x * self.speed * dt
        self.hitbox.x = round(self.pos.x)
        self.collision('horizontal')
        
        # Вертикаль
        if not isinstance(self, FlyingEnemy):
            self.apply_gravity()
            self.pos.y += self.direction.y 
        else:
            self.pos.y += self.direction.y * self.speed * dt

        self.hitbox.y = round(self.pos.y)
        self.collision('vertical')
        self.rect.center = self.hitbox.center

    def collision(self, direction):
        """Стандартная проверка коллизий."""
        if direction == 'horizontal':
            for sprite in self.obstacle_sprites:
                if sprite.rect.colliderect(self.hitbox):
                    if self.direction.x > 0: 
                        self.hitbox.right = sprite.rect.left
                        self.pos.x = self.hitbox.x 
                    if self.direction.x < 0: 
                        self.hitbox.left = sprite.rect.right
                        self.pos.x = self.hitbox.x
        if direction == 'vertical':
            for sprite in self.obstacle_sprites:
                if sprite.rect.colliderect(self.hitbox):
                    if self.direction.y > 0: 
                        self.hitbox.bottom = sprite.rect.top
                        self.pos.y = self.hitbox.y
                        self.direction.y = 0; self.on_ground = True
                    elif self.direction.y < 0: 
                        self.hitbox.top = sprite.rect.bottom
                        self.pos.y = self.hitbox.y
                        self.direction.y = 0

    def take_damage(self, amount):
        """Получение урона и проверка смерти."""
        if self.is_alive and not self.invincible:
            self.hp -= amount
            # Режим ярости при 50% HP
            if self.hp > 0 and self.hp <= self.max_hp / 2 and not self.is_berserk:
                self.enter_berserk()

            self.invincible = True
            self.hit_time = pygame.time.get_ticks()
            self.image.fill('white') # Эффект вспышки
            if self.audio_manager: self.audio_manager.play_sfx('enemy_hit')
            if self.hp <= 0: self.die(); return True 
        return False

    def enter_berserk(self):
        self.is_berserk = True
        self.speed *= 1.4 # Ускорение
        self.attack_cooldown *= 0.6 # Чаще атаки

    def die(self):
        """Смерть врага, дроп ресурсов и сохранение состояния."""
        self.is_alive = False
        if self.shake_callback: self.shake_callback(intensity=5, duration=5)
        
        # Дроп душ и монет
        if self.grant_callback:
            souls = random.randint(DROP_SOULS_MIN, DROP_SOULS_MAX)
            coins = random.randint(DROP_COINS_MIN, DROP_COINS_MAX)
            self.grant_callback(souls_amount=souls, coins_amount=coins)
        
        # Сохраняем ID врага в список убитых (чтобы не респавнился до костра)
        if self.uid and self.player_ref:
            self.player_ref.world_state.append(self.uid)
            
        self.kill()

    def update(self, dt):
        self.cooldowns(dt)
        if self.invincible:
            if pygame.time.get_ticks() - self.hit_time > 200:
                self.invincible = False
                self.update_appearance()
        
        self.get_status()
        self.actions(dt)
        self.move(dt) 

class FlyingEnemy(Enemy):
    """Летающий враг. Игнорирует гравитацию, держит дистанцию."""
    def __init__(self, pos, groups, obstacle_sprites, grant_callback, audio_manager=None, shake_callback=None, uid=None):
        super().__init__(pos, groups, obstacle_sprites, grant_callback, audio_manager, shake_callback, uid)
        self.image = pygame.Surface((40, 40)); self.image.fill('cyan') 
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-10, -10)
        self.pos = pygame.math.Vector2(self.rect.topleft) 
        self.speed = 120; self.notice_radius = 600; self.hp = 2; self.max_hp = 2
        self.keep_distance = 300 

    def apply_gravity(self): pass # Отключаем гравитацию

    def actions(self, dt):
        if self.player_ref:
            dist, dir_vec = self.get_player_distance_direction()
            if dist < self.notice_radius:
                # Старается держать оптимальную дистанцию для стрельбы
                if dist < self.keep_distance - 50: self.direction = -dir_vec
                elif dist > self.keep_distance + 50: self.direction = dir_vec
                else: self.direction = pygame.math.Vector2(0, 0)
                
                if self.can_attack: self.perform_attack()
            else: self.direction = pygame.math.Vector2(0, 0)

    def get_camera_group(self):
        """Хак для получения группы отрисовки для снарядов."""
        for g in self.groups():
            if hasattr(g, 'custom_draw'): return g
        return self.groups()[0]

    def perform_attack(self):
        """Стрельба снарядом."""
        dist, dir_vec = self.get_player_distance_direction()
        target_group = [self.get_camera_group()]
        Projectile(self.rect.center, dir_vec, target_group, self.obstacle_sprites, damage=1, speed=250, color='#00FFFF', owner_type='enemy')
        self.can_attack = False

class ShieldEnemy(Enemy):
    """Бронированный враг. Уязвим только со спины."""
    def __init__(self, pos, groups, obstacle_sprites, grant_callback, audio_manager=None, shake_callback=None, uid=None):
        super().__init__(pos, groups, obstacle_sprites, grant_callback, audio_manager, shake_callback, uid)
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill('#4682B4') 
        self.hp = 4; self.max_hp = 4; self.speed = 60; self.is_blocking = True

    def take_damage(self, amount):
        if self.is_alive and not self.invincible:
            if self.player_ref:
                enemy_to_player = self.player_ref.pos.x - self.pos.x
                # Проверка направления: если враг смотрит на игрока - блок
                facing_player = (self.direction.x > 0 and enemy_to_player > 0) or \
                                (self.direction.x < 0 and enemy_to_player < 0)
                if facing_player and self.is_blocking:
                    if self.audio_manager: self.audio_manager.play_sfx('hit')
                    return False # Урон заблокирован
            return super().take_damage(amount)
        return False

    def update(self, dt):
        super().update(dt)
        if not self.invincible:
            # Отрисовка "щита" (полоски)
            pygame.draw.rect(self.image, '#4682B4', (0, 0, TILE_SIZE, TILE_SIZE))
            shield_bar_x = TILE_SIZE - 8 if self.direction.x >= 0 else 0
            pygame.draw.rect(self.image, '#B0C4DE', (shield_bar_x, 0, 8, TILE_SIZE))