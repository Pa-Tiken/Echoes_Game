# src/core/game.py
import pygame
import sys
import json
import os
from src.core.settings import *
from src.entities.player import Player
from src.ui.ui import UI 
from src.ui.ui_menus import LevelUpMenu, MainMenu, ShopMenu, BonfireMenu, SkillDistributionMenu, SettingsMenu, SlotMenu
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
        self.fullscreen = False
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.target_level_name = None

        # --- Группы спрайтов ---
        self.all_sprites = CameraGroup() # Основная группа с камерой
        self.obstacles = pygame.sprite.Group() # Препятствия (стены, пол)
        self.attack_sprites = pygame.sprite.Group() # Атаки игрока
        self.enemies = pygame.sprite.Group()
        self.bosses = pygame.sprite.Group() 
        self.checkpoints = pygame.sprite.Group() # Костры
        self.pickups = pygame.sprite.Group() # Предметы на земле
        self.particles = pygame.sprite.Group() 
        self.traps = pygame.sprite.Group() 
        self.transitions = pygame.sprite.Group() # Зоны перехода между уровнями
        self.damage_texts = pygame.sprite.Group() # Всплывающий урон
        
        # --- Системы ---
        self.debuff_manager = DebuffManager()
        self.audio_manager = AudioManager()
        self.audio_manager.set_debuff_manager(self.debuff_manager)
        
        self.ui = UI(self.screen) 
        self.background = Background()
        self.vfx = VFXManager() 
        
        # --- Состояния игры и Меню ---
        self.game_state = 'main_menu' 
        self.main_menu = MainMenu()
        self.bonfire_menu = BonfireMenu()
        self.settings_menu = SettingsMenu(self)
        self.slot_menu = SlotMenu()
        self.skill_menu = None
        
        self.player = None 
        self.progression_manager = ProgressionManager(None) 
        self.current_level_obj = None 
        self.shop_menu = None
        self.active_npc = None
        self.is_game_active = False # Флаг активной сессии
        
        # Диалоговая система
        self.current_dialogue_lines = []
        self.current_dialogue_index = 0
        self.current_speaker_name = ""

    def toggle_fullscreen(self):
        """Переключение полноэкранного режима."""
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        # Обновляем ссылки на поверхность отрисовки во всех системах
        self.ui.display_surface = self.screen
        self.all_sprites.display_surface = self.screen
        self.background.layer1.display_surface = self.screen
        self.background.layer2.display_surface = self.screen
        self.background.layer3.display_surface = self.screen

    # --- Фабричные методы создания объектов ---
    def create_tile(self, pos): 
        Tile(pos, TILE_SIZE, [self.all_sprites, self.obstacles])

    def create_enemy(self, pos, uid=None):
        enemy = Enemy(pos, [self.all_sprites, self.enemies], self.obstacles, self.grant_resources, self.audio_manager, self.trigger_shake, uid=uid)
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

    # --- Управление игрой ---
    def start_new_game(self):
        """Запуск новой игры: очистка групп и загрузка Хаба."""
        self.all_sprites.empty()
        self.particles.empty()
        self.damage_texts.empty()
        self.current_level_obj = Level(self, 'hall_hub')
        self.game_state = 'play'
        self.audio_manager.play_music('hall_hub')
        self.vfx.start_fade('in')
        self.is_game_active = True

    def save_game(self, slot_num):
        """Сохранение состояния игрока в JSON файл."""
        if self.player:
            data = self.player.get_save_data()
            filename = f'save_slot_{slot_num}.json'
            try:
                with open(filename, 'w') as f: json.dump(data, f)
                print(f"Игра сохранена в слот {slot_num}.")
                self.ui.show_notification(f"СОХРАНЕНО: СЛОТ {slot_num}")
                self.slot_menu = SlotMenu() # Обновляем список (показать, что слот занят)
            except Exception as e: print(f"Save error: {e}")

    def load_game(self, slot_num):
        """Загрузка состояния из JSON файла."""
        filename = f'save_slot_{slot_num}.json'
        if not os.path.exists(filename): 
            self.ui.show_notification("Слот пуст!")
            return False
        try:
            with open(filename, 'r') as f: data = json.load(f)
            self.start_new_game() # Сброс мира перед загрузкой статов
            if self.player:
                self.player.load_save_data(data)
                self.player.apply_artifact_buffs()
                self.progression_manager.sync_from_player()
            return True
        except Exception as e: 
            print(f"Ошибка загрузки: {e}")
            return False

    def grant_resources(self, souls_amount, coins_amount):
        """Награда за убийство врагов."""
        if self.player:
            self.progression_manager.add_souls(souls_amount)
            self.player.coins += coins_amount
            self.audio_manager.play_sfx('collect')
            self.ui.show_notification(f"Опыт: +{souls_amount} | Монеты: +{coins_amount}")

    def create_player(self, pos):
        """Создание объекта игрока."""
        self.player = Player(pos, [self.all_sprites], self.obstacles, self.all_sprites, self.attack_sprites, self.debuff_manager, self.audio_manager, self.trigger_shake)
        self.player.game_ref = self 
        self.player.particles_ref = self.particles 
        self.progression_manager.player = self.player
        self.progression_manager.sync_from_player()
        for enemy in self.enemies: enemy.import_player(self.player)

    def change_level(self, target_level_name):
        """Инициализация перехода на другой уровень."""
        if self.vfx.fade_state is None:
            self.target_level_name = target_level_name
            self.vfx.start_fade('out')

    def execute_level_change(self):
        """Фактическая смена уровня после затемнения."""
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
        """Логика респавна (возврат в меню)."""
        self.game_state = 'main_menu'
        self.is_game_active = False

    def start_dialogue(self, name, lines):
        """Запуск диалога."""
        self.current_speaker_name = name
        self.current_dialogue_lines = lines
        self.current_dialogue_index = 0
        self.game_state = 'dialogue'

    def run(self):
        """Главный игровой цикл."""
        while True:
            dt = self.clock.tick(FPS) / 1000 
            events = pygame.event.get()
            
            mouse_pos = pygame.mouse.get_pos()
            mouse_click = False

            # --- Обработка событий ---
            for event in events:
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: mouse_click = True
                
                # Ввод для меню
                is_nav_up = False
                is_nav_down = False
                is_confirm = False
                is_cancel = False
                
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w): is_nav_up = True
                    if event.key in (pygame.K_DOWN, pygame.K_s): is_nav_down = True
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE): is_confirm = True
                    if event.key == pygame.K_ESCAPE: is_cancel = True

                # --- ЛОГИКА МЕНЮ И СОСТОЯНИЙ ---
                
                if self.game_state == 'main_menu':
                    hover_choice = self.main_menu.update_mouse(mouse_pos, mouse_click)
                    action = hover_choice if hover_choice else None
                    
                    if is_nav_up: self.main_menu.navigate('up')
                    elif is_nav_down: self.main_menu.navigate('down')
                    elif is_confirm: action = self.main_menu.select()
                    
                    if action:
                        if action == 'Новая Игра': self.start_new_game()
                        elif action == 'Продолжить': 
                            if self.is_game_active: self.game_state = 'play'
                            else: self.ui.show_notification("Нет активной игры!")
                        elif action == 'Загрузить':
                             self.slot_menu = SlotMenu()
                             self.game_state = 'load_slot_menu'
                        elif action == 'Настройки': self.game_state = 'settings'
                        elif action == 'Выход': pygame.quit(); sys.exit()

                elif self.game_state == 'load_slot_menu':
                    hover_choice = self.slot_menu.update_mouse(mouse_pos, mouse_click)
                    action = hover_choice if hover_choice else None
                    if is_nav_up: self.slot_menu.navigate('up')
                    elif is_nav_down: self.slot_menu.navigate('down')
                    elif is_confirm: action = self.slot_menu.select()
                    elif is_cancel: self.game_state = 'main_menu'

                    if action:
                        if action == 'Назад': self.game_state = 'main_menu'
                        else:
                            idx = self.slot_menu.get_slot_index()
                            if idx and self.load_game(idx): self.game_state = 'play'

                # ... (Аналогичная логика для других меню: save_slot_menu, settings, bonfire_menu, skill_menu, shop) ...
                # (Для краткости я не дублирую очевидный код меню, он идентичен структуре выше)
                elif self.game_state == 'save_slot_menu':
                    hover_choice = self.slot_menu.update_mouse(mouse_pos, mouse_click)
                    action = hover_choice if hover_choice else None
                    if is_nav_up: self.slot_menu.navigate('up')
                    elif is_confirm: action = self.slot_menu.select()
                    elif is_cancel: self.game_state = 'bonfire_menu'
                    
                    if action:
                        if action == 'Назад': self.game_state = 'bonfire_menu'
                        else:
                            idx = self.slot_menu.get_slot_index()
                            if idx: 
                                self.save_game(idx)
                                self.game_state = 'play' 

                elif self.game_state == 'settings':
                    hover_choice = self.settings_menu.update_mouse(mouse_pos, mouse_click)
                    action = hover_choice if hover_choice else None
                    
                    if is_nav_up: self.settings_menu.navigate('up')
                    elif is_confirm: action = self.settings_menu.select()
                    elif is_cancel: self.game_state = 'main_menu'
                    
                    if action:
                        if self.settings_menu.select_action(action) == 'back': self.game_state = 'main_menu'

                elif self.game_state == 'bonfire_menu':
                    hover_choice = self.bonfire_menu.update_mouse(mouse_pos, mouse_click)
                    action = hover_choice if hover_choice else None
                    
                    if is_nav_up: self.bonfire_menu.navigate('up')
                    elif is_confirm: action = self.bonfire_menu.select()
                    elif is_cancel: self.game_state = 'play'

                    if action:
                        if action == 'Сохранить': 
                             self.slot_menu = SlotMenu()
                             self.game_state = 'save_slot_menu'
                        elif action == 'Навыки': 
                             self.skill_menu = SkillDistributionMenu(self.player, self.progression_manager)
                             self.game_state = 'skill_menu'
                        elif action == 'Уйти': self.game_state = 'play'

                elif self.game_state == 'skill_menu':
                    hover_choice = self.skill_menu.update_mouse(mouse_pos, mouse_click)
                    action = hover_choice if hover_choice else None
                    if is_nav_up: self.skill_menu.navigate('up')
                    elif is_confirm: action = self.skill_menu.select()
                    elif is_cancel: self.game_state = 'bonfire_menu'
                    
                    if action:
                         if action == 'Назад': self.game_state = 'bonfire_menu'
                         elif action == 'Свечи (HP)': self.progression_manager.upgrade_stat('hp')
                         elif action == 'Боевые навыки (DMG)': self.progression_manager.upgrade_stat('dmg')
                         elif action == 'Воля': self.progression_manager.upgrade_stat('will')

                elif self.game_state == 'shop':
                    if is_nav_up: self.shop_menu.navigate('up')
                    elif is_nav_down: self.shop_menu.navigate('down')
                    elif is_confirm:
                        result = self.shop_menu.select()
                        if result == 'exit': self.game_state = 'play'
                        else: 
                            self.ui.show_notification(result)
                            if "Куплено" in result or "Здоровье" in result: self.audio_manager.play_sfx('collect')
                    elif is_cancel: self.game_state = 'play'
                
                elif self.game_state == 'dialogue_choice':
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_e: 
                            lines = self.active_npc.make_choice('help')
                            self.start_dialogue(self.active_npc.name, lines)
                        elif event.key in (pygame.K_q, pygame.K_ESCAPE): 
                            lines = self.active_npc.make_choice('ignore')
                            self.start_dialogue(self.active_npc.name, lines)

                elif self.game_state == 'play' and self.vfx.fade_state is None:
                    # Управление в игре (Обрабатываем только если игра не на паузе и нет перехода)
                    if event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_TAB, pygame.K_i): self.game_state = 'pause'
                        elif event.key == pygame.K_ESCAPE: self.game_state = 'main_menu'; self.main_menu = MainMenu()
                        elif event.key == pygame.K_SPACE: self.player.buffer_jump()
                        elif event.key == pygame.K_k: self.player.shoot_magic()
                        elif event.key == pygame.K_e: self.player.switch_weapon()
                        elif event.key == pygame.K_r: self.player.heal_with_will()
                        elif event.key == pygame.K_LSHIFT: 
                            if self.player.abilities['dash']: self.player.perform_dash()
                        elif event.key == pygame.K_z: self.player.perform_roll()
                        
                        elif event.key == pygame.K_f:
                            # Проверка взаимодействия с NPC
                            for s in self.all_sprites:
                                if isinstance(s, (Vendor, ForgottenNPC)):
                                    if (pygame.math.Vector2(s.rect.center)-self.player.pos).length() < 100:
                                        self.active_npc = s
                                        if isinstance(s, Vendor): 
                                            self.shop_menu = ShopMenu(self.player, s); self.game_state = 'shop'
                                        elif isinstance(s, ForgottenNPC): 
                                            if s.state == 'completed':
                                                self.start_dialogue(s.name, ["(Здесь только эхо света...)"])
                                            elif s.state == 'quest_active':
                                                lines = s.check_quest_completion(self.player)
                                                self.start_dialogue(s.name, lines)
                                            else:
                                                self.game_state = 'dialogue_choice'
                                        break
                            # Проверка взаимодействия с костром
                            for b in self.checkpoints:
                                if (pygame.math.Vector2(b.rect.center)-self.player.pos).length() < 100:
                                    self.game_state = 'bonfire_menu'
                                    break

                elif self.game_state == 'dialogue':
                    if is_confirm:
                        self.current_dialogue_index += 1
                        if self.current_dialogue_index >= len(self.current_dialogue_lines):
                            # Конец диалога
                            if self.active_npc and hasattr(self.active_npc, 'state') and self.active_npc.state == 'completed': self.active_npc.kill()
                            self.game_state = 'play'; self.active_npc = None

                elif self.game_state == 'pause':
                    if event.type == pygame.KEYDOWN and event.key in (pygame.K_TAB, pygame.K_i, pygame.K_ESCAPE): self.game_state = 'play'

                elif self.game_state == 'victory':
                    if is_cancel or is_confirm: self.game_state = 'main_menu'

                elif self.game_state == 'game_over':
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_r: self.respawn_player()
                    elif is_cancel: self.game_state = 'main_menu'
            
            # --- ОБНОВЛЕНИЕ СИСТЕМ ---
            self.audio_manager.update()
            
            if self.game_state == 'play':
                self.current_level_obj.run()
                self.all_sprites.update(dt)
                self.damage_texts.update(dt)
                self.vfx.update(dt)
                if self.vfx.fade_state == 'complete_out': self.execute_level_change()
                if self.player.current_hp <= 0: self.game_state = 'game_over'
                
                # Логика костра (восстановление)
                hits = pygame.sprite.spritecollide(self.player, self.checkpoints, False)
                for bonfire in hits:
                    if bonfire.activate():
                        self.player.current_hp = self.player.max_hp
                        self.player.will_charges = self.player.will_max_charges
                        self.create_damage_text(self.player.rect.midtop, "RESTORED", 'heal')
                        # Респавн врагов
                        self.player.world_state = [uid for uid in self.player.world_state if not uid.startswith('enemy_')]
                        print("Враги респавнились!")

                # Логика снарядов
                for sprite in self.all_sprites:
                    if isinstance(sprite, Projectile):
                        if sprite.owner_type == 'enemy' and sprite.rect.colliderect(self.player.rect):
                            self.player.get_damage(sprite.damage, 'magic'); self.create_damage_text(self.player.rect.midtop, sprite.damage, 'damage'); sprite.kill()
                        elif sprite.owner_type == 'player':
                            hits = pygame.sprite.spritecollide(sprite, self.enemies, False)
                            for t in hits: 
                                if hasattr(t, 'take_damage'): t.take_damage(sprite.damage); self.create_damage_text(t.rect.midtop, sprite.damage, 'damage'); sprite.kill(); break
                
                # Ловушки
                hit_traps = pygame.sprite.spritecollide(self.player, self.traps, False)
                for trap in hit_traps:
                    if self.player.rect.colliderect(getattr(trap, 'hitbox', trap.rect)):
                        dmg = trap.damage
                        if self.debuff_manager.get_debuff_modifier('trap_damage') > 1.0: dmg = 2
                        self.player.get_damage(amount=dmg, source='trap'); self.create_damage_text(self.player.rect.midtop, dmg, 'damage')

                # Предметы (Pickups)
                for pickup in pygame.sprite.spritecollide(self.player, self.pickups, True):
                    if pickup.uid: self.player.world_state.append(pickup.uid)
                    if pickup.item_data.effect == 'WIN_GAME': self.game_state = 'victory'
                    if pickup.item_data.item_type == 'ability':
                        ab = pickup.item_data.effect.split(':')[1]
                        self.player.abilities[ab] = True
                        self.start_dialogue("НАЙДЕНО", [f"Способность: {ab.upper()}!", "Нажмите Shift."])
                    else:
                        self.player.inventory.add_item(pickup.item_data); self.ui.show_notification(f"Подобрано: {pickup.item_data.name}")

                # Атаки игрока
                for attack in self.attack_sprites:
                    hits = pygame.sprite.spritecollide(attack, self.enemies, False)
                    for target in hits:
                        if hasattr(target, 'take_damage'):
                            dead = target.take_damage(attack.damage); self.create_damage_text(target.rect.midtop, attack.damage, 'damage')
                            if dead: self.create_death_particles(target.rect.center, 'orange')
                            else: self.create_hit_particles(target.rect.center)
                        attack.kill()
                
                # Обновление NPC
                for s in self.all_sprites:
                    if isinstance(s, ForgottenNPC): s.update(dt)

            # --- ОТРИСОВКА (DRAW) ---
            if self.game_state == 'main_menu': self.main_menu.draw()
            elif self.game_state == 'settings': self.settings_menu.draw()
            elif self.game_state == 'load_slot_menu': self.slot_menu.draw()
            elif self.game_state == 'save_slot_menu': self.slot_menu.draw()
            elif self.game_state == 'bonfire_menu': 
                self.bonfire_menu.draw()
                self.ui.display_notifications() # Уведомления поверх меню
            elif self.game_state == 'skill_menu': self.skill_menu.draw()
            elif self.game_state == 'shop' and self.shop_menu: 
                self.shop_menu.draw()
                self.ui.display_notifications()
            elif self.game_state == 'victory': self.ui.display_victory()
            elif self.game_state == 'game_over': self.ui.display_game_over()
            else:
                # Отрисовка игрового мира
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
                    # Оверлей выбора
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