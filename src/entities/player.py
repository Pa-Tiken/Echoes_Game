# src/entities/player.py
import pygame
import random
from src.core.settings import *
from src.systems.attack import Attack
from src.items.inventory import Inventory
from src.core.support import import_folder 
from src.entities.npc import Vendor, ForgottenNPC 
from src.systems.particles import AfterImage, Particle
from src.items.weapon import WEAPON_SWORD, WEAPON_DAGGER, WEAPON_AXE
from src.systems.projectile import Projectile 

class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, obstacle_sprites, all_sprites_ref, attack_sprites_ref, debuff_manager_ref, audio_manager, shake_callback=None):
        super().__init__(groups)
        
        # Ссылки на внешние системы
        self.audio_manager = audio_manager
        self.shake_callback = shake_callback # Функция вызова тряски камеры

        # --- Состояние и Анимация ---
        self.status = 'idle'
        self.frame_index = 0
        self.animation_speed = 0.15 
        self.is_facing_right = True 
        
        # Базовое изображение (заглушка)
        self.image = pygame.Surface((32, 64))
        self.image.fill('green')
        self.rect = self.image.get_rect(topleft=pos)
        
        # Шрифт для отладки
        self.debug_font = pygame.font.Font(None, 20) 
        
        # Попытка загрузки ассетов (спрайтов)
        try:
            self.import_assets()
        except: pass 
            
        # Инициализация словаря анимаций (или создание заглушек, если загрузка не удалась)
        if not hasattr(self, 'animations') or not self.animations[self.status]:
            self.animations = {'idle': [], 'run': [], 'jump': [], 'fall': [], 'attack': [], 'dash': [], 'roll': [], 'wall_slide': []}
            s = pygame.Surface((32, 64)); s.fill('green')
            for key in self.animations: self.animations[key].append(s)

        # Установка первого кадра
        self.image = self.animations[self.status][self.frame_index]

        # --- Физика ---
        self.direction = pygame.math.Vector2() 
        self.pos = pygame.math.Vector2(self.rect.topleft)
        self.speed = PLAYER_SPEED
        self.obstacle_sprites = obstacle_sprites # Группа объектов для коллизии
        
        # Флаги состояний физики
        self.on_ground = False
        self.was_on_ground = False 
        self.on_wall = False
        self.wall_direction = 0 
        self.jump_force = JUMP_FORCE

        # Ссылки на группы спрайтов для взаимодействия
        self.all_sprites_ref = all_sprites_ref 
        self.attack_sprites_ref = attack_sprites_ref
        self.debuff_manager = debuff_manager_ref
        self.particles_ref = None 

        # --- Механики движения (Дэш, Перекат) ---
        self.is_dashing = False
        self.dash_timer = 0
        self.dash_echo_timer = 0        # Таймер для эффекта "эха" (остаточного изображения)
        self.dash_cooldown_current = 0 
        
        self.is_rolling = False
        self.roll_timer = 0
        self.roll_cooldown = 0
        
        # --- Бой и Урон ---
        self.is_invincible_after_hit = False # Неуязвимость после получения урона
        self.hit_timer = 0 
        self.invincible = False              # Неуязвимость (например, во время переката)
        self.is_attacking = False
        self.attack_timer = 0
        self.knockback_timer = 0             # Таймер отбрасывания
        
        self.magic_cooldown_timer = 0

        # --- Game Feel (Улучшение ощущений от управления) ---
        self.coyote_timer = 0       # "Время койота" (прыжок после схода с платформы)
        self.jump_buffer_timer = 0  # Запоминание нажатия прыжка перед приземлением
        
        # Таймеры частиц
        self.run_dust_timer = 0
        self.wall_dust_timer = 0

        # --- Ресурсы Персонажа ---
        self.candle_amount = STARTING_CANDLES 
        self.max_hp = MAX_TOTAL_HP 
        self.current_hp = self.max_hp
        
        self.will_charges = WILL_MAX_CHARGES 
        self.will_max_charges = WILL_MAX_CHARGES
        self.will_regen_timer = 0.0 
        self.will_regen_cooldown = WILL_REGEN_TIME

        # Статы прогрессии
        self.souls = 0; self.coins = 0; self.damage_level = 0; self.hp_level = 0
        self.base_damage = ATTACK_DAMAGE; self.base_speed = PLAYER_SPEED

        # Инвентарь и Способности
        self.inventory = Inventory() 
        self.abilities = {'double_jump': False, 'dash': False}
        self.jump_count = 0 
        
        # Оружие
        self.weapon_inventory = [WEAPON_SWORD, WEAPON_DAGGER, WEAPON_AXE]
        self.current_weapon_index = 0
        self.current_weapon = self.weapon_inventory[self.current_weapon_index]
        
        # Таймеры DoT (Damage over Time) от дебафов
        self.dot_timer_chaos = 0.0 
        self.dot_timer_bleed = 0.0 
        
        # Глобальное состояние мира (для сохранений)
        self.saved_npcs_count = 0 
        self.world_state = []

    def import_assets(self):
        """Загрузка анимаций из папок."""
        character_path = 'graphics/player/'
        self.animations = {'idle': [], 'run': [], 'jump': [], 'fall': [], 'attack': [], 'dash': [], 'roll': [], 'wall_slide': []}
        for animation in self.animations.keys():
            full_path = character_path + animation
            self.animations[animation] = import_folder(full_path)

    def get_status(self):
        """Определение текущего статуса анимации на основе физики."""
        if self.knockback_timer > 0: self.status = 'fall'; return 
        if self.is_dashing: self.status = 'dash'; return
        if self.is_rolling: self.status = 'roll'; return
        if self.is_attacking: self.status = 'attack'; return
        if self.on_wall and not self.on_ground and self.direction.y > 0: self.status = 'wall_slide'; return
        if self.direction.y < 0: self.status = 'jump'; return
        elif self.direction.y > 1 and not self.on_ground: self.status = 'fall'; return
        if self.direction.x != 0: self.status = 'run'; return
        self.status = 'idle'

    def animate(self, dt):
        """Управление воспроизведением кадров анимации."""
        anim_key = self.status
        # Если нет анимации скольжения, используем падение
        if self.status == 'wall_slide' and not self.animations.get('wall_slide'):
            anim_key = 'fall'
        
        animation = self.animations[anim_key]
        if not animation: 
            current_frame = pygame.Surface((32, 64))
        else:
            self.frame_index += self.animation_speed 
            if self.frame_index >= len(animation):
                self.frame_index = 0
                # Если закончилась анимация атаки, сбрасываем флаг
                if self.status == 'attack': self.is_attacking = False 
            current_frame = animation[int(self.frame_index)].copy()

        # Цветовая кодировка состояний (для отладки или визуального стиля)
        state_colors = {
            'idle': '#32CD32', 'run': '#1E90FF', 'jump': '#FFD700', 'fall': '#FF8C00', 
            'attack': '#DC143C', 'dash': '#00FFFF', 'roll': '#9370DB', 'wall_slide': '#8B4513'
        }
        
        # Эффект мерцания при получении урона
        if self.is_invincible_after_hit:
             color = 'white' if int(pygame.time.get_ticks() / 100) % 2 == 0 else 'red'
        else:
             color = state_colors.get(self.status, 'white')
        
        current_frame.fill(color) 

        # Отражение спрайта по горизонтали
        if self.status == 'wall_slide':
            if self.wall_direction == -1: self.image = pygame.transform.flip(current_frame, True, False)
            else: self.image = current_frame
        else:
            if not self.is_facing_right: self.image = pygame.transform.flip(current_frame, True, False)
            else: self.image = current_frame

        # Визуализация оружия во время атаки (простая геометрия)
        if self.status == 'attack':
            w_color = self.current_weapon.color
            w_type = self.current_weapon.type
            center_x = 16; center_y = 32
            
            if self.is_facing_right: start_pos = (center_x, center_y); end_pos = (30, 32)
            else: start_pos = (center_x, center_y); end_pos = (2, 32)
            
            # Разная отрисовка для разных типов оружия
            if w_type == 'light': pygame.draw.line(self.image, w_color, (start_pos[0], start_pos[1] + 5), end_pos, 3)
            elif w_type == 'medium': pygame.draw.line(self.image, w_color, start_pos, end_pos, 4)
            elif w_type == 'heavy': 
                pygame.draw.line(self.image, w_color, start_pos, end_pos, 6)
                pygame.draw.circle(self.image, w_color, end_pos, 5)

        # Отрисовка отладочного текста над игроком
        text_surf = self.debug_font.render(self.status.upper(), True, 'white')
        text_rect = text_surf.get_rect(center=(16, 16))
        shadow_surf = self.debug_font.render(self.status.upper(), True, 'black')
        self.image.blit(shadow_surf, (text_rect.x + 1, text_rect.y + 1))
        self.image.blit(text_surf, text_rect)

        # Корректировка хитбокса (rect)
        if self.on_ground: self.rect = self.image.get_rect(midbottom = self.rect.midbottom)
        else: self.rect = self.image.get_rect(center = self.rect.center)

    def flicker(self):
        """Метод для эффектов мерцания (пока пуст)."""
        pass
            
    def buffer_jump(self):
        """Запоминание нажатия прыжка."""
        self.jump_buffer_timer = JUMP_BUFFER_TIME

    def input(self):
        """Обработка ввода игрока."""
        if self.knockback_timer > 0: return # Блокировка управления при ударе

        keys = pygame.key.get_pressed()
        mouse = pygame.mouse.get_pressed()
        
        # Движение (нельзя менять направление в рывке или перекате)
        if not self.is_dashing and not self.is_rolling:
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]: self.direction.x = 1
            elif keys[pygame.K_a] or keys[pygame.K_LEFT]: self.direction.x = -1
            else: self.direction.x = 0
            
            # Атака (ЛКМ или J)
            if mouse[0] or keys[pygame.K_j]: self.attack()
            
            # Магия (ПКМ или K)
            if (mouse[2] or keys[pygame.K_k]) and self.magic_cooldown_timer <= 0:
                self.shoot_magic()

            # Способности
            if keys[pygame.K_z] and self.on_ground and self.roll_cooldown <= 0: self.perform_roll()
            if keys[pygame.K_LSHIFT] and self.abilities['dash']: self.perform_dash()

    def shoot_magic(self):
        """Логика стрельбы магическим снарядом."""
        if self.will_charges >= MAGIC_COST:
            self.will_charges -= MAGIC_COST
            self.magic_cooldown_timer = MAGIC_COOLDOWN
            
            # Направление стрельбы зависит от направления взгляда
            direction = pygame.math.Vector2(1, 0) if self.is_facing_right else pygame.math.Vector2(-1, 0)
            
            damage = self.base_damage * 1.5 
            
            # Создание снаряда (добавляется только в визуальную группу all_sprites_ref)
            Projectile(
                pos=self.rect.center, 
                direction=direction, 
                groups=[self.all_sprites_ref], # Важно: только визуально, физика отдельно
                obstacles=self.obstacle_sprites, 
                damage=damage, 
                speed=MAGIC_SPEED, 
                color='cyan', 
                owner_type='player'
            )
            
            self.audio_manager.play_sfx('attack')
            print("Магический выстрел!")
        else:
            print("Не хватает воли!")

    def switch_weapon(self):
        """Смена оружия из инвентаря."""
        self.current_weapon_index = (self.current_weapon_index + 1) % len(self.weapon_inventory)
        self.current_weapon = self.weapon_inventory[self.current_weapon_index]
        print(f"Оружие: {self.current_weapon.name}")

    def heal_with_will(self):
        """Лечение за счет ресурса Воли."""
        if self.will_charges >= 1:
            if self.current_hp < self.max_hp:
                self.will_charges -= 1
                heal_amount = HITS_PER_CANDLE 
                # Проверка дебафа на лечение
                healing_mod = self.debuff_manager.get_debuff_modifier('healing_down')
                if healing_mod < 1.0: heal_amount = 1
                self.current_hp = min(self.current_hp + heal_amount, self.max_hp)
                print(f"Воля использована! HP: {self.current_hp}/{self.max_hp}")

    def check_jump_conditions(self):
        """Проверка условий для прыжка (обычный, койота, от стены, двойной)."""
        if self.jump_buffer_timer > 0:
            if self.coyote_timer > 0:
                self.jump(); self.jump_buffer_timer = 0; self.coyote_timer = 0; self.jump_count = 1
            elif self.on_wall:
                self.wall_jump(); self.jump_buffer_timer = 0; self.jump_count = 1
            elif self.abilities['double_jump'] and self.jump_count < 2:
                self.jump(); self.jump_buffer_timer = 0; self.jump_count += 1; print("Двойной прыжок!")

    def jump(self):
        """Логика прыжка."""
        self.direction.y = self.jump_force; self.on_ground = False
        if self.particles_ref:
            for _ in range(5): Particle(self.rect.midbottom, [self.all_sprites_ref, self.particles_ref], 'dust')
        self.audio_manager.play_sfx('jump')

    def wall_jump(self):
        """Логика прыжка от стены."""
        self.direction.y = WALL_JUMP_FORCE_Y
        self.direction.x = -self.wall_direction * (WALL_JUMP_FORCE_X / self.speed)
        self.pos.x += self.direction.x * 10 
        self.on_wall = False; self.on_ground = False
        if self.particles_ref:
            pos = self.rect.midleft if self.wall_direction == 1 else self.rect.midright
            for _ in range(5): Particle(pos, [self.all_sprites_ref, self.particles_ref], 'dust')
        self.audio_manager.play_sfx('jump')

    def perform_roll(self):
        """Активация переката (неуязвимость)."""
        if not self.is_rolling:
            self.is_rolling = True; self.roll_timer = ROLL_DURATION; self.invincible = True; self.direction.y = 0 
            if self.direction.x == 0: self.direction.x = 1 if self.is_facing_right else -1
            print("Перекат!")

    def perform_dash(self):
        """Активация рывка (быстрое перемещение)."""
        if not self.is_dashing and self.dash_cooldown_current <= 0:
            self.is_dashing = True; self.dash_timer = DASH_DURATION; self.dash_echo_timer = 0; self.dash_cooldown_current = DASH_COOLDOWN 
            self.direction.y = 0 
            if self.direction.x == 0: self.direction.x = 1 if self.is_facing_right else -1
            self.audio_manager.play_sfx('dash'); print("Рывок!")

    def apply_gravity(self, dt):
        """Применение гравитации."""
        if not self.is_dashing:
            self.direction.y += GRAVITY
            # Скольжение по стене замедляет падение
            if self.on_wall and self.direction.y > 0:
                if self.direction.y > WALL_SLIDE_SPEED: self.direction.y = WALL_SLIDE_SPEED
            else:
                # Ограничение максимальной скорости падения (Terminal Velocity)
                if self.direction.y > 20: self.direction.y = 20

    def move(self, dt):
        """Основной метод перемещения и коллизий."""
        if self.on_ground: self.on_ground = False 
        self.on_wall = False 
        
        # Расчет скорости с учетом модификаторов (дебафов)
        speed = self.speed * self.get_speed_modifier()
        if self.knockback_timer > 0: speed = KNOCKBACK_SPEED
        elif self.is_dashing:
            speed = DASH_SPEED
            if self.direction.x == 0: self.direction.x = 1 if self.is_facing_right else -1
        elif self.is_rolling: speed = ROLL_SPEED
        
        # Горизонтальное движение
        self.pos.x += self.direction.x * speed * dt 
        self.rect.x = round(self.pos.x)
        self.collision_check('horizontal')

        # Вертикальное движение
        self.apply_gravity(dt)
        self.pos.y += self.direction.y * 60 * dt 
        self.rect.y = round(self.pos.y) 
        self.collision_check('vertical')

        # Обработка состояния "на земле" и частиц бега
        if self.on_ground:
            self.coyote_timer = COYOTE_TIME
            if self.direction.x != 0 and not self.is_dashing and not self.is_rolling and self.knockback_timer <= 0:
                self.run_dust_timer += dt
                if self.run_dust_timer > 0.15: 
                    self.run_dust_timer = 0
                    if self.particles_ref:
                         pos = self.rect.bottomleft if self.direction.x > 0 else self.rect.bottomright
                         Particle(pos, [self.all_sprites_ref, self.particles_ref], 'run')
        else:
            if self.coyote_timer > 0: self.coyote_timer -= dt

        # Частицы скольжения по стене
        if self.on_wall and self.direction.y > 0:
            self.wall_dust_timer += dt
            if self.wall_dust_timer > 0.1:
                self.wall_dust_timer = 0
                if self.particles_ref:
                    pos = self.rect.midleft if self.wall_direction == 1 else self.rect.midright
                    Particle(pos, [self.all_sprites_ref, self.particles_ref], 'wall')

    def collision_check(self, direction):
        """Проверка столкновений со стенами и полом."""
        if direction == 'horizontal':
            for sprite in self.obstacle_sprites:
                if sprite.rect.colliderect(self.rect):
                    if self.direction.x > 0: 
                        self.rect.right = sprite.rect.left
                        if not self.on_ground and self.direction.y > 0: self.on_wall = True; self.wall_direction = 1
                    if self.direction.x < 0: 
                        self.rect.left = sprite.rect.right
                        if not self.on_ground and self.direction.y > 0: self.on_wall = True; self.wall_direction = -1
                    self.pos.x = self.rect.x 
        if direction == 'vertical':
            for sprite in self.obstacle_sprites:
                if sprite.rect.colliderect(self.rect):
                    if self.direction.y > 0: 
                        self.rect.bottom = sprite.rect.top
                        self.on_ground = True; self.on_wall = False; self.jump_count = 0 
                    if self.direction.y < 0: 
                        self.rect.top = sprite.rect.bottom
                        self.direction.y = 0 
                    if not self.is_dashing: self.direction.y = 0 
                    self.pos.y = self.rect.y 

    def get_damage(self, amount=1, source='enemy'):
        """Получение урона."""
        if not self.is_invincible_after_hit and not self.invincible:
            final_damage = amount
            if source == 'enemy':
                # Дебаф на защиту
                defense_mod = self.debuff_manager.get_debuff_modifier('defense_down')
                if defense_mod > 1.0: final_damage = 2 
            
            # Проверка артефакта "Броня Пустоты" (шанс блока)
            has_armor = self.inventory.get_item_by_name("Броня Пустоты")
            if has_armor:
                if random.random() < 0.3:
                    print("БРОНЯ ЗАБЛОКИРОВАЛА УРОН!")
                    self.audio_manager.play_sfx('collect') 
                    return 

            self.current_hp -= final_damage
            
            # Настройка состояния после удара
            self.is_invincible_after_hit = True
            self.hit_timer = INVULNERABILITY_DURATION
            self.knockback_timer = KNOCKBACK_DURATION
            self.direction.y = KNOCKBACK_FORCE_Y
            self.direction.x = -1 if self.is_facing_right else 1
            
            if self.shake_callback: self.shake_callback(intensity=10, duration=15)
            self.audio_manager.play_sfx('hit')
            print(f"Урон ({source}): {final_damage}. HP: {self.current_hp}/{self.max_hp}")
            if self.current_hp <= 0: self.die()

    def attack(self):
        """Логика атаки ближнего боя."""
        if not self.is_attacking and not self.is_dashing and not self.is_rolling and self.knockback_timer <= 0:
            self.is_attacking = True
            weapon = self.current_weapon
            self.attack_timer = weapon.cooldown
            direction = 1 if self.is_facing_right else -1
            total_damage = self.get_base_damage() * weapon.get_damage_modifier()
            
            # Создание объекта атаки (хитбокса)
            Attack(self.rect, direction, [self.all_sprites_ref, self.attack_sprites_ref], 
                   total_damage, ATTACK_DURATION, weapon.range_size, weapon.color)
            self.audio_manager.play_sfx('attack')
            
    def handle_timers(self, dt):
        """Обновление всех таймеров и кулдаунов."""
        if self.knockback_timer > 0: self.knockback_timer -= dt
        
        # Кулдаун магии
        if self.magic_cooldown_timer > 0: self.magic_cooldown_timer -= dt

        # Логика рывка
        if self.is_dashing:
            self.dash_timer -= dt
            self.dash_echo_timer -= dt
            if self.dash_echo_timer <= 0:
                if self.particles_ref: AfterImage(self, [self.all_sprites_ref, self.particles_ref])
                self.dash_echo_timer = 0.05 
            if self.dash_timer <= 0: self.is_dashing = False; self.direction.x = 0 
        
        if self.dash_cooldown_current > 0: self.dash_cooldown_current -= dt
        if self.jump_buffer_timer > 0: self.jump_buffer_timer -= dt

        # Логика переката
        if self.is_rolling:
            self.roll_timer -= dt
            if self.roll_timer <= 0: self.is_rolling = False; self.invincible = False; self.direction.x = 0; self.roll_cooldown = ROLL_COOLDOWN

        if self.roll_cooldown > 0: self.roll_cooldown -= dt
        if self.is_attacking:
            self.attack_timer -= dt
            if self.attack_timer <= 0: self.is_attacking = False
        if self.is_invincible_after_hit:
            self.hit_timer -= dt * 1000
            if self.hit_timer <= 0: self.is_invincible_after_hit = False
            
        # Регенерация Воли
        if self.will_charges < self.will_max_charges:
            self.will_regen_timer += dt
            if self.will_regen_timer >= self.will_regen_cooldown:
                self.will_charges += 1; self.will_regen_timer = 0.0; print("Воля восстановлена (авто)")
        
        # DoT эффекты (Урон со временем)
        if self.debuff_manager.is_debuff_active('Хаос магии'):
            self.dot_timer_chaos += dt
            if self.dot_timer_chaos >= 30.0: 
                self.current_hp = max(0, self.current_hp - 1); self.dot_timer_chaos = 0.0
                if self.current_hp <= 0: self.die()
                
        if self.debuff_manager.is_debuff_active('Неисцелимая рана'):
            self.dot_timer_bleed += dt
            if self.dot_timer_bleed >= 5.0: 
                self.current_hp = max(0, self.current_hp - 1); self.dot_timer_bleed = 0.0
                if self.current_hp <= 0: self.die()

    def check_interaction(self):
        """Проверка взаимодействия с NPC и Торговцами."""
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

    def apply_artifact_buffs(self):
        """Пересчет статов с учетом уровня, артефактов и дебафов."""
        # Базовый урон + уровень
        self.base_damage = ATTACK_DAMAGE + (self.damage_level * DAMAGE_BONUS_PER_LEVEL)
        
        # Бонусы к HP
        extra = self.hp_level * HP_BONUS_PER_LEVEL
        buffs = self.inventory.get_active_buffs()
        extra += buffs.get('hp_max', 0)
        
        # Модификатор урона от дебафов
        damage_mod = self.debuff_manager.get_debuff_modifier('damage_up')
        self.base_damage *= damage_mod

        # Штрафы к HP от проклятий
        hp_penalty = 0
        if self.debuff_manager.is_debuff_active('Мёртвая земля'): hp_penalty += 3
        if self.debuff_manager.is_debuff_active('Ледяное одиночество'): hp_penalty += 5
        if self.debuff_manager.is_debuff_active('Проклятие храма'): hp_penalty += 4
        
        self.candle_amount = max(1, STARTING_CANDLES + extra - hp_penalty)
        self.max_hp = self.candle_amount * HITS_PER_CANDLE 
        self.current_hp = min(self.current_hp, self.max_hp)
        
        # Бонус урона от артефактов
        if 'damage_up' in buffs: self.base_damage *= (1 + buffs['damage_up'])

    def get_base_damage(self): return self.base_damage
    def get_speed_modifier(self): return self.debuff_manager.get_debuff_modifier('speed')
    def die(self): print("Игрок мертв"); self.current_hp = 0

    def update(self, dt):
        """Главный цикл обновления игрока."""
        self.apply_artifact_buffs()
        self.handle_timers(dt)
        self.was_on_ground = self.on_ground 
        
        # Обновление направления взгляда
        if not self.is_invincible_after_hit:
            if not (self.is_dashing or self.is_rolling):
                if self.direction.x > 0: self.is_facing_right = True
                elif self.direction.x < 0: self.is_facing_right = False
        
        self.get_status() 
        self.input()
        self.check_jump_conditions()
        self.move(dt)
        
        # Эффект приземления
        if not self.was_on_ground and self.on_ground:
            if self.particles_ref:
                Particle(self.rect.bottomleft, [self.all_sprites_ref, self.particles_ref], 'land')
                Particle(self.rect.bottomright, [self.all_sprites_ref, self.particles_ref], 'land')
        
        self.animate(dt) 
        self.flicker() 
        
    def get_save_data(self):
        """Сбор данных для сохранения."""
        return {
            'pos_x': self.rect.x, 'pos_y': self.rect.y,
            'souls': self.souls, 'coins': self.coins,
            'damage_level': self.damage_level, 'hp_level': self.hp_level,
            'abilities': self.abilities, 'saved_npcs_count': self.saved_npcs_count,
            'world_state': self.world_state,
            # [НОВЫЕ ПОЛЯ]
            'current_level': getattr(self, 'current_level', 1),
            'xp_current': getattr(self, 'xp_current', 0),
            'skill_points': getattr(self, 'skill_points', 0),
            'will_max_charges': self.will_max_charges
        }

    def load_save_data(self, data):
        """Загрузка данных из сохранения."""
        self.rect.x = data.get('pos_x', 200)
        self.rect.y = data.get('pos_y', 200)
        self.souls = data.get('souls', 0)
        self.coins = data.get('coins', 0)
        self.damage_level = data.get('damage_level', 0)
        self.hp_level = data.get('hp_level', 0)
        self.abilities = data.get('abilities', {})
        self.saved_npcs_count = data.get('saved_npcs_count', 0)
        self.world_state = data.get('world_state', [])
        
        # [НОВЫЕ ПОЛЯ]
        self.current_level = data.get('current_level', 1)
        self.xp_current = data.get('xp_current', 0)
        self.skill_points = data.get('skill_points', 0)
        self.will_max_charges = data.get('will_max_charges', 3)
        self.will_charges = self.will_max_charges # Восстановить ману при загрузке