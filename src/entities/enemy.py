# src/enemy.py
import pygame
from src.core.settings import *

class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos, groups, obstacle_sprites, grant_callback, audio_manager=None):
        super().__init__(groups)
        self.audio_manager = audio_manager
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
                self.image.fill('orange') 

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

            # ЗВУК ПОПАДАНИЯ ПО ВРАГУ
            if self.audio_manager:
                self.audio_manager.play_sfx('enemy_hit')
                
            print(f"Враг получил урон! HP: {self.hp}")
            if self.hp <= 0:
                self.die()

    def die(self):
        print("Враг повержен!") 
        if self.grant_callback:
            self.grant_callback(souls_amount=25, coins_amount=10)
        self.kill()

    def update(self, dt):
        self.cooldowns(dt)
        self.get_status()
        self.actions(dt)
        self.apply_gravity()
        self.move(dt)
        if self.can_attack and self.image.get_at((0,0)) == (255, 255, 255, 255):
             self.image.fill('orange')

# --- НОВЫЙ КЛАСС ---
class FlyingEnemy(Enemy):
    def __init__(self, pos, groups, obstacle_sprites, grant_callback):
        super().__init__(pos, groups, obstacle_sprites, grant_callback)
        self.image = pygame.Surface((40, 40))
        self.image.fill('cyan') # Голубой призрак
        self.rect = self.image.get_rect(topleft=pos)
        self.speed = 100 # Быстрее
        self.notice_radius = 500
        self.hp = 1 # Хрупкий

    def apply_gravity(self):
        # Летающие враги игнорируют гравитацию
        pass 

    def move(self, dt):
        # Движение по вектору (X и Y)
        self.rect.center += self.direction * self.speed * dt
        # Проверка коллизий (опционально, призраки могут проходить сквозь стены, но лучше оставить коллизию)
        # Для простоты пока оставим прохождение сквозь стены или добавим простую проверку
        pass

    def actions(self, dt):
        if self.state == 'chase' or self.state == 'attack':
            _, direction_vec = self.get_player_distance_direction()
            self.direction = direction_vec # Летим прямо к игроку
            
            if self.state == 'attack' and self.can_attack:
                self.perform_attack()
        else:
            # Патруль - просто висит на месте или леает кругами (для простоты - стоит)
            self.direction = pygame.math.Vector2()

    def update(self, dt):
        # Переопределяем update, чтобы вернуть цвет призрака
        super().update(dt)
        if self.can_attack and self.image.get_at((0,0)) == (255, 255, 255, 255):
             self.image.fill('cyan')