# src/player.py
import pygame
from src.settings import *
from src.attack import Attack
from src.inventory import Inventory, Artifact

class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, obstacle_sprites, all_sprites_ref, attack_sprites_ref, debuff_manager_ref):
        super().__init__(groups)
        # Визуальная часть
        self.image = pygame.Surface((32, 64))
        self.image.fill(COLOR_PLAYER)
        self.rect = self.image.get_rect(topleft=pos)
        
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

        # Состояние
        self.status = 'idle'
        self.is_dashing = False
        self.dash_timer = 0
        self.invincible = False
        self.dash_direction = 0 

        # Боевые характеристики
        self.max_candles = MAX_CANDLES
        self.candles = self.max_candles
        self.is_attacking = False
        self.attack_timer = 0
        
        self.hit_timer = 0
        self.is_invincible_after_hit = False

        # Система Воли
        self.will_charges = 0
        self.will_max_charges = WILL_MAX_CHARGES
        self.will_timer = 0.0

        # Система Прогрессии
        self.souls = 0       
        self.coins = 0       
        self.damage_level = 0
        self.hp_level = 0
        self.base_damage = PLAYER_DAMAGE
        self.base_speed = PLAYER_SPEED

        # Инвентарь
        self.inventory = Inventory() 
        
        # [ОЧИЩЕНО] Тестовые артефакты убраны для чистого старта игры.
        # Раскомментируйте для отладки:
        # self.inventory.add_artifact(Artifact("Кристалл Скорости", "Ускоряет игрока.", 'speed_up', 0.1))

    def apply_gravity(self, dt):
        """Применение гравитации."""
        self.direction.y += GRAVITY
        if self.direction.y > 20: 
            self.direction.y = 20

    def jump(self):
        """Прыжок."""
        if self.on_ground:
            self.direction.y = self.jump_force
            self.on_ground = False

    def dash(self):
        """Рывок и неуязвимость."""
        if not self.is_dashing:
            self.is_dashing = True
            self.invincible = True
            self.dash_timer = DASH_DURATION
            
            if self.direction.x != 0:
                self.dash_direction = self.direction.x
            else:
                self.dash_direction = 1 
            
            self.image.fill('blue') # Визуальный эффект рывка

    def input(self):
        keys = pygame.key.get_pressed()
        mouse = pygame.mouse.get_pressed()

        # Блокируем обычный ввод во время рывка
        if not self.is_dashing:
            # Движение
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]: self.direction.x = 1
            elif keys[pygame.K_a] or keys[pygame.K_LEFT]: self.direction.x = -1
            else: self.direction.x = 0

            # Прыжок
            if keys[pygame.K_SPACE] and self.on_ground:
                self.jump()

            # Атака (ЛКМ или J)
            if mouse[0] or keys[pygame.K_j]:
                self.attack()

        # Рывок (Shift)
        if keys[pygame.K_LSHIFT]:
            self.dash()

        # Расходник (R)
        if keys[pygame.K_r]:
            self.use_first_consumable()

        # Взаимодействие (E)
        if keys[pygame.K_e]:
            self.check_interaction()

    def move(self, dt):
        """Физика движения."""
        if self.on_ground:
            self.on_ground = False 
        
        # Расчет скорости
        speed_modifier = self.get_speed_modifier()
        horizontal_speed = self.base_speed * speed_modifier
        
        if self.is_dashing:
            horizontal_speed = DASH_SPEED
            self.direction.x = self.dash_direction

        # Горизонтальное движение
        self.pos.x += self.direction.x * horizontal_speed * dt 
        self.rect.x = round(self.pos.x)
        self.collision_check('horizontal')

        # Вертикальное движение
        self.apply_gravity(dt)
        # Вертикальная скорость не должна зависеть от модификаторов бега, только гравитация
        self.pos.y += self.direction.y * 60 * dt 
        self.rect.y = round(self.pos.y) 
        self.collision_check('vertical')

    def update(self, dt):
        self.apply_artifact_buffs()
        self.handle_timers(dt)
        
        # 1. Получение статуса и логика движения
        self.get_status() # <-- НОВЫЙ ВЫЗОВ
        if not self.is_dashing:
            self.input()
        self.move(dt)
        
        # 2. Визуальная обратная связь по статусу (ВРЕМЕННО, пока нет текстур)
        if self.status == 'dash':
            self.image.fill('blue')
        elif self.status == 'attack':
            self.image.fill('yellow')
        elif self.status == 'jump' or self.status == 'fall':
            self.image.fill('white')
        elif self.status == 'run':
            self.image.fill('red')
        else:
            self.image.fill(COLOR_PLAYER)

    def collision_check(self, direction):
        """Коллизии со стенами и полом."""
        hit_list = pygame.sprite.spritecollide(self, self.obstacle_sprites, False)

        if hit_list:
            if direction == 'horizontal':
                for sprite in hit_list:
                    if self.direction.x > 0:
                        self.rect.right = sprite.rect.left
                    if self.direction.x < 0:
                        self.rect.left = sprite.rect.right
                    self.pos.x = self.rect.x

            if direction == 'vertical':
                for sprite in hit_list:
                    if self.direction.y > 0:
                        self.rect.bottom = sprite.rect.top
                        self.on_ground = True
                    if self.direction.y < 0:
                        self.rect.top = sprite.rect.bottom
                    self.direction.y = 0
                    self.pos.y = self.rect.y

    def get_damage(self):
        """Получение урона."""
        if not self.is_invincible_after_hit and not self.is_dashing:
            self.candles -= 1
            self.is_invincible_after_hit = True
            self.hit_timer = INVULNERABILITY_DURATION
            print(f"Свеча погасла! Осталось: {self.candles}")
            if self.candles <= 0:
                self.die()

    def die(self):
        print("Герой окончательно забыт...")
        self.candles = self.max_candles
        self.pos = pygame.math.Vector2(100, 100) # Респаун

    def attack(self):
        """Запускает атаку ближнего боя и создает хитбокс."""
        # 1. Рассчитываем кулдаун с учетом дебафов
        cooldown_modifier = self.debuff_manager.get_debuff_modifier('attack_cooldown')
        current_cooldown = ATTACK_COOLDOWN * cooldown_modifier
        
        if not self.is_attacking and not self.is_dashing:
            self.is_attacking = True
            self.attack_timer = current_cooldown
            
            # Определяем направление атаки
            attack_dir = self.direction.x if self.direction.x != 0 else 1 
            
            # Создаем хитбокс
            print(f"Атака! Урон: {self.get_base_damage()}")
            Attack(self.rect, attack_dir, [self.all_sprites_ref, self.attack_sprites_ref], self.get_base_damage())

    def handle_timers(self, dt):
        """Обновление таймеров."""
        # Рывок
        if self.is_dashing:
            self.dash_timer -= dt
            if self.dash_timer <= 0:
                self.is_dashing = False
                self.invincible = False
                self.image.fill(COLOR_PLAYER)

        # Атака
        if self.is_attacking:
            self.attack_timer -= dt
            if self.attack_timer <= 0:
                self.is_attacking = False

        # Неуязвимость
        if self.is_invincible_after_hit:
            self.hit_timer -= dt
            if self.hit_timer <= 0:
                self.is_invincible_after_hit = False

        # Накопление Воли
        if self.will_charges < self.will_max_charges:
            self.will_timer += dt
            if self.will_timer >= WILL_ACCUMULATION_TIME:
                self.will_charges += 1
                self.will_timer = 0.0
                print(f"Накоплен заряд Воли. ({self.will_charges}/{self.will_max_charges})")

    def use_first_consumable(self):
        """Использует первый предмет из списка (для R)."""
        if self.inventory.items:
            item_to_use = self.inventory.items[0]
            self.use_consumable(item_to_use.name) 
        else:
            print("Инвентарь расходников пуст.")

    def use_consumable(self, item_name):
        """Использует расходный предмет по имени."""
        item_to_use = self.inventory.get_item_by_name(item_name) 
        
        if item_to_use:
            print(f"Использован предмет: {item_to_use.name}")
            
            if item_to_use.effect == 'Heal_1_Candle':
                if self.candles < self.max_candles:
                    self.candles = min(self.candles + 1, self.max_candles)
                    print(f"HP восстановлено! {self.candles}/{self.max_candles}")
                else:
                    print("HP уже полное.")
                    return False
            
            elif item_to_use.effect == 'Souls_50':
                self.souls += 50
                print(f"Получено 50 Душ. Стало: {self.souls}")
                
            self.inventory.remove_item(item_to_use) 
            return True
        return False

    def check_interaction(self):
        """Проверяет взаимодействие с NPC."""
        try:
            from src.npc import Vendor 
        except ImportError:
            return

        for sprite in self.all_sprites_ref:
            if isinstance(sprite, Vendor): 
                distance = self.rect.centerx - sprite.rect.centerx
                # Проверка дистанции
                if abs(distance) < 50 and abs(self.rect.bottom - sprite.rect.bottom) < 50:
                    if sprite.is_interacting:
                        sprite.end_interaction()
                    else:
                        sprite.start_interaction()
                    return

    def apply_artifact_buffs(self):
        """Расчет характеристик."""
        buffs = self.inventory.get_active_buffs()
        
        artifact_hp_bonus = buffs.get('hp_max', 0)
        progression_hp_bonus = self.hp_level * HP_BONUS_PER_LEVEL

        new_max_candles = MAX_CANDLES + artifact_hp_bonus + progression_hp_bonus
        
        # Если макс HP выросло, добавляем текущее HP
        if new_max_candles > self.max_candles:
            diff = new_max_candles - self.max_candles
            self.candles += diff
            
        self.max_candles = new_max_candles
        if self.candles > self.max_candles:
            self.candles = self.max_candles

    def get_speed_modifier(self):
        """Модификаторы скорости."""
        debuff_mod = self.debuff_manager.get_debuff_modifier('speed')
        artifact_buff = self.inventory.get_active_buffs().get('speed_up', 0)
        return debuff_mod * (1.0 + artifact_buff)
    
    def get_base_damage(self):
        """Модификаторы урона."""
        progression_bonus = self.damage_level * DAMAGE_BONUS_PER_LEVEL
        return self.base_damage + progression_bonus
    
    def get_status(self):
        """Определяет текущее состояние игрока для анимации."""
        
        # Приоритет отдается действиям: dash, attack
        if self.is_dashing:
            self.status = 'dash'
            return
            
        if self.is_attacking:
            self.status = 'attack'
            return

        # Прыжок/Падение
        if self.direction.y < 0:
            self.status = 'jump'
            return
        elif self.direction.y > 1 and not self.on_ground: # direction.y > 1, так как гравитация всегда немного тянет вниз
            self.status = 'fall'
            return

        # Бег
        if self.direction.x != 0:
            self.status = 'run'
            return
        
        # Простой
        self.status = 'idle'