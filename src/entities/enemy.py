# src/entities/enemy.py
import pygame
import random 
from src.core.settings import *

class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos, groups, obstacle_sprites, grant_callback, audio_manager=None, shake_callback=None):
        super().__init__(groups)
        self.audio_manager = audio_manager
        self.shake_callback = shake_callback
        
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill('orange')
        self.rect = self.image.get_rect(topleft=pos)
        
        # [ИСПРАВЛЕНИЕ] Hitbox должен быть меньше спрайта для нормального передвижения
        self.hitbox = self.rect.inflate(-10, -10)
        
        # [ВАЖНО] Вводим точную позицию (float), чтобы избежать дрожания
        self.pos = pygame.math.Vector2(self.rect.topleft)

        # Физика
        self.direction = pygame.math.Vector2()
        self.speed = 80
        self.gravity = 0.8
        self.obstacle_sprites = obstacle_sprites
        self.on_ground = False
        
        # AI
        self.player_ref = None 
        self.notice_radius = 400 
        self.attack_radius = 60  
        self.state = 'patrol' 
        self.facing_right = True

        # Статы
        self.hp = 2 
        self.damage = 1
        self.is_alive = True
        self.grant_callback = grant_callback
        
        # Таймеры
        self.can_attack = True
        self.attack_cooldown = 2.0 
        self.attack_timer = 0.0
        
        self.invincible = False
        self.hit_time = 0

        self.patrol_timer = 0
        self.patrol_direction = 1 

    def import_player(self, player):
        self.player_ref = player

    def get_player_distance_direction(self):
        if self.player_ref:
            enemy_vec = pygame.math.Vector2(self.rect.center)
            player_vec = pygame.math.Vector2(self.player_ref.rect.center)
            distance = (player_vec - enemy_vec).magnitude()
            if distance > 0:
                direction = (player_vec - enemy_vec).normalize()
            else:
                direction = pygame.math.Vector2()
            return (distance, direction)
        return (0, pygame.math.Vector2())

    def get_status(self):
        if self.player_ref:
            distance, _ = self.get_player_distance_direction()
            
            if distance < self.attack_radius:
                self.state = 'attack'
            elif distance < self.notice_radius:
                self.state = 'chase'
            else:
                self.state = 'patrol'

    def cooldowns(self, dt):
        if not self.can_attack:
            self.attack_timer += dt
            if self.attack_timer >= self.attack_cooldown:
                self.can_attack = True
                self.attack_timer = 0.0
                if not self.invincible:
                    if isinstance(self, FlyingEnemy): self.image.fill('cyan')
                    else: self.image.fill('orange')

    def perform_attack(self):
        self.image.fill('red')
        dist, _ = self.get_player_distance_direction()
        if dist < self.attack_radius + 10: 
            self.player_ref.get_damage()
        self.can_attack = False 

    def actions(self, dt):
        if self.state == 'attack':
            self.direction.x = 0 
            if self.can_attack:
                self.perform_attack()
        elif self.state == 'chase':
            _, direction_vec = self.get_player_distance_direction()
            self.direction.x = direction_vec.x 
        else: # patrol
            self.patrol_timer += dt
            if self.patrol_timer > 2.0:
                self.patrol_direction *= -1
                self.patrol_timer = 0
            self.direction.x = self.patrol_direction

    def apply_gravity(self):
        self.direction.y += self.gravity

    def move(self, dt):
        # 1. Движение по X
        # Нормализуем, если скорость > 0, чтобы по диагонали не было быстрее (актуально для летающих)
        if self.direction.magnitude() != 0:
            if isinstance(self, FlyingEnemy): 
                self.direction = self.direction.normalize()
        
        # Двигаем точную позицию X
        self.pos.x += self.direction.x * self.speed * dt
        # Синхронизируем хитбокс
        self.hitbox.x = round(self.pos.x)
        # Проверяем коллизии X
        self.collision('horizontal')
        
        # 2. Движение по Y (Гравитация или полет)
        if not isinstance(self, FlyingEnemy):
            self.apply_gravity()
            # Для гравитации direction.y не умножаем на speed, это ускорение
            self.pos.y += self.direction.y 
        else:
            # Для летающих Y - это направленное движение
            self.pos.y += self.direction.y * self.speed * dt

        # Синхронизируем хитбокс
        self.hitbox.y = round(self.pos.y)
        # Проверяем коллизии Y
        self.collision('vertical')

        # 3. Финальная синхронизация спрайта с хитбоксом
        self.rect.center = self.hitbox.center

    def collision(self, direction):
        if direction == 'horizontal':
            for sprite in self.obstacle_sprites:
                if sprite.rect.colliderect(self.hitbox):
                    if self.direction.x > 0: # Движение вправо
                        self.hitbox.right = sprite.rect.left
                        self.pos.x = self.hitbox.x # Корректируем точную позицию!
                    if self.direction.x < 0: # Движение влево
                        self.hitbox.left = sprite.rect.right
                        self.pos.x = self.hitbox.x
        
        if direction == 'vertical':
            for sprite in self.obstacle_sprites:
                if sprite.rect.colliderect(self.hitbox):
                    if self.direction.y > 0: # Падение вниз
                        self.hitbox.bottom = sprite.rect.top
                        self.pos.y = self.hitbox.y
                        self.direction.y = 0
                        self.on_ground = True
                    elif self.direction.y < 0: # Прыжок вверх
                        self.hitbox.top = sprite.rect.bottom
                        self.pos.y = self.hitbox.y
                        self.direction.y = 0

    def take_damage(self, amount):
        if self.is_alive and not self.invincible:
            self.hp -= amount
            self.invincible = True
            self.hit_time = pygame.time.get_ticks()
            self.image.fill('white') 

            if self.audio_manager:
                self.audio_manager.play_sfx('enemy_hit')
                
            print(f"Враг получил урон! HP: {self.hp}")
            
            if self.hp <= 0:
                self.die()
                return True 
        return False

    def die(self):
        print("Враг повержен!") 
        self.is_alive = False
        
        if self.shake_callback:
            self.shake_callback(intensity=5, duration=5)

        if self.grant_callback:
            souls = random.randint(DROP_SOULS_MIN, DROP_SOULS_MAX)
            coins = random.randint(DROP_COINS_MIN, DROP_COINS_MAX)
            self.grant_callback(souls_amount=souls, coins_amount=coins)
        
        self.kill()

    def update(self, dt):
        self.cooldowns(dt)
        if self.invincible:
            if pygame.time.get_ticks() - self.hit_time > 200:
                self.invincible = False
                if isinstance(self, FlyingEnemy): self.image.fill('cyan')
                else: self.image.fill('orange')
        
        self.get_status()
        self.actions(dt)
        self.move(dt) # apply_gravity теперь внутри move для порядка

class FlyingEnemy(Enemy):
    def __init__(self, pos, groups, obstacle_sprites, grant_callback, audio_manager=None, shake_callback=None):
        super().__init__(pos, groups, obstacle_sprites, grant_callback, audio_manager, shake_callback)
        self.image = pygame.Surface((40, 40))
        self.image.fill('cyan') 
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-10, -10)
        self.pos = pygame.math.Vector2(self.rect.topleft) # Важно для летающих тоже
        
        self.speed = 100 
        self.notice_radius = 500
        self.hp = 1 

    def apply_gravity(self):
        pass # Летающие игнорируют гравитацию

    def actions(self, dt):
        if self.state == 'chase' or self.state == 'attack':
            _, direction_vec = self.get_player_distance_direction()
            self.direction = direction_vec 
            
            if self.state == 'attack' and self.can_attack:
                self.perform_attack()
        else:
            self.direction = pygame.math.Vector2()