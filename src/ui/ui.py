# src/ui/ui.py
import pygame
from src.core.settings import *
from src.world.maps import LEVELS 

class UI:
    def __init__(self, surface):
        self.display_surface = surface
        self.font = pygame.font.Font(UI_FONT, UI_FONT_SIZE)
        self.small_font = pygame.font.Font(UI_FONT, 18)
        self.large_font = pygame.font.Font(UI_FONT, 60)
        self.dialogue_font = pygame.font.Font(UI_FONT, 28) 

        self.candle_full = pygame.Surface((32, 32)); self.candle_full.fill(UI_CANDLE_FULL)
        self.candle_dim = pygame.Surface((32, 32)); self.candle_dim.fill(UI_CANDLE_DIM); pygame.draw.rect(self.candle_dim, 'black', (12, 12, 8, 8)) 
        self.candle_empty = pygame.Surface((32, 32)); self.candle_empty.fill(UI_CANDLE_EMPTY)
        self.will_full = pygame.Surface((16, 16)); self.will_full.fill(UI_WILL_FULL)
        self.will_empty = pygame.Surface((16, 16)); self.will_empty.fill(UI_WILL_EMPTY)

        self.notification_text = None
        self.notification_timer = 0
        self.notification_duration = 2000 

    def show_notification(self, text):
        self.notification_text = text
        self.notification_timer = pygame.time.get_ticks() + self.notification_duration

    def display_dialogue_box(self, name, text):
        rect_height = UI_DIALOGUE_HEIGHT
        rect_y = SCREEN_HEIGHT - rect_height - 20
        rect = pygame.Rect(50, rect_y, SCREEN_WIDTH - 100, rect_height)
        s = pygame.Surface((rect.width, rect.height)); s.set_alpha(220); s.fill(UI_DIALOGUE_BG_COLOR)
        self.display_surface.blit(s, rect.topleft)
        pygame.draw.rect(self.display_surface, UI_DIALOGUE_BORDER_COLOR, rect, 3)
        name_surf = self.font.render(name, True, UI_SELECTION_COLOR)
        name_bg = name_surf.get_rect(bottomleft=(rect.left, rect.top - 5)); pygame.draw.rect(self.display_surface, UI_DIALOGUE_BG_COLOR, name_bg.inflate(10, 5))
        self.display_surface.blit(name_surf, name_bg)
        text_surf = self.dialogue_font.render(text, True, UI_TEXT_COLOR); self.display_surface.blit(text_surf, (rect.left + 20, rect.top + 20))
        hint_surf = self.small_font.render("Пробел ->", True, 'gray'); self.display_surface.blit(hint_surf, (rect.right - 80, rect.bottom - 30))

    def display(self, player):
        for i in range(player.candle_amount):
            x, y = 20 + i * 40, 20; hits_full = (i + 1) * 2; hits_dim = (i + 1) * 2 - 1
            if player.current_hp >= hits_full: self.display_surface.blit(self.candle_full, (x, y))
            elif player.current_hp == hits_dim: self.display_surface.blit(self.candle_dim, (x, y))
            else: self.display_surface.blit(self.candle_empty, (x, y))
        for i in range(player.will_max_charges):
            x, y = 20 + i * 20, 60
            if i < player.will_charges: self.display_surface.blit(self.will_full, (x, y))
            else: self.display_surface.blit(self.will_empty, (x, y))
        if hasattr(player, 'current_weapon'):
            w_name = player.current_weapon.get_display_name()
            w_surf = self.small_font.render(f"Оружие: {w_name}", True, 'white'); self.display_surface.blit(w_surf, (20, 90))
            w_hint = pygame.font.Font(None, 16).render("[E] Сменить", True, 'gray'); self.display_surface.blit(w_hint, (20, 110))
        souls_surf = self.small_font.render(f"Souls: {player.souls}", True, UI_TEXT_COLOR); self.display_surface.blit(souls_surf, (SCREEN_WIDTH - 150, 20))
        coins_surf = self.small_font.render(f"Coins: {player.coins}", True, UI_TEXT_COLOR); self.display_surface.blit(coins_surf, (SCREEN_WIDTH - 150, 50))
        y_offset = 150 
        for debuff in player.debuff_manager.active_debuffs.values():
            debuff_surf = self.small_font.render(f"{debuff.name}", True, 'red'); self.display_surface.blit(debuff_surf, (20, y_offset)); y_offset += 25
        if self.notification_text and pygame.time.get_ticks() < self.notification_timer:
            text_surf = self.font.render(self.notification_text, True, 'gold')
            text_rect = text_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
            bg_rect = text_rect.inflate(20, 10); bg_surf = pygame.Surface((bg_rect.width, bg_rect.height)); bg_surf.fill('black'); bg_surf.set_alpha(180)
            self.display_surface.blit(bg_surf, bg_rect); self.display_surface.blit(text_surf, text_rect)

    def display_inventory(self, player, current_level_name="hall_hub"):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('black')
        # [ИСПРАВЛЕНИЕ] Делаем фон непрозрачным (255), чтобы не было каши
        overlay.set_alpha(255) 
        self.display_surface.blit(overlay, (0,0))
        
        title = self.large_font.render("ИНВЕНТАРЬ", True, UI_SELECTION_COLOR); title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 60))
        self.display_surface.blit(title, title_rect)

        stats_x = 80; stats_y = 150
        self.display_surface.blit(self.font.render("СТАТИСТИКА", True, 'white'), (stats_x, stats_y - 40))
        weapon_dmg = player.current_weapon.base_damage_mult if hasattr(player, 'current_weapon') else 1.0; final_dmg = player.base_damage * weapon_dmg
        stats = [
            f"Уровень Урона: {player.damage_level}", f"Базовый Урон: {player.base_damage:.1f}",
            f"Текущее Оружие: {player.current_weapon.name}", f"Итоговый Урон: {final_dmg:.1f}",
            f"Уровень HP: {player.hp_level}", f"Макс. Свечей: {player.candle_amount}",
            f"Души: {player.souls}", f"Медяки: {player.coins}"
        ]
        for i, text in enumerate(stats):
            s = self.small_font.render(text, True, 'lightgray'); self.display_surface.blit(s, (stats_x, stats_y + i * 30))

        grid_start_x = SCREEN_WIDTH // 2 - (3 * UI_ITEM_BOX_SIZE + 2 * UI_PADDING) // 2
        grid_start_y = 180
        self.display_surface.blit(self.font.render("АРТЕФАКТЫ", True, 'gold'), (grid_start_x, grid_start_y - 40))
        for i in range(9): 
            row = i // 3; col = i % 3; x = grid_start_x + col * (UI_ITEM_BOX_SIZE + UI_PADDING); y = grid_start_y + row * (UI_ITEM_BOX_SIZE + UI_PADDING)
            rect = pygame.Rect(x, y, UI_ITEM_BOX_SIZE, UI_ITEM_BOX_SIZE)
            pygame.draw.rect(self.display_surface, UI_SLOT_BG, rect); pygame.draw.rect(self.display_surface, UI_BORDER_COLOR, rect, 2)
            item = player.inventory.slots[i]
            if item:
                pygame.draw.rect(self.display_surface, 'purple', rect.inflate(-10, -10))
                name_surf = self.small_font.render(item.name[:9], True, 'white'); self.display_surface.blit(name_surf, (rect.x + 5, rect.y + 5))

        list_x = grid_start_x + 3 * (UI_ITEM_BOX_SIZE + UI_PADDING) + 50
        list_y = 180
        
        # [GDD] ПУТЕВОДНАЯ ЗВЕЗДА (КАРТА)
        has_map = False
        for item in player.inventory.items + [x for x in player.inventory.slots if x]:
            if item and "Карта" in item.name:
                has_map = True
                break
        
        self.display_surface.blit(self.font.render("ПУТЕВОДНАЯ ЗВЕЗДА", True, 'cyan'), (list_x, list_y - 40))
        
        if has_map:
            level_layout = LEVELS.get(current_level_name)
            if level_layout:
                cell_size = 4
                map_surf = pygame.Surface((len(level_layout[0]) * cell_size, len(level_layout) * cell_size))
                map_surf.fill('black')
                for r, row in enumerate(level_layout):
                    for c, col in enumerate(row):
                        if col == 'X': pygame.draw.rect(map_surf, '#444444', (c * cell_size, r * cell_size, cell_size, cell_size))
                px = player.rect.centerx / TILE_SIZE * cell_size
                py = player.rect.centery / TILE_SIZE * cell_size
                pygame.draw.circle(map_surf, 'red', (px, py), 3)
                pygame.draw.rect(map_surf, 'white', map_surf.get_rect(), 1)
                self.display_surface.blit(map_surf, (list_x, list_y))
                self.display_surface.blit(self.small_font.render(f"Локация: {current_level_name}", True, 'gold'), (list_x, list_y + map_surf.get_height() + 10))
            else:
                self.display_surface.blit(self.small_font.render("Нет данных карты", True, 'red'), (list_x, list_y))
        else:
            self.display_surface.blit(self.small_font.render("Карта не куплена", True, 'gray'), (list_x, list_y))
        
        hint = self.small_font.render("TAB - Закрыть | R - Хил (Только в игре)", True, 'gray')
        self.display_surface.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 50))

    def show_boss_health(self, boss):
        if boss and boss.is_alive:
            bar_w, bar_h = 600, 20
            x, y = (SCREEN_WIDTH - bar_w)//2, SCREEN_HEIGHT - 50
            pygame.draw.rect(self.display_surface, '#111111', (x, y, bar_w, bar_h))
            curr_w = bar_w * (boss.hp / boss.max_hp)
            color = 'red' if boss.phase == 2 else '#800080'
            pygame.draw.rect(self.display_surface, color, (x, y, curr_w, bar_h))
            pygame.draw.rect(self.display_surface, UI_BORDER_COLOR, (x, y, bar_w, bar_h), 3)
            name_s = self.small_font.render(boss.name, True, UI_TEXT_COLOR)
            self.display_surface.blit(name_s, (x + bar_w//2 - name_s.get_width()//2, y - 25))

    def display_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('black'); overlay.set_alpha(180)
        self.display_surface.blit(overlay, (0,0))
        t = self.large_font.render("ЗАБВЕНИЕ", True, 'red')
        self.display_surface.blit(t, (SCREEN_WIDTH//2 - t.get_width()//2, SCREEN_HEIGHT//2 - 50))
        h = self.font.render("Нажмите R для возрождения", True, 'white')
        self.display_surface.blit(h, (SCREEN_WIDTH//2 - h.get_width()//2, SCREEN_HEIGHT//2 + 20))

    def display_victory(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('white') 
        overlay.set_alpha(200)
        self.display_surface.blit(overlay, (0,0))
        t1 = self.large_font.render("DEMO COMPLETED", True, 'gold')
        t2 = self.font.render("Спасибо за игру!", True, 'black')
        t3 = self.small_font.render("Нажмите ESC для выхода в меню", True, '#333333')
        r1 = t1.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
        r2 = t2.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20))
        r3 = t3.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 60))
        self.display_surface.blit(t1, r1); self.display_surface.blit(t2, r2); self.display_surface.blit(t3, r3)