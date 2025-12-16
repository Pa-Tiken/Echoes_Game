# src/core/game.py
import pygame
import sys
import json
import os
from src.core.settings import *
from src.entities.player import Player
from src.ui.ui import UI 
from src.ui.ui_menus import LevelUpMenu, MainMenu, ShopMenu, BonfireMenu, SkillDistributionMenu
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
from src.world.objects import Tile, Bonfire
from src.systems.vfx import VFXManager 

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.target_level_name = None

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
        
        self.debuff_manager = DebuffManager()
        self.audio_manager = AudioManager()
        self.audio_manager.set_debuff_manager(self.debuff_manager)
        
        self.ui = UI(self.screen) 
        self.background = Background()
        self.vfx = VFXManager() 
        
        self.game_state = 'main_menu' 
        self.main_menu = MainMenu()
        self.bonfire_menu = BonfireMenu()
        self.skill_menu = None
        
        self.player = None 
        self.progression_manager = ProgressionManager(None) 
        self.current_level_obj = None 
        self.shop_menu = None
        self.active_npc = None
        
        self.current_dialogue_lines = []
        self.current_dialogue_index = 0
        self.current_speaker_name = ""

    def create_tile(self, pos): 
        Tile(pos, TILE_SIZE, [self.all_sprites, self.obstacles])

    def create_enemy(self, pos):
        enemy = Enemy(pos, [self.all_sprites, self.enemies], self.obstacles, self.grant_resources, self.audio_manager, self.trigger_shake)
        if self.player: enemy.import_player(self.player)

    def create_boss(self, pos, boss_type='warrior', uid=None):
        boss = Boss(pos, [self.all_sprites, self.enemies, self.bosses], self.obstacles, self.grant_resources, self.pickups, boss_type, self.audio_manager, uid, self.trigger_shake)
        if self.player: boss.import_player(self.player)
    
    def create_death_particles(self, pos, color):
        for _ in range(15): Particle(pos, [self.all_sprites, self.particles], 'spark')
            
    def create_hit_particles(self, pos):
        for _ in range(5): Particle(pos, [self.all_sprites, self.particles], 'spark')
            
    def trigger_shake(self, intensity=5, duration=10):
        self.all_sprites.start_shake(intensity, duration)

    def create_damage_text(self, pos, value, type='damage'):
        DamageText(pos, value, [self.all_sprites, self.damage_texts], type)

    def start_new_game(self):
        self.all_sprites.empty()
        self.particles.empty()
        self.damage_texts.empty()
        self.current_level_obj = Level(self, 'hall_hub')
        self.game_state = 'play'
        self.audio_manager.play_music('hall_hub')
        self.vfx.start_fade('in')

    def save_game(self):
        if self.player:
            data = self.player.get_save_data()
            try:
                with open('save_file.json', 'w') as f: json.dump(data, f)
                print("Игра сохранена.")
            except Exception as e: print(f"Save error: {e}")

    def grant_resources(self, souls_amount, coins_amount):
        if self.player:
            self.progression_manager.add_souls(souls_amount)
            self.player.coins += coins_amount
            self.audio_manager.play_sfx('collect')
            self.ui.show_notification(f"Опыт: +{souls_amount} | Монеты: +{coins_amount}")

    def create_player(self, pos):
        self.player = Player(pos, [self.all_sprites], self.obstacles, self.all_sprites, self.attack_sprites, self.debuff_manager, self.audio_manager, self.trigger_shake)
        self.player.game_ref = self 
        self.player.particles_ref = self.particles 
        self.progression_manager.player = self.player
        self.progression_manager.sync_from_player()
        for enemy in self.enemies: enemy.import_player(self.player)

    def change_level(self, target_level_name):
        if self.vfx.fade_state is None:
            self.target_level_name = target_level_name
            self.vfx.start_fade('out')

    def execute_level_change(self):
        if self.player:
            saved_data = self.player.get_save_data()
            self.particles.empty()
            self.damage_texts.empty()
            self.current_level_obj = Level(self, self.target_level_name)
            self.audio_manager.play_music(self.target_level_name)
            self.player.load_save_data(saved_data)
            self.progression_manager.player = self.player
            self.progression_manager.sync_from_player()
            self.vfx.start_fade('in')
            self.target_level_name = None

    def respawn_player(self):
        self.load_game()

    def load_game(self):
        if not os.path.exists('save_file.json'): 
            print("Сейв не найден, новая игра.")
            self.start_new_game()
            return
        try:
            with open('save_file.json', 'r') as f: data = json.load(f)
            self.start_new_game()
            if self.player:
                self.player.load_save_data(data)
                self.player.apply_artifact_buffs()
                self.progression_manager.sync_from_player()
        except Exception as e: 
            print(f"Ошибка загрузки: {e}")
            self.start_new_game()

    def start_dialogue(self, name, lines):
        self.current_speaker_name = name
        self.current_dialogue_lines = lines
        self.current_dialogue_index = 0
        self.game_state = 'dialogue'

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000 
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()

                if self.game_state == 'main_menu':
                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_UP, pygame.K_w): self.main_menu.navigate('up')
                        elif event.key in (pygame.K_DOWN, pygame.K_s): self.main_menu.navigate('down')
                        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            a = self.main_menu.select()
                            if a == 'Новая Игра': self.start_new_game()
                            elif a == 'Продолжить': self.load_game()
                            elif a == 'Выход': pygame.quit(); sys.exit()
                    continue 

                if self.game_state == 'bonfire_menu':
                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_UP, pygame.K_w): self.bonfire_menu.navigate('up')
                        elif event.key in (pygame.K_DOWN, pygame.K_s): self.bonfire_menu.navigate('down')
                        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            choice = self.bonfire_menu.select()
                            if choice == 'Сохранить прогресс': self.save_game(); self.ui.show_notification("ПРОГРЕСС СОХРАНЕН")
                            elif choice == 'Распределение навыков': self.skill_menu = SkillDistributionMenu(self.player, self.progression_manager); self.game_state = 'skill_menu'
                            elif choice == 'Уйти': self.game_state = 'play'
                        elif event.key == pygame.K_ESCAPE: self.game_state = 'play'
                    continue

                if self.game_state == 'skill_menu':
                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_UP, pygame.K_w): self.skill_menu.navigate('up')
                        elif event.key in (pygame.K_DOWN, pygame.K_s): self.skill_menu.navigate('down')
                        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            choice = self.skill_menu.select()
                            if choice == 'Назад': self.game_state = 'bonfire_menu'
                            elif choice == 'Свечи (HP)': self.progression_manager.upgrade_stat('hp')
                            elif choice == 'Боевые навыки (DMG)': self.progression_manager.upgrade_stat('dmg')
                            elif choice == 'Воля': self.progression_manager.upgrade_stat('will')
                        elif event.key == pygame.K_ESCAPE: self.game_state = 'bonfire_menu'
                    continue

                if self.game_state == 'play' and self.vfx.fade_state is None:
                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_TAB, pygame.K_i): self.game_state = 'pause'; continue
                        if event.key == pygame.K_SPACE: self.player.buffer_jump()
                        if event.key == pygame.K_k: self.player.shoot_magic()
                        if event.key == pygame.K_e: self.player.switch_weapon()
                        if event.key == pygame.K_r: self.player.heal_with_will()
                        if event.key == pygame.K_f:
                            for s in self.all_sprites:
                                if isinstance(s, (Vendor, ForgottenNPC)):
                                    if (pygame.math.Vector2(s.rect.center)-self.player.pos).length() < 80:
                                        self.active_npc = s
                                        if isinstance(s, Vendor): 
                                            self.shop_menu = ShopMenu(self.player, s); self.game_state = 'shop'
                                        
                                        # [ИСПРАВЛЕНИЕ] Логика квестов NPC
                                        elif isinstance(s, ForgottenNPC): 
                                            if s.state == 'completed':
                                                self.start_dialogue(s.name, ["(Здесь только эхо света...)"])
                                            elif s.state == 'quest_active':
                                                # Проверка выполнения квеста (заберет предмет если есть)
                                                lines = s.check_quest_completion(self.player)
                                                self.start_dialogue(s.name, lines)
                                            else:
                                                # Иначе выбор: помочь или уйти
                                                self.game_state = 'dialogue_choice'
                                        break
                            for b in self.checkpoints:
                                if (pygame.math.Vector2(b.rect.center)-self.player.pos).length() < 80:
                                    self.game_state = 'bonfire_menu'
                                    break
                        if event.key == pygame.K_ESCAPE: self.game_state = 'main_menu'; self.main_menu = MainMenu()

                if self.game_state == 'shop':
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_UP: self.shop_menu.navigate('up')
                        elif event.key == pygame.K_DOWN: self.shop_menu.navigate('down')
                        elif event.key == pygame.K_RETURN:
                            result = self.shop_menu.select()
                            if result == 'exit': self.game_state = 'play'
                            else: 
                                self.ui.show_notification(result) # Отправляем уведомление
                                if "Куплено" in result or "Здоровье" in result: self.audio_manager.play_sfx('collect')
                        elif event.key == pygame.K_ESCAPE: self.game_state = 'play'
                if self.game_state == 'dialogue':
                    if event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN):
                        self.current_dialogue_index += 1
                        if self.current_dialogue_index >= len(self.current_dialogue_lines):
                            if self.active_npc and hasattr(self.active_npc, 'state') and self.active_npc.state == 'completed': self.active_npc.kill()
                            self.game_state = 'play'; self.active_npc = None
                if self.game_state == 'pause':
                    if event.type == pygame.KEYDOWN and event.key in (pygame.K_TAB, pygame.K_i, pygame.K_ESCAPE): self.game_state = 'play'
                if self.game_state == 'victory':
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: self.game_state = 'main_menu'
                if self.game_state == 'game_over':
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_r: self.respawn_player()
                if self.game_state == 'dialogue_choice':
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_e: lines = self.active_npc.make_choice('help'); self.start_dialogue(self.active_npc.name, lines)
                        elif event.key in (pygame.K_q, pygame.K_ESCAPE): lines = self.active_npc.make_choice('ignore'); self.start_dialogue(self.active_npc.name, lines)

            self.audio_manager.update()
            if self.game_state == 'play':
                self.current_level_obj.run()
                self.all_sprites.update(dt)
                self.damage_texts.update(dt)
                self.vfx.update(dt)
                if self.vfx.fade_state == 'complete_out': self.execute_level_change()
                if self.player.current_hp <= 0: self.game_state = 'game_over'
                
                hits = pygame.sprite.spritecollide(self.player, self.checkpoints, False)
                for bonfire in hits:
                    if bonfire.activate():
                        self.player.current_hp = self.player.max_hp
                        self.player.will_charges = self.player.will_max_charges
                        self.create_damage_text(self.player.rect.midtop, "RESTORED", 'heal')

                for sprite in self.all_sprites:
                    if isinstance(sprite, Projectile):
                        if sprite.owner_type == 'enemy' and sprite.rect.colliderect(self.player.rect):
                            self.player.get_damage(sprite.damage, 'magic'); self.create_damage_text(self.player.rect.midtop, sprite.damage, 'damage'); sprite.kill()
                        elif sprite.owner_type == 'player':
                            hits = pygame.sprite.spritecollide(sprite, self.enemies, False)
                            for t in hits: 
                                if hasattr(t, 'take_damage'): t.take_damage(sprite.damage); self.create_damage_text(t.rect.midtop, sprite.damage, 'damage'); sprite.kill(); break
                
                if hasattr(self, 'traps'):
                    hit_traps = pygame.sprite.spritecollide(self.player, self.traps, False)
                    for trap in hit_traps:
                        if self.player.rect.colliderect(getattr(trap, 'hitbox', trap.rect)):
                            dmg = trap.damage
                            if self.debuff_manager.get_debuff_modifier('trap_damage') > 1.0: dmg = 2
                            self.player.get_damage(amount=dmg, source='trap'); self.create_damage_text(self.player.rect.midtop, dmg, 'damage')

                for pickup in pygame.sprite.spritecollide(self.player, self.pickups, True):
                    if pickup.uid: self.player.world_state.append(pickup.uid)
                    if pickup.item_data.effect == 'WIN_GAME': self.game_state = 'victory'
                    if pickup.item_data.item_type == 'ability':
                        ab = pickup.item_data.effect.split(':')[1]
                        self.player.abilities[ab] = True
                        self.start_dialogue("НАЙДЕНО", [f"Способность: {ab.upper()}!", "Нажмите Shift."])
                    else:
                        self.player.inventory.add_item(pickup.item_data); self.ui.show_notification(f"Подобрано: {pickup.item_data.name}")

                for attack in self.attack_sprites:
                    hits = pygame.sprite.spritecollide(attack, self.enemies, False)
                    for target in hits:
                        if hasattr(target, 'take_damage'):
                            dead = target.take_damage(attack.damage); self.create_damage_text(target.rect.midtop, attack.damage, 'damage')
                            if dead: self.create_death_particles(target.rect.center, 'orange')
                            else: self.create_hit_particles(target.rect.center)
                        attack.kill()
                for s in self.all_sprites:
                    if isinstance(s, ForgottenNPC): s.update(dt)

            if self.game_state == 'main_menu': self.main_menu.draw()
            elif self.game_state == 'bonfire_menu': self.bonfire_menu.draw()
            elif self.game_state == 'skill_menu': self.skill_menu.draw()
            
            # [ИСПРАВЛЕНИЕ] Отрисовка магазина и уведомлений поверх него
            elif self.game_state == 'shop' and self.shop_menu: 
                self.shop_menu.draw()
                self.ui.display_notifications() # Рисуем уведомления поверх магазина
            
            elif self.game_state == 'victory': self.ui.display_victory()
            elif self.game_state == 'game_over': self.ui.display_game_over()
            else:
                self.screen.fill(COLOR_BG)
                if self.game_state != 'pause': self.background.draw(self.all_sprites.offset)
                if self.player:
                    self.all_sprites.custom_draw(self.player)
                    if self.game_state == 'play': self.vfx.draw(self); self.ui.display(self.player)
                    if self.bosses:
                        for boss in self.bosses:
                            if isinstance(boss, Boss) and boss.is_alive and boss.state != 'patrol': self.ui.show_boss_health(boss); break
                if self.game_state == 'pause': self.ui.display_inventory(self.player, self.current_level_obj.level_name)
                elif self.game_state == 'dialogue_choice':
                    overlay = pygame.Surface((SCREEN_WIDTH, 200)); overlay.fill('black'); overlay.set_alpha(200); rect = overlay.get_rect(bottom=SCREEN_HEIGHT)
                    self.screen.blit(overlay, rect)
                    self.screen.blit(self.ui.font.render(self.active_npc.name, True, 'purple'), (50, rect.top + 20))
                    self.screen.blit(self.ui.dialogue_font.render("Как поступить?", True, 'white'), (50, rect.top + 60))
                    self.screen.blit(self.ui.font.render("[E] Помочь", True, 'gold'), (50, rect.top + 110))
                    self.screen.blit(self.ui.font.render("[Q] Уйти", True, 'gray'), (450, rect.top + 110))
                elif self.game_state == 'dialogue':
                    if self.current_dialogue_index < len(self.current_dialogue_lines):
                        self.ui.display_dialogue_box(self.current_speaker_name, self.current_dialogue_lines[self.current_dialogue_index])
            
            pygame.display.update()