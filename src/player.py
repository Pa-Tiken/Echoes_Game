# src/player.py
import pygame
from src.settings import *
from src.attack import Attack
from src.inventory import Inventory
from src.support import import_folder 
from src.npc import Vendor, ForgottenNPC 

class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, obstacle_sprites, all_sprites_ref, attack_sprites_ref, debuff_manager_ref):
        super().__init__(groups)
        
        self.status = 'idle'
        self.frame_index = 0
        self.animation_speed = 0.15 
        self.is_facing_right = True 
        
        # Графика
        self.image = pygame.Surface((32, 64))
        self.image.fill('green')
        self.rect = self.image.get_rect(topleft=pos)
        
        # Пытаемся загрузить анимации, иначе создаем заглушки
        try:
            self.import_assets()
        except:
            pass 
            
        if not hasattr(self, 'animations') or not self.animations[self.status]:
            self.animations = {'idle': [], 'run': [], 'jump': [], 'fall': [], 'attack': [], 'dash': [], 'roll': []}
            s = pygame.Surface((32, 64))
            s.fill('green')
            for key in self.animations: self.animations[key].append(s)

        self.image = self.animations[self.status][self.frame_index]

        # Физика
        self.direction = pygame.math.Vector2() 
        self.pos = pygame.math.Vector2(self.rect.topleft)
        self.speed = PLAYER_SPEED
        self.obstacle_sprites = obstacle_sprites 
        self.on_ground = False
        self.jump_force = JUMP_FORCE

        # Ссылки
        self.all_sprites_ref = all_sprites_ref 
        self.attack_sprites_ref = attack_sprites_ref
        self.debuff_manager = debuff_manager_ref

        # --- МЕХАНИКИ ДВИЖЕНИЯ ---
        self.is_dashing = False
        self.dash_timer = 0
        self.is_rolling = False
        self.roll_timer = 0
        self.roll_cooldown = 0
        
        # Неуязвимость
        self.is_invincible_after_hit = False
        self.hit_timer = 0
        self.invincible = False 

        # HP (Берем из settings.py)
        self.candle_amount = STARTING_CANDLES 
        self.max_hp = MAX_TOTAL_HP 
        self.current_hp = self.max_hp
        
        # Атака и Воля
        self.is_attacking = False
        self.attack_timer = 0
        self.will_charges = WILL_MAX_CHARGES 
        self.will_max_charges = WILL_MAX_CHARGES
        self.will_regen_timer = 0.0 
        self.will_regen_cooldown = 5.0

        # Прогрессия
        self.souls = 0       
        self.coins = 0       
        self.damage_level = 0
        self.hp_level = 0
        self.base_damage = ATTACK_DAMAGE 
        self.base_speed = PLAYER_SPEED

        self.inventory = Inventory() 
        
        # Способности (Dash закрыт по умолчанию)
        self.abilities = {
            'double_jump': False,
            'dash': False 
        }
        self.jump_count = 0 

    def import_assets(self):
        character_path = 'graphics/player/'
        self.animations = {'idle': [], 'run': [], 'jump': [], 'fall': [], 'attack': [], 'dash': [], 'roll': []}
        for animation in self.animations.keys():
            full_path = character_path + animation
            self.animations[animation] = import_folder(full_path)

    def get_status(self):
        if self.is_dashing: self.status = 'dash'; return
        if self.is_rolling: self.status = 'roll'; return
        if self.is_attacking: self.status = 'attack'; return
        if self.direction.y < 0: self.status = 'jump'; return
        elif self.direction.y > 1 and not self.on_ground: self.status = 'fall'; return
        if self.direction.x != 0: self.status = 'run'; return
        self.status = 'idle'

    def animate(self, dt):
        animation = self.animations[self.status]
        if not animation: return
        
        self.frame_index += self.animation_speed 
        if self.frame_index >= len(animation):
            self.frame_index = 0
            if self.status == 'attack': self.is_attacking = False 
        
        current_frame = animation[int(self.frame_index)]
        if not self.is_facing_right: 
            self.image = pygame.transform.flip(current_frame, True, False)
        else: 
            self.image = current_frame
        
        if self.on_ground: self.rect = self.image.get_rect(midbottom = self.rect.midbottom)
        else: self.rect = self.image.get_rect(center = self.rect.center)

    # --- ВОТ МЕТОД FLICKER, КОТОРОГО НЕ ХВАТАЛО ---
    def flicker(self):
        """Мигание при неуязвимости."""
        if self.is_invincible_after_hit or self.is_dashing or self.is_rolling:
            alpha = 0 
            if int(pygame.time.get_ticks() / 100) % 2 == 0: 
                alpha = 255 
            self.image.set_alpha(alpha)
        else:
            self.image.set_alpha(255)
            
    def input(self):
        keys = pygame.key.get_pressed()
        mouse = pygame.mouse.get_pressed()
        
        if not self.is_dashing and not self.is_rolling:
            # Ходьба
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]: self.direction.x = 1
            elif keys[pygame.K_a] or keys[pygame.K_LEFT]: self.direction.x = -1
            else: self.direction.x = 0
            
            # Атака
            if mouse[0] or keys[pygame.K_j]: self.attack()

            # ПЕРЕКАТ (Z) - Работает на земле
            if keys[pygame.K_z] and self.on_ground and self.roll_cooldown <= 0:
                self.perform_roll()

            # РЫВОК (SHIFT) - Нужна способность
            if keys[pygame.K_LSHIFT] and self.abilities['dash']:
                self.perform_dash()

        if keys[pygame.K_r]: self.use_first_consumable()
        if keys[pygame.K_e]: self.check_interaction()

    def perform_jump(self):
        if self.is_rolling: return 

        if self.on_ground:
            self.jump()
            self.jump_count = 1 
        elif self.abilities['double_jump'] and self.jump_count < 2:
            self.jump()
            self.jump_count += 1
            print("Двойной прыжок!")

    def jump(self):
        self.direction.y = self.jump_force
        self.on_ground = False

    def perform_roll(self):
        if not self.is_rolling:
            self.is_rolling = True
            self.roll_timer = ROLL_DURATION
            self.invincible = True
            self.direction.y = 0 
            if self.direction.x == 0:
                self.direction.x = 1 if self.is_facing_right else -1
            print("Перекат!")

    def perform_dash(self):
        if not self.is_dashing and self.will_charges > 0:
            self.will_charges -= 1
            self.is_dashing = True
            self.dash_timer = DASH_DURATION
            self.invincible = True
            self.direction.y = 0 
            if self.direction.x == 0:
                self.direction.x = 1 if self.is_facing_right else -1
            print(f"Рывок! Осталось воли: {self.will_charges}")

    # Гравитация (корректный отступ внутри класса)
    def apply_gravity(self, dt):
        if not self.is_dashing:
            self.direction.y += GRAVITY
            if self.direction.y > 20: self.direction.y = 20

    def move(self, dt):
        if self.on_ground: self.on_ground = False 
        
        speed = self.speed * self.get_speed_modifier()
        
        if self.is_dashing:
            speed = DASH_SPEED
            # Фиксируем направление во время рывка
            if self.direction.x == 0: 
                self.direction.x = 1 if self.is_facing_right else -1
        elif self.is_rolling:
            speed = ROLL_SPEED

        self.pos.x += self.direction.x * speed * dt 
        self.rect.x = round(self.pos.x)
        self.collision_check('horizontal')

        self.apply_gravity(dt)
        self.pos.y += self.direction.y * 60 * dt 
        self.rect.y = round(self.pos.y) 
        self.collision_check('vertical')

    def collision_check(self, direction):
        if direction == 'horizontal':
            for sprite in self.obstacle_sprites:
                if sprite.rect.colliderect(self.rect):
                    if self.direction.x > 0: self.rect.right = sprite.rect.left
                    if self.direction.x < 0: self.rect.left = sprite.rect.right
                    self.pos.x = self.rect.x 
        if direction == 'vertical':
            for sprite in self.obstacle_sprites:
                if sprite.rect.colliderect(self.rect):
                    if self.direction.y > 0: 
                        self.rect.bottom = sprite.rect.top
                        self.on_ground = True
                        self.jump_count = 0 
                    if self.direction.y < 0: 
                        self.rect.top = sprite.rect.bottom
                        self.direction.y = 0 
                    if not self.is_dashing: self.direction.y = 0 
                    self.pos.y = self.rect.y 

    def get_damage(self):
        if not self.is_invincible_after_hit and not self.invincible:
            self.current_hp -= 1 
            self.is_invincible_after_hit = True
            self.hit_timer = INVULNERABILITY_DURATION
            print(f"Урон получен! HP: {self.current_hp}/{self.max_hp}")
            if self.current_hp <= 0: 
                self.die()

    def attack(self):
        if not self.is_attacking and not self.is_dashing and not self.is_rolling:
            self.is_attacking = True
            self.attack_timer = ATTACK_COOLDOWN
            direction = 1 if self.is_facing_right else -1
            Attack(self.rect, direction, [self.all_sprites_ref, self.attack_sprites_ref], self.get_base_damage())
            
    def handle_timers(self, dt):
        if self.is_dashing:
            self.dash_timer -= dt
            if self.dash_timer <= 0:
                self.is_dashing = False
                self.invincible = False
                self.direction.x = 0 
        
        if self.is_rolling:
            self.roll_timer -= dt
            if self.roll_timer <= 0:
                self.is_rolling = False
                self.invincible = False
                self.direction.x = 0
                self.roll_cooldown = ROLL_COOLDOWN # Кулдаун после переката

        if self.roll_cooldown > 0:
            self.roll_cooldown -= dt

        if self.is_attacking:
            self.attack_timer -= dt
            if self.attack_timer <= 0: self.is_attacking = False
            
        if self.is_invincible_after_hit:
            self.hit_timer -= dt * 1000
            if self.hit_timer <= 0: self.is_invincible_after_hit = False
            
        if self.will_charges < self.will_max_charges:
            self.will_regen_timer += dt
            if self.will_regen_timer >= self.will_regen_cooldown:
                self.will_charges += 1
                self.will_regen_timer = 0.0
                print("Воля восстановлена")

    def check_interaction(self):
        for sprite in self.all_sprites_ref:
            if isinstance(sprite, (Vendor, ForgottenNPC)): 
                distance_x = abs(sprite.rect.centerx - self.rect.centerx)
                distance_y = abs(sprite.rect.bottom - self.rect.bottom)
                if distance_x < 50 and distance_y < 50:
                    if isinstance(sprite, Vendor):
                        if sprite.is_interacting: sprite.end_interaction()
                        else: sprite.start_interaction()
                    elif isinstance(sprite, ForgottenNPC):
                        sprite.interact(self) 
                    return

    def use_first_consumable(self):
        if self.inventory.items: self.use_consumable(self.inventory.items[0].name) 
        else: print("Инвентарь пуст.")

    def use_consumable(self, item_name):
        item_to_use = self.inventory.get_item_by_name(item_name) 
        if item_to_use:
            if item_to_use.effect == 'Heal_1_Candle':
                if self.current_hp < self.max_hp:
                    self.current_hp = min(self.current_hp + 2, self.max_hp)
                    print(f"HP: {self.current_hp}")
                else: return False
            elif item_to_use.effect == 'Souls_50':
                self.souls += 50
            self.inventory.remove_item(item_to_use)
            return True
        return False

    def apply_artifact_buffs(self):
        self.base_damage = ATTACK_DAMAGE + (self.damage_level * DAMAGE_BONUS_PER_LEVEL)
        extra = self.hp_level * HP_BONUS_PER_LEVEL
        buffs = self.inventory.get_active_buffs()
        extra += buffs.get('hp_max', 0)
        self.candle_amount = STARTING_CANDLES + extra
        self.max_hp = self.candle_amount * HITS_PER_CANDLE 
        self.current_hp = min(self.current_hp, self.max_hp)
        if 'damage_up' in buffs: self.base_damage *= (1 + buffs['damage_up'])

    def get_base_damage(self):
        return self.base_damage
        
    def get_speed_modifier(self): return self.debuff_manager.get_debuff_modifier('speed')
    
    def die(self):
        print("Игрок мертв")
        self.current_hp = 0

    def update(self, dt):
        self.apply_artifact_buffs()
        self.handle_timers(dt)
        if not (self.is_dashing or self.is_rolling):
            if self.direction.x > 0: self.is_facing_right = True
            elif self.direction.x < 0: self.is_facing_right = False
        
        self.get_status() 
        self.input()
        self.move(dt)
        self.animate(dt) 
        self.flicker() # ТЕПЕРЬ ОН ЕСТЬ!
    
    def get_save_data(self):
        return {
            'pos_x': self.rect.x, 'pos_y': self.rect.y,
            'souls': self.souls, 'coins': self.coins,
            'damage_level': self.damage_level, 'hp_level': self.hp_level,
            'abilities': self.abilities
        }

    def load_save_data(self, data):
        self.rect.x = data.get('pos_x', 200)
        self.rect.y = data.get('pos_y', 500)
        self.souls = data.get('souls', 0)
        self.coins = data.get('coins', 0)
        self.damage_level = data.get('damage_level', 0)
        self.hp_level = data.get('hp_level', 0)
        self.abilities = data.get('abilities', {'double_jump': False, 'dash': False})