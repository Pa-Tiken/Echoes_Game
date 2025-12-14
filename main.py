# main.py
import pygame
import sys
import json
import os
from src.core.settings import *
from src.entities.player import Player
from src.ui.ui import UI 
from src.ui.ui_menus import LevelUpMenu, MainMenu
from src.systems.debuffs import DebuffManager
from src.entities.npc import ForgottenNPC, Vendor
from src.systems.progression import ProgressionManager
from src.core.camera import CameraGroup 
from src.world.checkpoint import Checkpoint 
from src.world.level import Level 
from src.entities.enemy import Enemy 
from src.entities.boss import Boss 
from src.items.item import Item, Pickup 
from src.systems.particles import Particle 
from src.world.background import Background # НОВЫЙ ИМПОРТ
from src.systems.audio import AudioManager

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
        self.particles = pygame.sprite.Group() 
        self.traps = pygame.sprite.Group() 
        
        self.debuff_manager = DebuffManager()
        self.audio_manager = AudioManager()
        self.ui = UI(self.screen) 
        self.background = Background() # Инициализация фона
        
        self.game_state = 'main_menu' 
        self.main_menu = MainMenu()
        
        self.current_dialogue_lines = []
        self.current_dialogue_index = 0
        self.current_speaker_name = ""
        
        self.player = None 
        self.progression_manager = None 
        self.levelup_menu = None 
        self.current_level_obj = None 

    def start_new_game(self):
        self.all_sprites.empty()
        self.particles.empty()
        self.current_level_obj = Level(self, 'hall_hub')
        self.game_state = 'play'
        self.audio_manager.play_music('hall_hub')

    def load_game(self):
        if not os.path.exists('save_file.json'): return
        try:
            with open('save_file.json', 'r') as f: data = json.load(f)
            self.start_new_game()
            if self.player:
                self.player.load_save_data(data)
                self.player.apply_artifact_buffs()
        except Exception as e:
            print(f"Ошибка: {e}")
            self.start_new_game()

    def create_tile(self, pos): Tile(pos, TILE_SIZE, [self.all_sprites, self.obstacles])

    def create_enemy(self, pos):
        enemy = Enemy(pos, [self.all_sprites, self.enemies], self.obstacles, self.grant_resources, self.audio_manager)
        if self.player: enemy.import_player(self.player)

    def create_boss(self, pos, boss_type='warrior'):
        boss = Boss(pos, [self.all_sprites, self.enemies, self.bosses], self.obstacles, self.grant_resources, self.pickups, boss_type, self.audio_manager)
        if self.player: boss.import_player(self.player)

    def create_player(self, pos):
        self.player = Player(
            pos, [self.all_sprites], self.obstacles, 
            self.all_sprites, self.attack_sprites, self.debuff_manager,
            self.audio_manager
        )
        self.player.particles_ref = self.particles 
        if self.progression_manager is None:
            self.progression_manager = ProgressionManager(self.player)
            self.player.souls = 0; self.player.coins = 0
        else: self.progression_manager.player = self.player
        self.levelup_menu = LevelUpMenu(self.player, self.progression_manager)
        for enemy in self.enemies: enemy.import_player(self.player)

    def change_level(self, target_level_name):
        self.particles.empty()
        saved_data = self.player.get_save_data()
        self.current_level_obj = Level(self, target_level_name)

        # СМЕНА МУЗЫКИ
        self.audio_manager.play_music(target_level_name)

        self.player.load_save_data(saved_data)
        self.progression_manager.player = self.player
        self.levelup_menu = LevelUpMenu(self.player, self.progression_manager)

    def respawn_player(self):
        self.game_state = 'play'
        self.change_level(self.current_level_obj.level_name) 
        self.player.current_hp = self.player.max_hp

    def save_game(self):
        if self.player:
            data = self.player.get_save_data()
            try:
                with open('save_file.json', 'w') as f: json.dump(data, f)
                self.main_menu = MainMenu() 
            except Exception as e: print(e)

    def grant_resources(self, souls_amount, coins_amount):
        if self.player:
            self.player.souls += souls_amount
            self.player.coins += coins_amount
            self.audio_manager.play_sfx('collect')

    def start_dialogue(self, name, lines):
        self.current_speaker_name = name
        self.current_dialogue_lines = lines
        self.current_dialogue_index = 0
        self.game_state = 'dialogue'

    def create_hit_particles(self, pos):
        for _ in range(5):
            Particle(pos, [self.all_sprites, self.particles], 'spark')

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000 
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()

                if self.game_state == 'main_menu':
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_UP or event.key == pygame.K_w: self.main_menu.navigate('up')
                        elif event.key == pygame.K_DOWN or event.key == pygame.K_s: self.main_menu.navigate('down')
                        elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                            action = self.main_menu.select()
                            if action == 'Новая Игра': self.start_new_game()
                            elif action == 'Продолжить': self.load_game()
                            elif action == 'Выход': pygame.quit(); sys.exit()
                    continue 

                # VICTORY (НОВОЕ СОСТОЯНИЕ)
                if self.game_state == 'victory':
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            self.game_state = 'main_menu'
                            self.main_menu = MainMenu()
                    continue

                if self.game_state == 'dialogue':
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN or event.key == pygame.K_e:
                            self.current_dialogue_index += 1
                            if self.current_dialogue_index >= len(self.current_dialogue_lines):
                                self.game_state = 'play'
                    continue

                if self.game_state == 'game_over':
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_r: self.respawn_player()
                    continue

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_TAB or event.key == pygame.K_i:
                        if self.game_state == 'play': self.game_state = 'pause'
                        elif self.game_state == 'pause': self.game_state = 'play'
                    if event.key == pygame.K_ESCAPE:
                        if self.game_state == 'play':
                            self.game_state = 'main_menu'; self.main_menu = MainMenu() 

                if self.game_state == 'levelup':
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_UP: self.levelup_menu.navigate('up')
                        elif event.key == pygame.K_DOWN: self.levelup_menu.navigate('down')
                        elif event.key == pygame.K_RETURN:
                            if self.levelup_menu.select(): self.game_state = 'play'
                        elif event.key == pygame.K_ESCAPE: self.game_state = 'play'
                    continue

                if self.game_state == 'play':
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_SPACE: self.player.perform_jump()
                        
                        if event.key == pygame.K_e:
                            for sprite in self.all_sprites:
                                if isinstance(sprite, (Vendor, ForgottenNPC)):
                                    dist_x = abs(sprite.rect.centerx - self.player.rect.centerx)
                                    if dist_x < 50:
                                        if isinstance(sprite, Vendor):
                                            if not sprite.is_interacting:
                                                name, lines = sprite.start_interaction()
                                                self.start_dialogue(name, lines) 
                                            else: sprite.end_interaction()
                                        elif isinstance(sprite, ForgottenNPC):
                                            name, lines = sprite.interact(self.player)
                                            self.start_dialogue(name, lines) 
                                        break 

                            hit_checkpoint = pygame.sprite.spritecollideany(self.player, self.checkpoints)
                            if hit_checkpoint:
                                hit_checkpoint.activate()
                                self.player.current_hp = self.player.max_hp 
                                self.save_game()
                                self.game_state = 'levelup' 

                            for sprite in self.all_sprites:
                                if isinstance(sprite, Vendor) and sprite.is_interacting:
                                    msg = None
                                    if event.key == pygame.K_1: msg = sprite.buy_item(1)
                                    elif event.key == pygame.K_2: msg = sprite.buy_item(2)
                                    elif event.key == pygame.K_3: msg = sprite.buy_item(3)
                                    elif event.key == pygame.K_9: sprite.end_interaction()
                                    if msg: self.start_dialogue("Торговец", [msg]) 

            if self.game_state == 'main_menu':
                self.main_menu.draw()

            elif self.game_state == 'victory': # ОТРИСОВКА ПОБЕДЫ
                self.screen.fill('white') # Фон подложки
                self.ui.display_victory()
            
            elif self.game_state in ['play', 'pause', 'levelup', 'game_over', 'dialogue']:
                self.screen.fill(COLOR_BG)
                
                # --- ОТРИСОВКА ФОНА (Только если игра активна) ---
                # Получаем смещение камеры для параллакса
                camera_offset = self.all_sprites.offset
                self.background.draw(camera_offset)
                # -------------------------------------------------
                
                if self.game_state == 'play':
                    self.current_level_obj.run()
                    self.all_sprites.update(dt)
                    if self.player.current_hp <= 0: self.game_state = 'game_over'
                    
                    if hasattr(self, 'traps'):
                        hit_traps = pygame.sprite.spritecollide(self.player, self.traps, False)
                        for trap in hit_traps:
                            trap_rect = getattr(trap, 'hitbox', trap.rect)
                            if self.player.rect.colliderect(trap_rect):
                                self.player.get_damage()
                    
                    hit_pickups = pygame.sprite.spritecollide(self.player, self.pickups, True) 
                    for pickup in hit_pickups:

                        # ПРОВЕРКА ПОБЕДЫ
                        if pickup.item_data.effect == 'WIN_GAME':
                            self.game_state = 'victory'
                            print("ПОБЕДА!")
                        if pickup.item_type == 'ability':
                            ab = pickup.item_data.effect.split(':')[1]
                            self.player.abilities[ab] = True
                            self.start_dialogue("НАЙДЕНО", [f"Вы получили способность: {ab.upper()}!", "Нажмите Shift для использования."])
                        else:
                            self.player.inventory.add_item(pickup.item_data)

                    for attack in self.attack_sprites:
                        hits = pygame.sprite.spritecollide(attack, self.enemies, False)
                        for target in hits:
                            target.take_damage(attack.damage)
                            self.create_hit_particles(target.rect.center) 
                            attack.kill()

                if self.player:
                    self.all_sprites.custom_draw(self.player)
                    self.ui.display(self.player)
                    
                    if self.bosses:
                        for boss in self.bosses:
                            if isinstance(boss, Boss) and boss.is_alive and boss.state != 'patrol':
                                self.ui.show_boss_health(boss)
                                break
                
                if self.game_state == 'pause': self.ui.display_inventory(self.player)
                elif self.game_state == 'levelup': self.levelup_menu.draw()
                elif self.game_state == 'game_over': self.ui.display_game_over()
                elif self.game_state == 'dialogue':
                    if self.current_dialogue_index < len(self.current_dialogue_lines):
                        text = self.current_dialogue_lines[self.current_dialogue_index]
                        self.ui.display_dialogue_box(self.current_speaker_name, text)
            
            pygame.display.update()

if __name__ == '__main__':
    game = Game()
    game.run()