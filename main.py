# main.py
import pygame
import sys
from src.settings import *
from src.player import Player
from src.ui import UI
from src.debuffs import DebuffManager
from src.npc import DrainedNPC, Vendor
from src.progression import ProgressionManager
from src.item import Item
from src.camera import CameraGroup # <--- НОВЫЙ ИМПОРТ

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
            
            # Проверяем смерть сразу после вычета HP
            if self.hp <= 0:
                self.is_alive = False
                self.die()
                
    def die(self):
        """Обработка смерти врага (GDD: +Души, +Медяки)"""
        print("Враг побежден! +10 Душ, +5 Медяков.") 
        
        # Начисляем ресурсы игроку через коллбэк
        if self.grant_callback:
            self.grant_callback(souls_amount=10, coins_amount=5)
        
        self.kill() # Удаляем спрайт из всех групп

class Tile(pygame.sprite.Sprite):
    def __init__(self, pos, size, groups):
        super().__init__(groups)
        self.image = pygame.Surface((size, size))
        self.image.fill(COLOR_GROUND)
        self.rect = self.image.get_rect(topleft=pos)
        # Уменьшенная область для более мягкой коллизии
        self.hitbox = self.rect.inflate(-4, -4) 

class Game:
    def __init__(self):
        # Инициализация Pygame
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        # Группы спрайтов
        self.all_sprites = CameraGroup() # <--- CameraGroup
        self.obstacles = pygame.sprite.Group()
        self.attack_sprites = pygame.sprite.Group() 
        self.enemies = pygame.sprite.Group()

        # Инициализация систем
        self.debuff_manager = DebuffManager()
        self.ui = UI(self.screen)
        self.progression_manager = None 

        # Запуск уровня
        self.setup_world()

    def setup_world(self):
        """Инициализация игрового мира (увеличенный размер для камеры)"""
        
        # 1. Генерация пола на всю ширину мира
        ground_y = WORLD_HEIGHT - TILE_SIZE 
        for x in range(0, WORLD_WIDTH, TILE_SIZE):
            Tile((x, ground_y), TILE_SIZE, [self.all_sprites, self.obstacles])

        # 2. Дополнительные платформы
        # Увеличиваем платформы и добавляем их в дальние точки мира
        Tile((400, ground_y - 150), TILE_SIZE * 5, [self.all_sprites, self.obstacles]) 
        Tile((1800, ground_y - 200), TILE_SIZE * 3, [self.all_sprites, self.obstacles]) 

        # 3. Спавн игрока
        self.player = Player(
            pos=(SCREEN_WIDTH // 4, ground_y - 100), 
            groups=[self.all_sprites], # Камера-группа
            obstacle_sprites=self.obstacles, 
            all_sprites_ref=self.all_sprites, # Передача ссылки на Камеру
            attack_sprites_ref=self.attack_sprites, 
            debuff_manager_ref=self.debuff_manager
        )
        
        # 4. Инициализация Прогрессии
        self.progression_manager = ProgressionManager(self.player)

        # СТАРТОВЫЕ РЕСУРСЫ ДЛЯ ТЕСТА
        self.player.souls = 150 
        self.player.coins = 100
        
        # 5. Спавн NPC
        DrainedNPC((200, ground_y - 64), [self.all_sprites], self.debuff_manager)
        Vendor(
            pos=(700, ground_y - 64), 
            groups=[self.all_sprites], 
            progression_manager_ref=self.progression_manager, 
            player_ref=self.player
        )
        # Дополнительный NPC далеко
        DrainedNPC((1500, ground_y - 64), [self.all_sprites], self.debuff_manager)

        # 6. Спавн врага (отправляем его далеко, чтобы проверить скроллинг)
        Enemy((2000, ground_y - TILE_SIZE), [self.all_sprites, self.enemies], self.grant_resources)

    def grant_resources(self, souls_amount, coins_amount):
        """Начисляет ресурсы игроку."""
        if self.player:
            self.player.souls += souls_amount
            self.player.coins += coins_amount
            print(f"Получено: +{souls_amount} Душ, +{coins_amount} Медяков. (Всего: {self.player.souls} Д / {self.player.coins} М)")

    def run(self):
        """Главный игровой цикл"""
        self.time_elapsed = 0
        
        while True:
            # 1. Delta Time
            dt = self.clock.tick(FPS) / 1000 
            self.time_elapsed += dt

            # 2. Обработка событий
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                # Управление меню Торговца
                if event.type == pygame.KEYDOWN:
                    for sprite in self.all_sprites:
                        if isinstance(sprite, Vendor) and sprite.is_interacting:
                            if event.key == pygame.K_1:
                                self.progression_manager.upgrade_damage()
                                sprite.start_interaction() 
                            elif event.key == pygame.K_2:
                                self.progression_manager.upgrade_hp()
                                sprite.start_interaction()
                            elif event.key == pygame.K_3:
                                sprite.buy_item(3) 
                            elif event.key == pygame.K_4:
                                sprite.buy_item(4)
                            elif event.key == pygame.K_9:
                                sprite.end_interaction()

            # --- ТЕСТ МЕХАНИКИ ИГНОРИРОВАНИЯ ---
            # Срабатывает 1 раз, чтобы применить дебаф Apathy
            if self.time_elapsed > 5.0 and self.time_elapsed < 5.1:
                for sprite in self.all_sprites:
                    if isinstance(sprite, DrainedNPC) and not sprite.is_ignored:
                        # Проверяем, что игрок не слишком далеко (для более реалистичного теста)
                        distance = abs(self.player.rect.centerx - sprite.rect.centerx)
                        if distance < SCREEN_WIDTH // 2: 
                            sprite.ignore() 
                            
            # 3. Обновление
            self.screen.fill(COLOR_BG)
            self.all_sprites.update(dt) # Обновляем позицию игрока и таймеры

            # 4. Коллизии и Боевка
            
            # 4A. Враг бьет Игрока
            if pygame.sprite.spritecollide(self.player, self.enemies, False):
                self.player.get_damage()
            
            # 4B. Игрок бьет Врага
            for attack in self.attack_sprites:
                hit_enemies = pygame.sprite.spritecollide(attack, self.enemies, False)
                for enemy in hit_enemies:
                    enemy.take_damage(attack.damage) 
                    attack.kill() 
                    
            # 5. Отрисовка
            # Используем кастомный метод камеры для сдвига всех объектов
            self.all_sprites.custom_draw(self.player) # <--- ГЛАВНОЕ ИЗМЕНЕНИЕ

            # 6. Отрисовка UI поверх всех игровых объектов
            self.ui.display(self.player) 

            # Отладочная информация
            current_modifier = self.player.get_speed_modifier()
            current_speed = self.player.base_speed * current_modifier
            
            debug_text = f"Скорость: {current_speed:.0f} | Души: {self.player.souls} | Коины: {self.player.coins}"
            font = pygame.font.Font(None, 24)
            text_surface = font.render(debug_text, True, (255, 255, 255))
            self.screen.blit(text_surface, (SCREEN_WIDTH - 300, 10))
            
            pygame.display.set_caption(f"{TITLE} | FPS: {int(self.clock.get_fps())}")
            pygame.display.update()

if __name__ == '__main__':
    game = Game()
    game.run()