"""
Echoes of the Forgotten - Главный класс игры
Управляет игровым циклом, состояниями и всеми системами
"""

import pygame
import sys
import math
from constants import (
    ШИРИНА_ЭКРАНА, ВЫСОТА_ЭКРАНА, FPS, ФОНОВЫЙ_ЦВЕТ,
    ГРАВИТАЦИЯ, НАЧАЛЬНОЕ_КОЛИЧЕСТВО_СВЕЧЕЙ
)
from player import Player
from entities import Platform, Hazard
from ui import HUD, FloatingText
from systems.save_system import SaveSystem


class Game:
    """Главный класс игры - управляет всем процессом"""
    
    def __init__(self):
        """Инициализация игры"""
        # Инициализируем Pygame
        pygame.init()
        
        # Создаем окно
        self.screen = pygame.display.set_mode((ШИРИНА_ЭКРАНА, ВЫСОТА_ЭКРАНА))
        pygame.display.set_caption("Echoes of the Forgotten - Отзвуки Забытого")
        
        # Часы для контроля FPS
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Состояние игры
        self.state = "ИГРА"  # МЕНЮ, ИГРА, ПАУЗА, КОНЕЦ, ФИНАЛ, ПОБЕДА
        
        # Создаем персонажа
        self.player = Player(x=100, y=500)
        
        # Система уровней
        self.current_level_name = "Level1"
        
        # Список врагов
        self.enemies = []
        
        # Список платформ
        self.platforms = []
        
        # Список опасностей
        self.hazards = []
        
        # Всплывающие тексты
        self.floating_texts = []
        
        # UI
        self.hud = HUD(ШИРИНА_ЭКРАНА, ВЫСОТА_ЭКРАНА)
        
        # Система сохранений
        self.save_system = SaveSystem()
        
        # Камера
        self.camera_x = 0
        self.camera_y = 0
        
        # Таймер для отладки атак
        self.attack_debug_timer = 0
        
        # Инвентарь открыт?
        self.inventory_open = False
        
        # Экран апгрейдов активен?
        self.upgrade_screen_active = False
        
        # Портал
        self.portal = None
        
        # Загружаем первый уровень
        self.load_level("Level1")
        
        print(f"✅ Игра инициализирована: {ШИРИНА_ЭКРАНА}x{ВЫСОТА_ЭКРАНА} @ {FPS} FPS")
    
    def load_level(self, level_name: str):
        """Загрузить уровень"""
        from enemies import SkeletonGuard, FlyingSpirit, ShadowBoss
        
        self.current_level_name = level_name
        self.enemies = []
        self.platforms = []
        self.floating_texts = []
        
        if level_name == "Level1":
            print("✅ Загружен уровень: Забытые руины")
            
            # Земля
            self.platforms.append(Platform(0, 600, ШИРИНА_ЭКРАНА, 120, color=(100, 100, 100)))
            
            # Платформы
            self.platforms.append(Platform(200, 500, 200, 20))
            self.platforms.append(Platform(600, 450, 200, 20))
            self.platforms.append(Platform(1000, 400, 280, 20))
            
            # Блоки
            self.platforms.append(Platform(400, 300, 100, 100, color=(150, 100, 50)))
            self.platforms.append(Platform(800, 250, 100, 100, color=(150, 100, 50)))
            
            # Враги
            self.enemies.append(SkeletonGuard(300, 450))
            self.enemies.append(SkeletonGuard(700, 380))
            self.enemies.append(FlyingSpirit(1100, 300))
            self.enemies.append(FlyingSpirit(1200, 320))
            
            # Портал (на конце уровня)
            self.portal = {
                "x": 1150,
                "y": 500,
                "width": 60,
                "height": 80,
                "next_level": "Level2",
                "player_spawn_x": 100,
                "player_spawn_y": 500
            }
        
        elif level_name == "Level2":
            print("✅ Загружен уровень: Святилище теней")
            
            # Земля
            self.platforms.append(Platform(0, 600, ШИРИНА_ЭКРАНА, 120, color=(80, 60, 100)))
            
            # Платформы (посложнее)
            self.platforms.append(Platform(100, 520, 150, 20))
            self.platforms.append(Platform(350, 480, 120, 20))
            self.platforms.append(Platform(600, 450, 150, 20))
            self.platforms.append(Platform(850, 420, 120, 20))
            self.platforms.append(Platform(1050, 380, 150, 20))
            
            # Блоки
            self.platforms.append(Platform(200, 350, 80, 80, color=(120, 80, 120)))
            self.platforms.append(Platform(700, 300, 100, 100, color=(120, 80, 120)))
            self.platforms.append(Platform(1100, 250, 80, 80, color=(120, 80, 120)))
            
            # Враги (сложнее)
            self.enemies.append(SkeletonGuard(300, 450))
            self.enemies.append(SkeletonGuard(800, 380))
            self.enemies.append(FlyingSpirit(500, 350))
            self.enemies.append(FlyingSpirit(1000, 300))
            
            # Финальный босс
            self.enemies.append(ShadowBoss(1100, 450))
            
            # Портал на выход (победа)
            self.portal = {
                "x": 1180,
                "y": 500,
                "width": 60,
                "height": 80,
                "next_level": "VICTORY",
                "player_spawn_x": 100,
                "player_spawn_y": 500
            }
    
    def handle_events(self):
        """Обработка событий ввода"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                print("❌ Игра закрыта пользователем")
            
            if event.type == pygame.KEYDOWN:
                # Экран апгрейдов: выбрать +Урон
                if event.key == pygame.K_1:
                    if self.upgrade_screen_active:
                        self.player.total_damage += 1
                        self.player.level_up_pending = False
                        self.upgrade_screen_active = False
                        print(f"💪 +1 Урон! Теперь урон: {self.player.total_damage}")
                
                # Экран апгрейдов: выбрать +Свеча
                if event.key == pygame.K_2:
                    if self.upgrade_screen_active:
                        self.player.health_system.max_candles += 1
                        self.player.health_system.current_candles = self.player.health_system.max_candles
                        self.player.level_up_pending = False
                        self.upgrade_screen_active = False
                        print(f"🕯️ +1 Свеча! Максимум свечей: {self.player.health_system.max_candles}")
                
                # Взаимодействие с порталом
                if event.key == pygame.K_e:
                    if self.check_portal_collision():
                        self.enter_portal()
                
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                    print("❌ Игра закрыта клавишей ESC")
                
                # Сохранить игру
                if event.key == pygame.K_F5:
                    self.save_system.save_game(self.player, self.enemies)
                
                # Загрузить игру
                if event.key == pygame.K_F9:
                    self.load_game()
                
                # Открыть инвентарь
                if event.key == pygame.K_TAB:
                    self.inventory_open = not self.inventory_open
                    if self.inventory_open:
                        print("📦 Инвентарь ОТКРЫТ")
                    else:
                        print("📦 Инвентарь ЗАКРЫТ")
                
                # Тестирование урона
                if event.key == pygame.K_h:
                    self.player.take_damage(1)
                    print(f"💔 Персонаж получил урон! HP: {self.player.current_hp}/{self.player.max_hp}")
                
                # Использовать Волю
                if event.key == pygame.K_w:
                    if self.player.health_system.use_will(1):
                        print(f"⚡ Используется Воля! {self.player.health_system.debug_info()}")
                    else:
                        print("❌ Недостаточно Воли!")
    
    def update_player(self, dt):
        """Обновить персонажа"""
        # Если инвентарь открыт, не обрабатываем движение
        if self.inventory_open:
            return
        
        # Получаем нажатые клавиши
        keys = pygame.key.get_pressed()
        
        # Обрабатываем ввод
        self.player.handle_input(keys)
        
        # Обновляем персонажа
        self.player.update(dt, self.platforms)
        
        # Проверяем границы экрана
        if self.player.x < 0:
            self.player.x = 0
        elif self.player.x + self.player.width > ШИРИНА_ЭКРАНА:
            self.player.x = ШИРИНА_ЭКРАНА - self.player.width
        
        # Проверка смерти
        if self.player.y > ВЫСОТА_ЭКРАНА:
            self.player.is_alive = False
            print("💀 Персонаж упал с карты!")
        
        # Обновляем камеру
        self.update_camera()
    
    def update_enemies(self, dt):
        """Обновить врагов"""
        for enemy in self.enemies[:]:
            if not enemy.is_alive:
                # Враг мёртв - дропаем лут
                souls, coins, exp = enemy.drop_loot()
                self.player.inventory.add_souls(souls)
                self.player.inventory.add_coins(coins)
                self.player.gain_experience(exp)
                self.enemies.remove(enemy)
                continue
            
            # Обновляем врага
            enemy.update(dt, self.player, self.platforms)
    
    def check_enemy_attacks(self):
        """Проверить атаки врагов на персонажа"""
        if self.inventory_open:
            return
        
        for enemy in self.enemies:
            if enemy.state == "attack":
                # Враг пытается атаковать
                distance = abs(enemy.x - self.player.x)
                vertical_distance = abs(enemy.y - self.player.y)
                
                # Атакуем только если враг близко и игрок не намного выше
                if distance < enemy.attack_range and vertical_distance < 60:
                    # Враг может атаковать
                    if enemy.attack_cooldown <= 0:
                        self.player.take_damage(enemy.damage)
                        enemy.attack_cooldown = enemy.attack_cooldown_max
                        print(f"⚔️ Враг атаковал! HP персонажа: {self.player.current_hp}")
    
    def check_player_attacks(self):
        """Проверить атаки персонажа"""
        if self.inventory_open:
            return
        
        keys = pygame.key.get_pressed()
        
        # Если игрок нажимает кнопку атаки
        if keys[pygame.K_a]:
            if self.player.attack_cooldown <= 0:
                self.player.is_attacking = True
                self.player.attack_cooldown = self.player.attack_cooldown_max
                self.attack_debug_timer = 10
                
                hit_count = 0
                
                # Проверяем попадание по врагам
                for enemy in self.enemies:
                    distance = abs(enemy.x - self.player.x)
                    
                    # Проверяем если враг в диапазоне атаки
                    if distance < self.player.attack_range + enemy.width:
                        # Проверяем направление атаки
                        if (self.player.direction == 1 and enemy.x > self.player.x) or \
                           (self.player.direction == -1 and enemy.x < self.player.x):
                            # Попадание!
                            damage = self.player.total_damage
                            enemy.take_damage(damage)
                            hit_count += 1
                            
                            # Всплывающий текст урона
                            self.floating_texts.append(
                                FloatingText(enemy.x, enemy.y - 20, str(damage), color=(255, 100, 100))
                            )
                            print(f"💥 Атака попала! Урон врагу: {damage}")
                
                if hit_count == 0:
                    print("⚡ Атака промахнулась")
    
    def update_floating_texts(self, dt):
        """Обновить всплывающие тексты"""
        for text in self.floating_texts[:]:
            text.update(dt)
            if not text.is_alive():
                self.floating_texts.remove(text)
    
    def update_camera(self):
        """Обновить камеру - следить за персонажем"""
        # Камера следит за персонажем
        target_camera_x = self.player.x - ШИРИНА_ЭКРАНА // 3
        
        # Плавное движение камеры
        self.camera_x += (target_camera_x - self.camera_x) * 0.1
        
        # Ограничиваем камеру
        self.camera_x = max(0, self.camera_x)
    
    def check_portal_collision(self) -> bool:
        """Проверить, стоит ли игрок на портале"""
        if not self.portal:
            return False
        
        portal_rect = pygame.Rect(self.portal["x"], self.portal["y"], 
                                  self.portal["width"], self.portal["height"])
        player_rect = pygame.Rect(self.player.x, self.player.y, 
                                  self.player.width, self.player.height)
        
        return portal_rect.colliderect(player_rect)
    
    def enter_portal(self):
        """Войти в портал"""
        next_level = self.portal["next_level"]
        
        if next_level == "VICTORY":
            self.state = "ПОБЕДА"
            print("🎉 ПОБЕДА! Ты победил босса!")
            return
        
        # Переносим игрока в новый уровень
        self.player.x = self.portal["player_spawn_x"]
        self.player.y = self.portal["player_spawn_y"]
        
        self.load_level(next_level)
        print(f"⚔️ Переход в {next_level}...")
    
    def update(self, dt):
        """Обновление логики игры"""
        if self.state == "ИГРА":
            # Проверяем, ожидает ли апгрейда
            if self.player.level_up_pending and not self.upgrade_screen_active:
                self.upgrade_screen_active = True
            
            # Если выбора нет, обновляем обычно
            if not self.upgrade_screen_active:
                self.update_player(dt)
                self.update_enemies(dt)
                self.check_enemy_attacks()
                self.check_player_attacks()
                self.update_floating_texts(dt)
            
            if self.attack_debug_timer > 0:
                self.attack_debug_timer -= 1
            
            # Проверяем победу/поражение
            if not self.player.is_alive:
                self.state = "КОНЕЦ"
                print("💀 ИГРА ОКОНЧЕНА - ПОРАЖЕНИЕ")
    
    def draw_level(self):
        """Отрисовать уровень"""
        # Рисуем платформы
        for platform in self.platforms:
            platform.draw(self.screen)
        
        # Рисуем портал
        self.draw_portal()
        
        # Рисуем врагов
        for enemy in self.enemies:
            enemy.draw(self.screen)
        
        # Рисуем персонажа
        self.player.draw(self.screen)
        
        # Визуальный индикатор атаки
        if self.attack_debug_timer > 0:
            # Рисуем радиус атаки
            attack_rect = pygame.Rect(
                self.player.x - self.player.attack_range // 2,
                self.player.y - 10,
                self.player.attack_range,
                self.player.height + 20
            )
            pygame.draw.rect(self.screen, (255, 200, 100), attack_rect, 2)
        
        # Рисуем всплывающие тексты
        for text in self.floating_texts:
            text.draw(self.screen)
    
    def draw_portal(self):
        """Нарисовать портал"""
        if not self.portal:
            return
        
        portal_rect = pygame.Rect(self.portal["x"], self.portal["y"],
                                  self.portal["width"], self.portal["height"])
        
        # Анимированный портал
        color_val = int(128 + 127 * math.sin(pygame.time.get_ticks() / 500))
        pygame.draw.rect(self.screen, (100, color_val, 200), portal_rect)
        pygame.draw.rect(self.screen, (200, 100, 255), portal_rect, 2)
        
        # Текст
        font_small = pygame.font.Font(None, 20)
        text = font_small.render("E: Портал", True, (255, 255, 255))
        self.screen.blit(text, (self.portal["x"], self.portal["y"] - 20))
    
    def draw_inventory(self):
        """Отрисовать инвентарь"""
        # Полупрозрачный оверлей
        overlay = pygame.Surface((ШИРИНА_ЭКРАНА, ВЫСОТА_ЭКРАНА))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # Заголовок
        font_title = pygame.font.Font(None, 48)
        title = font_title.render("ИНВЕНТАРЬ", True, (255, 200, 100))
        self.screen.blit(title, (ШИРИНА_ЭКРАНА // 2 - 150, 50))
        
        font_small = pygame.font.Font(None, 24)
        
        # Рисуем слоты инвентаря (3x3)
        slot_size = 60
        slot_spacing = 10
        start_x = ШИРИНА_ЭКРАНА // 2 - (slot_size * 3 + slot_spacing * 2) // 2
        start_y = 150
        
        for i in range(9):
            col = i % 3
            row = i // 3
            x = start_x + col * (slot_size + slot_spacing)
            y = start_y + row * (slot_size + slot_spacing)
            
            # Рисуем слот
            pygame.draw.rect(self.screen, (100, 100, 100), (x, y, slot_size, slot_size))
            pygame.draw.rect(self.screen, (255, 255, 255), (x, y, slot_size, slot_size), 2)
            
            # Если есть предмет в слоте
            if self.player.inventory.slots[i]:
                item = self.player.inventory.slots[i]
                item_text = font_small.render(item.name[:10], True, (255, 255, 255))
                self.screen.blit(item_text, (x + 5, y + 10))
                
                qty_text = font_small.render(f"x{item.quantity}", True, (200, 200, 200))
                self.screen.blit(qty_text, (x + 5, y + 35))
        
        # Информация о ресурсах
        resources_y = start_y + 4 * (slot_size + slot_spacing)
        
        souls_text = font_small.render(
            f"👻 Души: {self.player.inventory.souls}",
            True, (150, 150, 255)
        )
        self.screen.blit(souls_text, (start_x, resources_y))
        
        coins_text = font_small.render(
            f"💰 Медяки: {self.player.inventory.coins}",
            True, (200, 200, 0)
        )
        self.screen.blit(coins_text, (start_x, resources_y + 30))
        
        # Информация об оружии
        if self.player.inventory.current_weapon:
            weapon = self.player.inventory.current_weapon
            weapon_text = font_small.render(
                f"⚔️ Оружие: {weapon.name} (Урон: {weapon.get_total_damage()})",
                True, (255, 100, 100)
            )
            self.screen.blit(weapon_text, (start_x, resources_y + 60))
        
        # Подсказка
        hint = font_small.render("TAB: Закрыть инвентарь", True, (200, 200, 200))
        self.screen.blit(hint, (ШИРИНА_ЭКРАНА // 2 - 150, ВЫСОТА_ЭКРАНА - 50))
    
    def draw_upgrade_screen(self):
        """Отрисовать экран выбора апгрейда"""
        # Полупрозрачный оверлей
        overlay = pygame.Surface((ШИРИНА_ЭКРАНА, ВЫСОТА_ЭКРАНА))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # Заголовок
        font_title = pygame.font.Font(None, 56)
        title = font_title.render(f"⬆️ УРОВЕНЬ {self.player.progression.level}", True, (255, 200, 100))
        self.screen.blit(title, (ШИРИНА_ЭКРАНА // 2 - 250, 80))
        
        font_big = pygame.font.Font(None, 36)
        font_small = pygame.font.Font(None, 24)
        
        # Вариант 1: +Урон
        opt1_y = 250
        pygame.draw.rect(self.screen, (150, 100, 50), (100, opt1_y, 300, 100))
        pygame.draw.rect(self.screen, (255, 200, 100), (100, opt1_y, 300, 100), 3)
        
        opt1_text = font_big.render("1️⃣  +1 Урон", True, (255, 200, 100))
        self.screen.blit(opt1_text, (120, opt1_y + 15))
        
        opt1_desc = font_small.render(f"Урон: {self.player.total_damage} → {self.player.total_damage + 1}", True, (200, 200, 200))
        self.screen.blit(opt1_desc, (120, opt1_y + 55))
        
        # Вариант 2: +Свеча
        opt2_y = 250
        pygame.draw.rect(self.screen, (100, 100, 150), (ШИРИНА_ЭКРАНА - 400, opt2_y, 300, 100))
        pygame.draw.rect(self.screen, (150, 150, 255), (ШИРИНА_ЭКРАНА - 400, opt2_y, 300, 100), 3)
        
        opt2_text = font_big.render("2️⃣  +1 Свеча", True, (150, 150, 255))
        self.screen.blit(opt2_text, (ШИРИНА_ЭКРАНА - 380, opt2_y + 15))
        
        opt2_desc = font_small.render(f"Макс свечей: {self.player.health_system.max_candles} → {self.player.health_system.max_candles + 1}", True, (200, 200, 200))
        self.screen.blit(opt2_desc, (ШИРИНА_ЭКРАНА - 380, opt2_y + 55))
        
        # Подсказка
        hint = font_small.render("Нажми 1 или 2 для выбора", True, (200, 200, 200))
        self.screen.blit(hint, (ШИРИНА_ЭКРАНА // 2 - 150, ВЫСОТА_ЭКРАНА - 80))
    
    def load_game(self):
        """Загрузить игру из файла"""
        save_data = self.save_system.load_game()
        if save_data is None:
            return
        
        p = save_data["player"]
        
        # Позиция
        self.player.x = p["x"]
        self.player.y = p["y"]
        
        # Прогрессия
        self.player.progression.level = p["level"]
        self.player.progression.experience = p["experience"]
        self.player.progression.exp_to_next = self.player.progression._calc_exp_to_next(
            self.player.progression.level
        )
        
        # Здоровье/свечи/воля
        hs = self.player.health_system
        hs.current_candles = p["current_candles"]
        hs.max_candles = p["max_candles"]
        hs.current_will = p["current_will"]
        hs.max_will = p["max_will"]
        
        # Ресурсы
        self.player.inventory.souls = p["souls"]
        self.player.inventory.coins = p["coins"]
        
        print("✅ Состояние игрока восстановлено из сохранения")
    
    def draw(self):
        """Отрисовка всего на экран"""
        # Очищаем экран
        self.screen.fill(ФОНОВЫЙ_ЦВЕТ)
        
        # Рисуем уровень
        self.draw_level()
        
        # Рисуем UI
        self.hud.draw_all(self.screen, self.player, self.clock)
        
        # Рисуем инвентарь если открыт
        if self.inventory_open:
            self.draw_inventory()
        
        # Рисуем экран апгрейдов если активен
        if self.upgrade_screen_active:
            self.draw_upgrade_screen()
        
        # Экран поражения
        if self.state == "КОНЕЦ":
            font = pygame.font.Font(None, 72)
            text = font.render("ПОРАЖЕНИЕ", True, (255, 0, 0))
            self.screen.blit(text, (ШИРИНА_ЭКРАНА // 2 - 200, ВЫСОТА_ЭКРАНА // 2 - 50))
        
        # Экран победы
        if self.state == "ПОБЕДА":
            font = pygame.font.Font(None, 72)
            text = font.render("🎉 ПОБЕДА! 🎉", True, (100, 255, 100))
            self.screen.blit(text, (ШИРИНА_ЭКРАНА // 2 - 250, ВЫСОТА_ЭКРАНА // 2 - 50))
            
            font_small = pygame.font.Font(None, 36)
            hint = font_small.render("ESC для выхода", True, (200, 200, 200))
            self.screen.blit(hint, (ШИРИНА_ЭКРАНА // 2 - 150, ВЫСОТА_ЭКРАНА // 2 + 50))
        
        # Обновляем дисплей
        pygame.display.flip()
    
    def run(self):
        """Основной игровой цикл"""
        print(f"✅ Игра запущена в состоянии: {self.state}")
        print("⌨️ Управление:")
        print("  ← → Движение влево-вправо")
        print("  SPACE Прыжок")
        print("  A Атака (держи нажатой для спама)")
        print("  TAB Инвентарь")
        print("  W Использовать Волю")
        print("  E Взаимодействие (портал)")
        print("  H Получить урон (тест)")
        print("  F5 Сохранить игру")
        print("  F9 Загрузить игру")
        print("  1 Апгрейд: +1 Урон")
        print("  2 Апгрейд: +1 Свеча")
        print("  ESC Выход")
        
        while self.running:
            # Рассчитываем дельта-время
            dt = self.clock.tick(FPS) / 1000.0
            
            # Обрабатываем события
            self.handle_events()
            
            # Обновляем логику
            self.update(dt)
            
            # Рисуем
            self.draw()

        
        # Очистка
        pygame.quit()
        print("✅ Игра закрыта корректно")
        sys.exit()