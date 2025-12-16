# src/core/game.py
import pygame
import sys
import json
import os
import random 
from src.core.settings import *
from src.entities.player import Player
from src.ui.ui import UI 
from src.ui.ui_menus import LevelUpMenu, MainMenu, ShopMenu
from src.ui.damage_text import DamageText 
from src.systems.projectile import Projectile 
from src.systems.debuffs import DebuffManager
from src.entities.npc import ForgottenNPC, Vendor
from src.systems.progression import ProgressionManager
from src.core.camera import CameraGroup 
from src.world.level import Level 
from src.entities.enemy import Enemy 
from src.entities.boss import Boss 
from src.items.item import Pickup 
from src.systems.particles import Particle 
from src.world.background import Background 
from src.systems.audio import AudioManager
from src.world.objects import Tile
from src.systems.vfx import VFXManager # [НОВОЕ] Импорт света

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.target_level_name = None # Буфер для перехода

        # Группы спрайтов
        self.all_sprites = CameraGroup() 
        self.obstacles = pygame.sprite.Group()
        self.attack_sprites = pygame.sprite.Group() 
        self.enemies = pygame.sprite.Group()
        self.bosses = pygame.sprite.Group() 
        self.checkpoints = pygame.sprite.Group()
        self.pickups = pygame.sprite.Group() 
        self.particles = pygame.sprite.Group() 
        self.traps = pygame.sprite.Group() 
        self.transitions = pygame.sprite.Group() 
        self.damage_texts = pygame.sprite.Group()
        
        # Системы
        self.debuff_manager = DebuffManager()
        self.audio_manager = AudioManager()
        self.audio_manager.set_debuff_manager(self.debuff_manager)
        
        self.ui = UI(self.screen) 
        self.background = Background()
        self.vfx = VFXManager() # [НОВОЕ] Инициализация света
        
        # Состояния игры
        self.game_state = 'main_menu' 
        self.main_menu = MainMenu()
        
        self.current_dialogue_lines = []
        self.current_dialogue_index = 0
        self.current_speaker_name = ""
        
        self.player = None 
        self.progression_manager = None 
        self.levelup_menu = None 
        self.current_level_obj = None 
        self.shop_menu = None
        self.active_npc = None

    def trigger_shake(self, intensity=5, duration=10):
        self.all_sprites.start_shake(intensity, duration)

    def create_death_particles(self, pos, color):
        for _ in range(15): 
            Particle(pos, [self.all_sprites, self.particles], 'spark')

    def create_damage_text(self, pos, value, type='damage'):
        DamageText(pos, value, [self.all_sprites, self.damage_texts], type)

    def start_new_game(self):
        self.all_sprites.empty()
        self.particles.empty()
        self.damage_texts.empty()
        self.current_level_obj = Level(self, 'hall_hub')
        self.game_state = 'play'
        self.audio_manager.play_music('hall_hub')
        self.vfx.start_fade('in') # Появление при старте

    def load_game(self):
        if not os.path.exists('save_file.json'): return
        try:
            with open('save_file.json', 'r') as f: data = json.load(f)
            self.start_new_game()
            if self.player:
                self.player.load_save_data(data)
                self.player.apply_artifact_buffs()
        except Exception as e:
            print(f"Ошибка сохранения: {e}")
            self.start_new_game()

    def create_tile(self, pos): 
        Tile(pos, TILE_SIZE, [self.all_sprites, self.obstacles])

    def create_enemy(self, pos):
        enemy = Enemy(pos, [self.all_sprites, self.enemies], self.obstacles, self.grant_resources, self.audio_manager, self.trigger_shake)
        if self.player: enemy.import_player(self.player)

    def create_boss(self, pos, boss_type='warrior', uid=None):
        boss = Boss(pos, [self.all_sprites, self.enemies, self.bosses], self.obstacles, self.grant_resources, self.pickups, boss_type, self.audio_manager, uid, self.trigger_shake)
        if self.player: boss.import_player(self.player)

    def create_player(self, pos):
        self.player = Player(
            pos, [self.all_sprites], self.obstacles, 
            self.all_sprites, self.attack_sprites, self.debuff_manager,
            self.audio_manager, self.trigger_shake
        )
        self.player.particles_ref = self.particles 
        if self.progression_manager is None:
            self.progression_manager = ProgressionManager(self.player)
            self.player.souls = 0; self.player.coins = 0
        else: self.progression_manager.player = self.player
        self.levelup_menu = LevelUpMenu(self.player, self.progression_manager)
        
        for enemy in self.enemies: enemy.import_player(self.player)

    def change_level(self, target_level_name):
        """Запуск эффекта затухания перед сменой уровня"""
        if self.vfx.fade_state is None:
            self.target_level_name = target_level_name
            self.vfx.start_fade('out')

    def execute_level_change(self):
        """Техническая смена уровня (вызывается когда экран стал черным)"""
        self.particles.empty()
        self.damage_texts.empty()
        saved_data = self.player.get_save_data()
        
        self.current_level_obj = Level(self, self.target_level_name)
        self.audio_manager.play_music(self.target_level_name)
        
        self.player.load_save_data(saved_data)
        self.progression_manager.player = self.player
        self.levelup_menu = LevelUpMenu(self.player, self.progression_manager)
        
        # Плавное появление
        self.vfx.start_fade('in')
        self.target_level_name = None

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
            self.ui.show_notification(f"Получено: {souls_amount} душ, {coins_amount} монет")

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

                # --- MENU ---
                if self.game_state == 'main_menu':
                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_UP, pygame.K_w): self.main_menu.navigate('up')
                        elif event.key in (pygame.K_DOWN, pygame.K_s): self.main_menu.navigate('down')
                        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            action = self.main_menu.select()
                            if action == 'Новая Игра': self.start_new_game()
                            elif action == 'Продолжить': self.load_game()
                            elif action == 'Выход': pygame.quit(); sys.exit()
                    continue 

                # --- SHOP ---
                if self.game_state == 'shop':
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_UP: self.shop_menu.navigate('up')
                        elif event.key == pygame.K_DOWN: self.shop_menu.navigate('down')
                        elif event.key == pygame.K_RETURN:
                            result = self.shop_menu.select()
                            if result == 'exit': self.game_state = 'play'
                            else: print(result)
                        elif event.key == pygame.K_ESCAPE: self.game_state = 'play'
                    continue

                # --- DIALOGUE CHOICE ---
                if self.game_state == 'dialogue_choice':
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_e:
                            lines = self.active_npc.make_choice('help')
                            self.start_dialogue(self.active_npc.name, lines)
                        elif event.key in (pygame.K_q, pygame.K_ESCAPE):
                            lines = self.active_npc.make_choice('ignore')
                            self.start_dialogue(self.active_npc.name, lines)
                    continue

                # --- DIALOGUE ---
                if self.game_state == 'dialogue':
                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                            self.current_dialogue_index += 1
                            if self.current_dialogue_index >= len(self.current_dialogue_lines):
                                if self.active_npc and hasattr(self.active_npc, 'state') and self.active_npc.state == 'completed':
                                     self.active_npc.kill()
                                self.game_state = 'play'
                                self.active_npc = None
                    continue

                # --- PLAY ---
                if self.game_state == 'play':
                    # Блокируем ввод во время затухания для стабильности
                    if self.vfx.fade_state is not None: continue

                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_TAB, pygame.K_i): self.game_state = 'pause'; continue
                        
                        # Управление игроком
                        if event.key == pygame.K_SPACE: self.player.buffer_jump()
                        if event.key == pygame.K_e: self.player.switch_weapon()
                        
                        # Лечение
                        if event.key == pygame.K_r: 
                            old_hp = self.player.current_hp
                            self.player.heal_with_will()
                            healed = self.player.current_hp - old_hp
                            if healed > 0: self.create_damage_text(self.player.rect.midtop, healed, 'heal')
                        
                        # Магия
                        if event.key == pygame.K_k: self.player.shoot_magic()
                        
                        # Взаимодействие
                        if event.key == pygame.K_f:
                            for sprite in self.all_sprites:
                                if isinstance(sprite, (Vendor, ForgottenNPC)):
                                    dist = (pygame.math.Vector2(sprite.rect.center) - self.player.pos).length()
                                    if dist < 80:
                                        self.active_npc = sprite
                                        if isinstance(sprite, Vendor):
                                            self.shop_menu = ShopMenu(self.player, sprite); self.game_state = 'shop'
                                        elif isinstance(sprite, ForgottenNPC):
                                            if sprite.state == 'completed': self.start_dialogue(sprite.name, ["(Здесь только эхо света...)"])
                                            elif sprite.state == 'quest_active': lines = sprite.check_quest_completion(self.player); self.start_dialogue(sprite.name, lines)
                                            elif sprite.state in ('idle', 'ignored'): self.game_state = 'dialogue_choice'
                                        break
                        if event.key == pygame.K_ESCAPE: self.game_state = 'main_menu'; self.main_menu = MainMenu() 

                # --- OTHER STATES ---
                if self.game_state == 'pause':
                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_TAB, pygame.K_i, pygame.K_ESCAPE): self.game_state = 'play'; continue
                if self.game_state == 'levelup':
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_UP: self.levelup_menu.navigate('up')
                        elif event.key == pygame.K_DOWN: self.levelup_menu.navigate('down')
                        elif event.key == pygame.K_RETURN: 
                            if self.levelup_menu.select(): self.game_state = 'play'
                        elif event.key == pygame.K_ESCAPE: self.game_state = 'play'
                if self.game_state == 'game_over':
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_r: self.respawn_player()
                if self.game_state == 'victory':
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: self.game_state = 'main_menu'; self.main_menu = MainMenu()

            # --- UPDATE ---
            self.audio_manager.update()

            if self.game_state == 'play':
                self.current_level_obj.run()
                self.all_sprites.update(dt)
                self.damage_texts.update(dt)
                self.vfx.update(dt) # Обновление света и Fade
                
                # Проверка завершения Fade Out для переключения уровня
                if self.vfx.fade_state == 'complete_out':
                    self.execute_level_change()
                
                if self.player.current_hp <= 0: self.game_state = 'game_over'
                
                # --- ОБРАБОТКА СНАРЯДОВ ---
                for sprite in self.all_sprites:
                    if isinstance(sprite, Projectile):
                         if sprite.owner_type == 'enemy' and sprite.rect.colliderect(self.player.rect):
                             self.player.get_damage(sprite.damage, 'magic')
                             self.create_damage_text(self.player.rect.midtop, sprite.damage, 'damage')
                             sprite.kill()
                         elif sprite.owner_type == 'player':
                             hit_enemies = pygame.sprite.spritecollide(sprite, self.enemies, False)
                             for target in hit_enemies:
                                 if hasattr(target, 'take_damage'):
                                     target.take_damage(sprite.damage)
                                     self.create_damage_text(target.rect.midtop, sprite.damage, 'damage')
                                     sprite.kill()
                                     break
                
                # --- ЛОВУШКИ ---
                if hasattr(self, 'traps'):
                    hit_traps = pygame.sprite.spritecollide(self.player, self.traps, False)
                    for trap in hit_traps:
                        trap_rect = getattr(trap, 'hitbox', trap.rect)
                        if self.player.rect.colliderect(trap_rect):
                            dmg = trap.damage
                            trap_mod = self.debuff_manager.get_debuff_modifier('trap_damage')
                            if trap_mod > 1.0: dmg = 2
                            self.player.get_damage(amount=dmg, source='trap')
                            self.create_damage_text(self.player.rect.midtop, dmg, 'damage')
                
                # --- ПРЕДМЕТЫ ---
                hit_pickups = pygame.sprite.spritecollide(self.player, self.pickups, True) 
                for pickup in hit_pickups:
                    if pickup.uid: self.player.world_state.append(pickup.uid)
                    if pickup.item_data.effect == 'WIN_GAME': self.game_state = 'victory'
                    if pickup.item_type == 'ability':
                        ab = pickup.item_data.effect.split(':')[1]
                        self.player.abilities[ab] = True
                        self.start_dialogue("НАЙДЕНО", [f"Вы получили способность: {ab.upper()}!", "Нажмите Shift для использования."])
                    else:
                        self.player.inventory.add_item(pickup.item_data)
                        self.ui.show_notification(f"Подобрано: {pickup.item_data.name}")

                # --- АТАКИ БЛИЖНЕГО БОЯ ---
                for attack in self.attack_sprites:
                    hits = pygame.sprite.spritecollide(attack, self.enemies, False)
                    for target in hits:
                        if hasattr(target, 'take_damage'):
                            dead = target.take_damage(attack.damage)
                            self.create_damage_text(target.rect.midtop, attack.damage, 'damage')
                            if dead: self.create_death_particles(target.rect.center, 'orange')
                            else: self.create_hit_particles(target.rect.center)
                        attack.kill()
                
                for sprite in self.all_sprites:
                    if isinstance(sprite, ForgottenNPC): sprite.update(dt)

            # --- DRAW ---
            if self.game_state == 'main_menu':
                self.main_menu.draw()
            elif self.game_state == 'victory':
                self.screen.fill('white'); self.ui.display_victory()
            else:
                self.screen.fill(COLOR_BG)
                if self.game_state != 'pause':
                    camera_offset = self.all_sprites.offset
                    self.background.draw(camera_offset)
                
                if self.player:
                    self.all_sprites.custom_draw(self.player)
                    
                    if self.game_state == 'play':
                        self.vfx.draw(self) # Свет и Fade
                        self.ui.display(self.player)
                        if self.bosses:
                            for boss in self.bosses:
                                if isinstance(boss, Boss) and boss.is_alive and boss.state != 'patrol':
                                    self.ui.show_boss_health(boss); break
                
                if self.game_state == 'pause': self.ui.display_inventory(self.player, self.current_level_obj.level_name)
                elif self.game_state == 'levelup': self.levelup_menu.draw()
                elif self.game_state == 'game_over': self.ui.display_game_over()
                elif self.game_state == 'shop': self.shop_menu.draw()
                
                elif self.game_state == 'dialogue_choice':
                    overlay = pygame.Surface((SCREEN_WIDTH, 200)); overlay.fill('black'); overlay.set_alpha(200); rect = overlay.get_rect(bottom=SCREEN_HEIGHT)
                    self.screen.blit(overlay, rect)
                    name_surf = self.ui.font.render(self.active_npc.name, True, 'purple'); self.screen.blit(name_surf, (50, rect.top + 20))
                    text_surf = self.ui.dialogue_font.render("Как поступить?", True, 'white'); self.screen.blit(text_surf, (50, rect.top + 60))
                    opt1 = self.ui.font.render("[E] Помочь вспомнить", True, 'gold'); opt2 = self.ui.font.render("[Q] Пройти мимо", True, 'gray')
                    self.screen.blit(opt1, (50, rect.top + 110)); self.screen.blit(opt2, (450, rect.top + 110))
                
                elif self.game_state == 'dialogue':
                    if self.current_dialogue_index < len(self.current_dialogue_lines):
                        text = self.current_dialogue_lines[self.current_dialogue_index]
                        self.ui.display_dialogue_box(self.current_speaker_name, text)
            
            pygame.display.update()