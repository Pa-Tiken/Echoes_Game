# main.py
import pygame
import sys
from src.settings import *
from src.player import Player
from src.ui import UI
from src.debuffs import DebuffManager
from src.npc import EmptyNPC
from src.progression import ProgressionManager

class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos, groups, grant_callback):
        super().__init__(groups)
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill('orange')
        self.rect = self.image.get_rect(topleft=pos)
        self.hp = 3
        self.is_alive = True
        self.grant_callback = grant_callback

    def take_damage(self, amount):
        """Принимает урон и проверяет смерть"""
        if self.is_alive:
            self.hp -= amount
            print(f"Враг получил урон. HP: {self.hp}")
            if self.hp <= 0:
                self.is_alive = False
                self.die()
                
    def die(self):
        """Обработка смерти врага (GDD: +Души, +Медяки)"""
        # 1. Вызываем коллбэк, передавая количество ресурсов
        if self.grant_callback:
            self.grant_callback(souls_amount=10, coins_amount=5)
        # Здесь нужно получить ссылку на игрока, чтобы добавить ресурсы.
        # ВРЕМЕННОЕ РЕШЕНИЕ (позже будем использовать паттерн Event/Observer)
        print("Враг побежден! +10 Душ, +5 Медяков.") 
        # Добавьте метод в Game, чтобы передать ресурсы игроку, 
        # но для простоты пока оставим только print, т.к. игроку нужно 
        # знать о своей прогрессии.
        
        # ...
        self.kill()

class Tile(pygame.sprite.Sprite):
    def __init__(self, pos, size, groups):
        super().__init__(groups)
        self.image = pygame.Surface((size, size))
        self.image.fill(COLOR_GROUND)
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-4, -4) # Уменьшенная область для более мягкой коллизии

class Game:
    def __init__(self):
        # Инициализация Pygame
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        # Группы спрайтов (для удобного обновления)
        self.all_sprites = pygame.sprite.Group()
        self.obstacles = pygame.sprite.Group()
        # НОВАЯ ГРУППА ДЛЯ АТАК
        self.attack_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()

        # Инициализация Менеджера Дебафов
        self.debuff_manager = DebuffManager()

        # Инициализация UI
        self.ui = UI(self.screen) # Передаем поверхность

        # Инициализация Прогрессии (Происходит после создания игрока!)
        self.progression_manager = None # Инициализируем после player

        # Запуск уровня (Setup)
        self.setup_world()

    def setup_world(self):
        """Временная генерация мира для теста"""
        
        # 1. Создаем временный пол, используя TILE_SIZE из settings.py
        ground_y = SCREEN_HEIGHT - TILE_SIZE
        for x in range(0, SCREEN_WIDTH, TILE_SIZE):
            # Tile(pos, size, groups)
            Tile((x, ground_y), TILE_SIZE, [self.all_sprites, self.obstacles])

        # 2. Создаем дополнительную платформу
        Tile((400, ground_y - 150), TILE_SIZE, [self.all_sprites, self.obstacles])

        # Группа для врагов
        self.enemies = pygame.sprite.Group() 
        
        # Спавним врага
        ground_y = SCREEN_HEIGHT - TILE_SIZE
        Enemy((800, ground_y - TILE_SIZE), [self.all_sprites, self.enemies], self.grant_resources)

        # 3. Спавним игрока
        self.player = Player((SCREEN_WIDTH // 2, ground_y - 100), 
                             [self.all_sprites], 
                             self.obstacles, 
                             self.all_sprites, 
                             self.attack_sprites, 
                             self.debuff_manager)
        
        # Инициализация Прогрессии
        self.progression_manager = ProgressionManager(self.player)

        # Дадим игроку стартовые ресурсы для теста (GDD: 100 Душ)
        self.player.souls = 125 
        self.player.coins = 50
        
        # 4. Спавним NPC-заглушку рядом со стартом
        EmptyNPC((200, ground_y - 64), [self.all_sprites], self.debuff_manager)

    def grant_resources(self, souls_amount, coins_amount):
        """Вызывается при смерти врага. Добавляет ресурсы игроку."""
        if self.player:
            self.player.souls += souls_amount
            self.player.coins += coins_amount
            print(f"Получено: +{souls_amount} Душ, +{coins_amount} Медяков.")

    def run(self):
        """Главный игровой цикл (Game Loop)"""
        self.time_elapsed = 0
        while True:
            # 1. Расчет времени кадра (Delta Time)
            dt = self.clock.tick(FPS) / 1000 
            self.time_elapsed += dt

            # 2. Обработка событий
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            # --- ВРЕМЕННЫЙ ТЕСТ ИГНОРИРОВАНИЯ ---
            if self.time_elapsed > 5.0:
                for sprite in self.all_sprites:
                    if isinstance(sprite, EmptyNPC):
                        # Убедимся, что игнорирование происходит только один раз
                        if not hasattr(sprite, 'ignored') or not sprite.ignored:
                            sprite.ignore() 
                            sprite.ignored = True # Помечаем, что NPC проигнорирован

            # 3. Обновление логики
            self.screen.fill(COLOR_BG) # Очистка экрана
            
            # --- ЕДИНОЕ ОБНОВЛЕНИЕ ВСЕХ СПРАЙТОВ ---
            self.all_sprites.update(dt)
            if self.player.damage_level == 0:
                self.progression_manager.upgrade_damage()
                self.progression_manager.upgrade_hp()

            # 4. ПРОВЕРКА КОЛЛИЗИЙ (после обновления позиций)
            
            # 4A. Урон игроку (Игрок касается врага)
            if pygame.sprite.spritecollide(self.player, self.enemies, False):
                self.player.get_damage()
            
            # 4B. Урон врагу (Атака касается врага)
            for attack in self.attack_sprites:
                # Найти врагов, которых задел хитбокс
                hit_enemies = pygame.sprite.spritecollide(attack, self.enemies, False)
                for enemy in hit_enemies:
                    # Нанесение урона
                    enemy.take_damage(attack.damage) 
                    # Удаляем хитбокс, чтобы он не наносил урон 2 раза
                    attack.kill()
                    
            # 5. Отрисовка
            self.all_sprites.draw(self.screen)

            # Отрисовка UI поверх всех игровых объектов
            self.ui.display(self.player) 

            # --- ОТЛАДКА СКОРОСТИ ---
            current_modifier = self.player.get_speed_modifier() # <-- Используем метод игрока для получения финального модификатора
            current_speed = self.player.base_speed * current_modifier
            
            debug_text = f"Скорость: {current_speed:.0f}"
            font = pygame.font.Font(None, 24)
            text_surface = font.render(debug_text, True, (255, 255, 255))
            self.screen.blit(text_surface, (SCREEN_WIDTH - 150, 10))
            
            # Отладочная информация (FPS)
            pygame.display.set_caption(f"{TITLE} | FPS: {int(self.clock.get_fps())}")
            
            pygame.display.update()

if __name__ == '__main__':
    game = Game()
    game.run()