# src/player.py
import pygame
from src.settings import *
from src.attack import Attack
from src.inventory import Inventory, Artifact

class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, obstacle_sprites, all_sprites_ref, attack_sprites_ref, debuff_manager_ref):
        super().__init__(groups)
        # Визуальная часть (пока просто квадрат)
        self.image = pygame.Surface((32, 64))
        self.image.fill(COLOR_PLAYER)
        self.rect = self.image.get_rect(topleft=pos)
        
        # Физика
        self.direction = pygame.math.Vector2() # x: -1, 0, 1; y: гравитация
        self.pos = pygame.math.Vector2(self.rect.topleft)
        self.speed = PLAYER_SPEED
        self.obstacle_sprites = obstacle_sprites # С чем мы сталкиваемся
        self.on_ground = False
        self.jump_force = JUMP_FORCE

        # Ссылки для создания хитбокса
        self.all_sprites_ref = all_sprites_ref 
        self.attack_sprites_ref = attack_sprites_ref

        # Текущее состояние (позже будем использовать для анимации)
        self.status = 'idle'

        # НОВЫЕ ПОЛЯ ДЛЯ РЫВКА
        self.is_dashing = False
        self.dash_timer = 0
        self.invincible = False
        self.dash_direction = 0 # Хранит направление рывка

        # Боевые характеристики
        self.candles = MAX_CANDLES
        self.is_attacking = False
        self.attack_timer = 0
        
        # Таймер неуязвимости после получения урона
        self.hit_timer = 0
        self.is_invincible_after_hit = False

        # Система Воли (Willpower)
        self.will_charges = 0
        self.will_max_charges = WILL_MAX_CHARGES
        self.will_timer = 0.0 # Текущее время накопления (от 0.0 до 45.0)

        # --- Система Прогрессии ---
        self.souls = 0       # Валюта для улучшений
        self.coins = 0       # Валюта для покупки предметов
        
        self.damage_level = 0  # Уровень урона (макс 5)
        self.hp_level = 0      # Уровень HP (макс 5)

        # Система Инвентаря
        self.inventory = Inventory() 

        # Добавим стартовый артефакт для теста
        self.inventory.add_artifact(Artifact("Кристалл Скорости", "Ускоряет игрока.", 'speed_up', 0.1))
        self.inventory.add_artifact(Artifact("Осколок Свечи", "Добавляет 1 HP.", 'hp_max', 1))

        # Обновим MAX_CANDLES, чтобы UI это видел
        self.max_candles = MAX_CANDLES # Используем переменную

        # Ссылка на Менеджер Дебафов
        self.debuff_manager = debuff_manager_ref

        # НОВЫЙ БАЗОВЫЙ УРОН и СКОРОСТЬ
        self.base_damage = PLAYER_DAMAGE
        self.base_speed = PLAYER_SPEED

    def apply_gravity(self, dt):
        """Применение гравитации к вертикальной скорости"""
        # Увеличиваем вертикальную скорость с учетом dt
        self.direction.y += GRAVITY
        
        # Ограничиваем скорость падения (во избежание пролета сквозь пол)
        if self.direction.y > 20: 
            self.direction.y = 20

    def jump(self):
        """Прыжок с проверкой, что мы стоим на земле"""
        if self.on_ground:
            self.direction.y = self.jump_force
            self.on_ground = False # Мы в воздухе

    def dash(self):
        """Активирует рывок и неуязвимость"""
        if not self.is_dashing:
            self.is_dashing = True
            self.invincible = True # Неуязвимость на время рывка (0.5 сек)
            self.dash_timer = DASH_DURATION # Константа из settings.py
            
            # Определяем направление рывка
            if self.direction.x != 0:
                self.dash_direction = self.direction.x # В сторону движения
            else:
                # Если стоим, рывок вправо (или в сторону, которую выберет игрок)
                self.dash_direction = 1 
            
            # Визуальный эффект (синий цвет для индикации неуязвимости/рывка)
            self.image.fill('blue')

    def input(self):
        keys = pygame.key.get_pressed()
        mouse = pygame.mouse.get_pressed()

        if not self.is_dashing:
            # Движение
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]: self.direction.x = 1
            elif keys[pygame.K_a] or keys[pygame.K_LEFT]: self.direction.x = -1
            else: self.direction.x = 0

            # Прыжок
            if keys[pygame.K_SPACE] and self.on_ground:
                self.jump()

            # Атака (Левая кнопка мыши или J)
            if mouse[0] or keys[pygame.K_j]:
                self.attack()

        # Рывок
        if keys[pygame.K_LSHIFT]:
            self.dash()

        # Восстановление Свечи (R)
        if keys[pygame.K_r]:
            self.restore_candle()

    def move(self, dt):
        """Перемещение с учетом Delta Time, рывка и коллизий"""
        
        # 0. Сброс состояния on_ground
        if self.on_ground:
            self.on_ground = False 
        
        # 1. Применяем финальный модификатор скорости (Дебафы * Артефакты)
        speed_modifier = self.get_speed_modifier()
        horizontal_speed = self.base_speed * speed_modifier # Рассчитанная скорость
        
        # 2. Если активен рывок, переопределяем
        if self.is_dashing:
            horizontal_speed = DASH_SPEED
            self.direction.x = self.dash_direction

        # 3. Горизонтальное движение
        self.pos.x += self.direction.x * horizontal_speed * dt 
        self.rect.x = round(self.pos.x)
        self.collision_check('horizontal')

        # 4. Гравитация и вертикальное движение
        self.apply_gravity(dt)
        # Используем модифицированную скорость (horizontal_speed) для вертикального расчета
        self.pos.y += self.direction.y * (horizontal_speed * 0.5) * dt # <-- ИСПРАВЛЕНО
        self.rect.y = round(self.pos.y) 
        self.collision_check('vertical')

    def update(self, dt):
        self.apply_artifact_buffs() # Обновляем характеристики из инвентаря
        self.handle_timers(dt)
        if not self.is_dashing:
            self.input()
        self.move(dt)

    def collision_check(self, direction):
        """Проверка столкновений по X или Y"""
        
        # 1. Создаем список объектов, с которыми произошло пересечение
        hit_list = pygame.sprite.spritecollide(self, self.obstacle_sprites, False)

        if hit_list:
            if direction == 'horizontal':
                for sprite in hit_list:
                    # Движение вправо
                    if self.direction.x > 0:
                        self.rect.right = sprite.rect.left
                    # Движение влево
                    if self.direction.x < 0:
                        self.rect.left = sprite.rect.right
                    # Обновляем pos после корректировки rect
                    self.pos.x = self.rect.x

            if direction == 'vertical':
                for sprite in hit_list:
                    # Падение вниз
                    if self.direction.y > 0:
                        self.rect.bottom = sprite.rect.top
                        self.on_ground = True # Мы на земле!
                    # Прыжок вверх
                    if self.direction.y < 0:
                        self.rect.top = sprite.rect.bottom

                    # Сбрасываем вертикальную скорость при столкновении
                    self.direction.y = 0
                    # Обновляем pos после корректировки rect
                    self.pos.y = self.rect.y

    def get_damage(self):
        """Вызывается при столкновении с врагом"""
        if not self.is_invincible_after_hit and not self.is_dashing:
            self.candles -= 1
            self.is_invincible_after_hit = True
            self.hit_timer = INVULNERABILITY_DURATION
            print(f"Свеча погасла! Осталось: {self.candles}")
            if self.candles <= 0:
                self.die()

    def die(self):
        print("Герой окончательно забыт...")
        # Пока просто сброс HP для теста
        self.candles = MAX_CANDLES
        self.pos = pygame.math.Vector2(100, 100) # Телепорт в начало

    def attack(self):
        """Запускает атаку ближнего боя и создает хитбокс"""
        # Применяем модификатор кулдауна от дебафов
        cooldown_modifier = self.debuff_manager.get_debuff_modifier('attack_cooldown')
        attack_cooldown = ATTACK_COOLDOWN * cooldown_modifier # Используем кулдаун с модификатором
        
        if not self.is_attacking and not self.is_dashing:
            self.is_attacking = True
            self.attack_timer = attack_cooldown # Использование модифицированного кулдауна
            print("Удар Мечом Тени!")
            # Здесь позже будет создание объекта Attack (хитбокса)

    def handle_timers(self, dt):
        """Менеджер всех временных состояний"""
        # Таймер рывка (переносим сюда из update)
        if self.is_dashing:
            self.dash_timer -= dt
            if self.dash_timer <= 0:
                self.is_dashing = False
                self.invincible = False
                self.image.fill(COLOR_PLAYER)

        # Таймер атаки
        if self.is_attacking:
            self.attack_timer -= dt
            if self.attack_timer <= 0:
                self.is_attacking = False

        # Таймер неуязвимости после удара
        if self.is_invincible_after_hit:
            self.hit_timer -= dt
            # Эффект мигания (простая реализация)
            alpha = 128 if int(pygame.time.get_ticks() / 100) % 2 else 255
            # Примечание: для полноценной прозрачности нужен .convert_alpha()
            if self.hit_timer <= 0:
                self.is_invincible_after_hit = False

        # 4. Накопление Воли (Willpower)
        if self.will_charges < self.will_max_charges:
            self.will_timer += dt
            if self.will_timer >= WILL_ACCUMULATION_TIME:
                self.will_charges += 1
                self.will_timer = 0.0 # Начинаем новый цикл накопления
                print(f"Накоплен 1 заряд Воли. Всего: {self.will_charges}")

    def restore_candle(self):
        """Восстановление одной свечи за 1 заряд Воли (R)"""
        # Свечи должны быть меньше максимального (self.max_candles)
        if self.will_charges >= 1 and self.candles < self.max_candles: 
            self.candles = min(self.candles + WILL_HEAL_AMOUNT, self.max_candles) 
            self.will_charges -= 1
            print(f"Свеча восстановлена! Зарядов Воли: {self.will_charges}")

    def attack(self):
        """Запускает атаку ближнего боя и создает хитбокс"""
        if not self.is_attacking and not self.is_dashing:
            self.is_attacking = True
            self.attack_timer = ATTACK_COOLDOWN
            
            # Определяем направление атаки (используем текущее или 1 по умолчанию)
            attack_dir = self.direction.x if self.direction.x != 0 else 1 
            
            # Создание хитбокса (с использованием ссылок на группы)
            Attack(self.rect, attack_dir, [self.all_sprites_ref, self.attack_sprites_ref], self.get_base_damage())

    def apply_artifact_buffs(self):
        """Обновляет характеристики игрока на основе инвентаря и прогрессии."""
        buffs = self.inventory.get_active_buffs()
        
        # Бонус от артефактов
        artifact_hp_bonus = buffs.get('hp_max', 0)
        
        # Бонус от прогрессии
        progression_hp_bonus = self.hp_level * HP_BONUS_PER_LEVEL

        new_max_candles = MAX_CANDLES + artifact_hp_bonus + progression_hp_bonus
        
        # >>> ИСПРАВЛЕНИЕ: Если максимальное HP увеличилось, зажигаем свечу
        if new_max_candles > self.max_candles:
            # Разница в HP, которую нужно добавить (в нашем случае 1)
            added_hp = new_max_candles - self.max_candles
            self.candles += added_hp 
            
        # Обновление максимального здоровья
        self.max_candles = new_max_candles
        
        # Гарантируем, что текущее HP не превышает максимум
        if self.candles > self.max_candles:
            self.candles = self.max_candles

    def get_speed_modifier(self):
        """Рассчитывает финальный множитель скорости (Дебаф * Артефакт)"""
        debuff_mod = self.debuff_manager.get_debuff_modifier('speed')
        artifact_buff = self.inventory.get_active_buffs().get('speed_up', 0)
        
        # Артефакт добавляет 0.1 к множителю (1 + 0.1)
        artifact_mod = 1.0 + artifact_buff 
        
        # Финальный множитель: Дебаф * Артефакт
        return debuff_mod * artifact_mod
    
    def get_base_damage(self):
        """Рассчитывает финальный урон от прогрессии и базового урона"""
        progression_bonus = self.damage_level * DAMAGE_BONUS_PER_LEVEL
        return self.base_damage + progression_bonus