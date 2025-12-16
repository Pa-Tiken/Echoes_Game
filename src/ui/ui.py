# src/ui/ui.py
import pygame
from src.core.settings import *
from src.world.maps import LEVELS 

class UI:
    def __init__(self, surface):
        self.display_surface = surface
        self.font = pygame.font.Font(UI_FONT, UI_FONT_SIZE)
        self.small_font = pygame.font.Font(UI_FONT, 18)
        self.large_font = pygame.font.Font(UI_FONT, 50)
        self.dialogue_font = pygame.font.Font(UI_FONT, 24) 

        self.candle_full = self.create_icon(32, UI_CANDLE_FULL)
        self.candle_dim = self.create_icon(32, UI_CANDLE_DIM, dim=True)
        self.candle_empty = self.create_icon(32, UI_CANDLE_EMPTY, outline_only=True)
        self.will_full = self.create_orb(16, UI_WILL_FULL)
        self.will_empty = self.create_orb(16, UI_WILL_EMPTY, outline=True)

        self.notification_text = None
        self.notification_timer = 0
        self.notification_duration = 2000

    def create_icon(self, size, color, dim=False, outline_only=False):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        rect = pygame.Rect(0, 0, size, size)
        if outline_only: pygame.draw.rect(surf, color, rect, 2)
        else:
            pygame.draw.rect(surf, color, rect)
            pygame.draw.rect(surf, 'white', rect, 1)
            if dim: pygame.draw.rect(surf, 'black', (size//3, size//3, size//3, size//3))
        return surf

    def create_orb(self, size, color, outline=False):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        if outline: pygame.draw.circle(surf, color, (size//2, size//2), size//2, 1)
        else: pygame.draw.circle(surf, color, (size//2, size//2), size//2)
        return surf

    def show_notification(self, text):
        self.notification_text = text
        self.notification_timer = pygame.time.get_ticks() + self.notification_duration

    def draw_panel(self, rect, title=None):
        pygame.draw.rect(self.display_surface, UI_SLOT_BG, rect)
        pygame.draw.rect(self.display_surface, UI_BORDER_COLOR, rect, 2)
        if title:
            title_surf = self.small_font.render(title, True, UI_SELECTION_COLOR)
            title_bg_rect = pygame.Rect(rect.x + 10, rect.y - 10, title_surf.get_width() + 10, 20)
            pygame.draw.rect(self.display_surface, UI_BG_COLOR, title_bg_rect)
            self.display_surface.blit(title_surf, (title_bg_rect.x + 5, title_bg_rect.y + 2))

    def display_notifications(self):
        if self.notification_text and pygame.time.get_ticks() < self.notification_timer:
            text_surf = self.font.render(self.notification_text, True, 'gold')
            rect = text_surf.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT - 100))
            bg_rect = rect.inflate(20, 10)
            pygame.draw.rect(self.display_surface, 'black', bg_rect)
            pygame.draw.rect(self.display_surface, 'white', bg_rect, 1)
            self.display_surface.blit(text_surf, rect)

    def display(self, player):
        # HP
        for i in range(player.candle_amount):
            x, y = 30 + i * 40, 30
            if player.current_hp >= (i+1)*2: self.display_surface.blit(self.candle_full, (x, y))
            elif player.current_hp == (i+1)*2-1: self.display_surface.blit(self.candle_dim, (x, y))
            else: self.display_surface.blit(self.candle_empty, (x, y))
        # Will
        for i in range(player.will_max_charges):
            x, y = 30 + i * 20, 70
            if i < player.will_charges: self.display_surface.blit(self.will_full, (x, y))
            else: self.display_surface.blit(self.will_empty, (x, y))

        # XP Bar
        pm = player.game_ref.progression_manager
        bar_w, bar_h, x, y = 200, 8, 30, 95
        pygame.draw.rect(self.display_surface, '#333333', (x, y, bar_w, bar_h))
        if pm and player.current_level < MAX_PLAYER_LEVEL:
            needed = pm.get_souls_needed()
            if needed > 0:
                ratio = player.xp_current / needed
                fill_w = int(bar_w * ratio)
                pygame.draw.rect(self.display_surface, UI_XP_COLOR, (x, y, fill_w, bar_h))
            lvl_txt = self.small_font.render(f"Ур. {player.current_level}", True, 'white')
            self.display_surface.blit(lvl_txt, (x + bar_w + 10, y - 5))
        else:
            pygame.draw.rect(self.display_surface, UI_XP_COLOR, (x, y, bar_w, bar_h))
            self.display_surface.blit(self.small_font.render("МАКС УРОВЕНЬ", True, UI_SELECTION_COLOR), (x + bar_w + 10, y - 5))

        # Монеты
        c_surf = self.small_font.render(f"{player.coins} Монет", True, 'white')
        self.display_surface.blit(c_surf, (SCREEN_WIDTH - c_surf.get_width() - 30, 30))
        
        self.display_notifications()

    def display_inventory(self, player, level_name):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(UI_INVENTORY_BG_COLOR); overlay.set_alpha(240)
        self.display_surface.blit(overlay, (0, 0))
        
        self.display_surface.blit(self.large_font.render("ИНВЕНТАРЬ", True, 'white'), (50, 40))
        
        # Статистика
        stats_x, stats_y = 50, 120
        pm = player.game_ref.progression_manager
        needed = pm.get_souls_needed() if player.current_level < MAX_PLAYER_LEVEL else "---"
        stats = [
            f"Локация: {level_name.replace('_', ' ').title()}",
            f"Уровень: {player.current_level}",
            f"Опыт: {player.xp_current} / {needed}",
            f"Очки навыков: {player.skill_points}",
            f"Монеты: {player.coins}", "",
            f"Свечи (HP): {player.hp_level}/{MAX_STAT_LEVEL}",
            f"Боевые навыки (DMG): {player.damage_level}/{MAX_STAT_LEVEL}",
            f"Воля: {player.will_max_charges} (Ур. {player.will_max_charges - 3})"
        ]
        for line in stats:
            self.display_surface.blit(self.font.render(line, True, UI_TEXT_COLOR), (stats_x, stats_y))
            stats_y += 35

        # Артефакты
        grid_x, grid_y = 500, 120
        self.display_surface.blit(self.font.render("АРТЕФАКТЫ", True, UI_SELECTION_COLOR), (grid_x, grid_y - 40))
        for i in range(INVENTORY_SLOTS):
            row, col = i // 3, i % 3
            x = grid_x + col * (UI_ITEM_BOX_SIZE + UI_PADDING)
            y = grid_y + row * (UI_ITEM_BOX_SIZE + UI_PADDING)
            rect = pygame.Rect(x, y, UI_ITEM_BOX_SIZE, UI_ITEM_BOX_SIZE)
            pygame.draw.rect(self.display_surface, UI_SLOT_BG, rect)
            pygame.draw.rect(self.display_surface, UI_BORDER_COLOR, rect, 2)
            
            item = player.inventory.slots[i]
            if item:
                pygame.draw.rect(self.display_surface, '#4B0082', rect.inflate(-6, -6))
                short = item.name[:6] + "." if len(item.name) > 6 else item.name
                self.display_surface.blit(self.small_font.render(short, True, 'white'), (x + 5, y + 20))

        # --- [ИСПРАВЛЕНИЕ] Отрисовка КАРТЫ ---
        map_rect = pygame.Rect(SCREEN_WIDTH - 350, 120, 300, 200)
        self.draw_panel(map_rect, "КАРТА")
        
        # Проверяем наличие карты в items или в слотах
        has_map = any("Карта" in (i.name if i else "") for i in player.inventory.items + [x for x in player.inventory.slots if x])
        
        if has_map:
            layout = LEVELS.get(level_name)
            if layout:
                scale = 4 # Чуть крупнее
                # Центрируем карту в окне
                w_map_px = len(layout[0]) * scale
                h_map_px = len(layout) * scale
                off_x = map_rect.centerx - w_map_px // 2
                off_y = map_rect.centery - h_map_px // 2
                
                for r, row in enumerate(layout):
                    for c, col in enumerate(row):
                        if col == 'X': 
                            # Цвет стен сделал светлее (#777777), чтобы видно на темном фоне
                            pygame.draw.rect(self.display_surface, '#777777', (off_x + c*scale, off_y + r*scale, scale, scale))
                
                # Позиция игрока (красная точка)
                px = (player.rect.centerx // TILE_SIZE) * scale
                py = (player.rect.centery // TILE_SIZE) * scale
                pygame.draw.circle(self.display_surface, 'red', (off_x + px, off_y + py), 4)
            else:
                t = self.small_font.render("НЕТ ДАННЫХ", True, 'red')
                self.display_surface.blit(t, t.get_rect(center=map_rect.center))
        else:
            t = self.small_font.render("КАРТА НЕ НАЙДЕНА", True, 'gray')
            self.display_surface.blit(t, t.get_rect(center=map_rect.center))

        # Расходники
        cons_y = map_rect.bottom + 40
        self.display_surface.blit(self.font.render("РЮКЗАК", True, UI_SELECTION_COLOR), (map_rect.x, cons_y))
        cons_y += 40
        if not player.inventory.items:
            self.display_surface.blit(self.small_font.render("(Пусто)", True, 'gray'), (map_rect.x, cons_y))
        else:
            for item in player.inventory.items:
                self.display_surface.blit(self.small_font.render(f"- {item.name}", True, 'white'), (map_rect.x, cons_y))
                cons_y += 25

    def display_dialogue_box(self, name, text):
        rect = pygame.Rect(50, SCREEN_HEIGHT - 180, SCREEN_WIDTH - 100, 150)
        self.draw_panel(rect, name)
        t_surf = self.dialogue_font.render(text, True, UI_TEXT_COLOR)
        self.display_surface.blit(t_surf, (rect.x + 30, rect.y + 40))

    def show_boss_health(self, boss):
        if boss and boss.is_alive:
            bar_w, bar_h, x, y = 700, 15, (SCREEN_WIDTH-700)//2, SCREEN_HEIGHT-50
            pygame.draw.rect(self.display_surface, '#111111', (x, y, bar_w, bar_h))
            pygame.draw.rect(self.display_surface, 'red', (x, y, int(bar_w*(boss.hp/boss.max_hp)), bar_h))

    def display_victory(self):
        self.display_surface.fill('white')
        t = self.large_font.render("ПОБЕДА", True, 'gold')
        self.display_surface.blit(t, t.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2)))

    def display_game_over(self):
        self.display_surface.fill('black')
        t = self.large_font.render("ВЫ ЗАБЫТЫ", True, 'red')
        self.display_surface.blit(t, t.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2)))