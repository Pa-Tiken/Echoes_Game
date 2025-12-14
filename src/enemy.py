# src/enemy.py
import pygame
from src.settings import *

class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos, groups, obstacle_sprites, grant_callback):
        super().__init__(groups)
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill('orange')
        self.rect = self.image.get_rect(topleft=pos)
        
        # Физика
        self.direction = pygame.math.Vector2()
        self.speed = 80
        self.gravity = 0.8
        self.obstacle_sprites = obstacle_sprites
        self.on_ground = False
        
        # Логика AI
        self.player_ref = None 
        self.notice_radius = 400 
        self.attack_radius = 60  
        self.state = 'patrol' 
        self.facing_right = True

        # Боевые параметры
        self.hp = 2 
        self.damage = 1
        self.is_alive = True
        self.grant_callback = grant_callback
        
        # Таймеры
        self.can_attack = True
        self.attack_cooldown = 2.0 
        self.attack_timer = 0.0

        # Патруль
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
        """Определяет поведение."""
        if self.player_ref:
            distance, _ = self.get_player_distance_direction()
            
            # ИСПРАВЛЕНИЕ: Мы переходим в состояние 'attack' (стойка),
            # если мы просто БЛИЗКО, независимо от кулдауна.
            if distance < self.attack_radius:
                self.state = 'attack'
            elif distance < self.notice_radius:
                self.state = 'chase'
            else:
                self.state = 'patrol'

    def cooldowns(self, dt):
        """Обработка таймеров перезарядки."""
        if not self.can_attack:
            self.attack_timer += dt
            if self.attack_timer >= self.attack_cooldown:
                self.can_attack = True
                self.attack_timer = 0.0
                self.image.fill('orange') # Возврат цвета

    def perform_attack(self):
        """Логика нанесения удара."""
        # Визуальный сигнал
        self.image.fill('red')
        print("Враг атакует!")
        
        # Проверка попадания
        dist, _ = self.get_player_distance_direction()
        if dist < self.attack_radius + 10: 
            self.player_ref.get_damage()
        
        self.can_attack = False # Уходим в перезарядку

    def actions(self, dt):
        """Выполнение действий."""
        if self.state == 'attack':
            # ИСПРАВЛЕНИЕ: В состоянии атаки мы ВСЕГДА стоим
            self.direction.x = 0 
            
            # И только если таймер позволяет — бьем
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
        self.rect.y += self.direction.y
        for sprite in self.obstacle_sprites:
            if sprite.rect.colliderect(self.rect):
                if self.direction.y > 0:
                    self.rect.bottom = sprite.rect.top
                    self.direction.y = 0
                    self.on_ground = True

    def move(self, dt):
        self.rect.x += self.direction.x * self.speed * dt
        for sprite in self.obstacle_sprites:
            if sprite.rect.colliderect(self.rect):
                if self.direction.x > 0: self.rect.right = sprite.rect.left
                if self.direction.x < 0: self.rect.left = sprite.rect.right

    def take_damage(self, amount):
        if self.is_alive:
            self.hp -= amount
            self.image.fill('white') 
            print(f"Враг получил урон! HP: {self.hp}")
            if self.hp <= 0:
                self.die()

    def die(self):
        print("Скелет-Страж повержен!") 
        if self.grant_callback:
            self.grant_callback(souls_amount=25, coins_amount=10)
        self.kill()

    def update(self, dt):
        self.cooldowns(dt)
        self.get_status()
        self.actions(dt)
        self.apply_gravity()
        self.move(dt)
        
        # Возврат цвета
        if self.can_attack and self.image.get_at((0,0)) == (255, 255, 255, 255):
             self.image.fill('orange')