# main.py
import pygame
import sys
# Импорты остались без изменений
from src.settings import *
from src.player import Player
from src.ui import UI 
from src.debuffs import DebuffManager
from src.npc import ForgottenNPC, Vendor
from src.progression import ProgressionManager
from src.camera import CameraGroup 
from src.checkpoint import Checkpoint 
from src.level import Level 
from src.enemy import Enemy 
from src.boss import Boss 
from src.item import Item, Pickup 

class Tile(pygame.sprite.Sprite):
    def __init__(self, pos, size, groups):
        super().__init__(groups)
        self.image = pygame.Surface((size, size))
        self.image.fill(COLOR_GROUND)
        self.rect = self.image.get_rect(topleft=pos)
        self.hitbox = self.rect.inflate(-4, -4)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        self.all_sprites = CameraGroup() 
        self.obstacles = pygame.sprite.Group()
        self.attack_sprites = pygame.sprite.Group() 
        self.enemies = pygame.sprite.Group()
        self.bosses = pygame.sprite.Group() 
        self.checkpoints = pygame.sprite.Group()
        self.pickups = pygame.sprite.Group() 
        
        self.debuff_manager = DebuffManager()
        self.ui = UI(self.screen) 
        
        self.game_paused = False
        self.game_over = False 
        
        self.player = None 
        self.progression_manager = None 

        self.current_level_obj = Level(self, 'hall_hub') 

    def create_tile(self, pos):
        Tile(pos, TILE_SIZE, [self.all_sprites, self.obstacles])

    def create_enemy(self, pos):
        enemy = Enemy(
            pos=pos, 
            groups=[self.all_sprites, self.enemies], 
            obstacle_sprites=self.obstacles, 
            grant_callback=self.grant_resources # Передаем ссылку на метод
        )
        if self.player:
            enemy.import_player(self.player)

    def create_boss(self, pos, boss_type='warrior'):
        boss = Boss(
            pos=pos, 
            groups=[self.all_sprites, self.enemies, self.bosses], 
            obstacle_sprites=self.obstacles, 
            grant_callback=self.grant_resources, # Передаем ссылку на метод
            pickups_group=self.pickups,
            boss_type=boss_type
        )
        if self.player:
            boss.import_player(self.player)

    def create_player(self, pos):
        self.player = Player(
            pos=pos, 
            groups=[self.all_sprites], 
            obstacle_sprites=self.obstacles, 
            all_sprites_ref=self.all_sprites, 
            attack_sprites_ref=self.attack_sprites, 
            debuff_manager_ref=self.debuff_manager
        )
        if self.progression_manager is None:
            self.progression_manager = ProgressionManager(self.player)
            self.player.souls = 150 
            self.player.coins = 100
        else:
            self.progression_manager.player = self.player

        for enemy in self.enemies:
            enemy.import_player(self.player)

    def change_level(self, target_level_name):
        print(f"--- ЗАГРУЗКА УРОВНЯ: {target_level_name} ---")
        saved_souls = self.player.souls
        saved_coins = self.player.coins
        saved_candles = self.player.current_hp
        saved_abilities = self.player.abilities
        
        self.current_level_obj = Level(self, target_level_name)
        
        self.player.souls = saved_souls
        self.player.coins = saved_coins
        self.player.current_hp = saved_candles
        self.player.abilities = saved_abilities
        self.progression_manager.player = self.player

    def respawn_player(self):
        print("--- ВОЗРОЖДЕНИЕ ---")
        self.game_over = False
        current_lvl_name = self.current_level_obj.level_name
        self.change_level(current_lvl_name) 
        
        self.player.current_hp = self.player.max_hp
        print("Игрок возродился.")

    def save_game(self):
        if self.player:
            data = self.player.get_save_data()
            try:
                with open('save_file.json', 'w') as f:
                    json.dump(data, f)
                print("Игра сохранена!")
            except Exception as e:
                print(f"Ошибка сохранения: {e}")

    # --- ИСПРАВЛЕНИЕ ЗДЕСЬ ---
    # Переименовали аргументы в souls_amount и coins_amount, 
    # чтобы они совпадали с вызовом из boss.py и enemy.py
    def grant_resources(self, souls_amount, coins_amount):
        if self.player:
            self.player.souls += souls_amount
            self.player.coins += coins_amount
            print(f"Получено: {souls_amount} душ, {coins_amount} монет.")
    # -------------------------

    def run(self):
        self.time_elapsed = 0
        while True:
            dt = self.clock.tick(FPS) / 1000 
            if not self.game_paused and not self.game_over: 
                self.time_elapsed += dt

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if self.game_over:
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                        self.respawn_player()
                    continue

                if event.type == pygame.KEYDOWN:
                    if not self.game_paused and event.key == pygame.K_SPACE:
                        if self.player:
                            self.player.perform_jump()

                    if event.key == pygame.K_TAB or event.key == pygame.K_i:
                        self.game_paused = not self.game_paused
                        
                    if not self.game_paused:
                        if event.key == pygame.K_e:
                            self.player.check_interaction()
                            hit_checkpoint = pygame.sprite.spritecollideany(self.player, self.checkpoints)
                            if hit_checkpoint:
                                hit_checkpoint.activate()
                                self.player.current_hp = self.player.max_hp 
                                print("Здоровье восстановлено.")
                                self.save_game() 

                        for sprite in self.all_sprites:
                            if isinstance(sprite, Vendor) and sprite.is_interacting:
                                if event.key == pygame.K_1:
                                    self.progression_manager.upgrade_damage()
                                    sprite.start_interaction() 
                                elif event.key == pygame.K_2:
                                    self.progression_manager.upgrade_hp()
                                    sprite.start_interaction()
                                elif event.key == pygame.K_3: sprite.buy_item(3) 
                                elif event.key == pygame.K_4: sprite.buy_item(4)
                                elif event.key == pygame.K_5: sprite.buy_item(5) 
                                elif event.key == pygame.K_9: sprite.end_interaction()

            if not self.game_paused and not self.game_over:
                self.screen.fill(COLOR_BG)
                self.current_level_obj.run()
                self.all_sprites.update(dt) 
                
                if self.player and self.player.current_hp <= 0:
                    self.game_over = True

                hit_pickups = pygame.sprite.spritecollide(self.player, self.pickups, True) 
                for pickup in hit_pickups:
                    if pickup.item_type == 'ability':
                        ability_name = pickup.item_data.effect.split(':')[1]
                        if ability_name in self.player.abilities:
                            self.player.abilities[ability_name] = True
                            print(f"!!! ПОЛУЧЕНА СПОСОБНОСТЬ: {ability_name} !!!")
                    else:
                        self.player.inventory.add_item(pickup.item_data)
                        print(f"Подобрано: {pickup.item_data.name}")
                
                if self.time_elapsed > 5.0 and self.time_elapsed < 5.1:
                    for sprite in self.all_sprites:
                        if isinstance(sprite, ForgottenNPC) and sprite.rect.centerx == 1500 and not sprite.is_ignored:
                            sprite.ignore() 
                                
                for attack in self.attack_sprites:
                    hit_enemies = pygame.sprite.spritecollide(attack, self.enemies, False)
                    for enemy in hit_enemies:
                        enemy.take_damage(attack.damage) 
                        attack.kill() 
            
            if self.player:            
                if not self.game_over:
                    self.all_sprites.custom_draw(self.player) 
                    self.ui.display(self.player) 
                    
                    if self.bosses:
                        for boss in self.bosses:
                            if isinstance(boss, Boss) and boss.is_alive and boss.state != 'patrol':
                                self.ui.show_boss_health(boss)
                                break
                
                if self.game_paused:
                    self.ui.display_inventory(self.player)

                if self.game_over:
                    self.ui.display_game_over()
            
            pygame.display.update()

if __name__ == '__main__':
    game = Game()
    game.run()