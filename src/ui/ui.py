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

        # --- Графика HUD (Процедурная) ---
        self.candle_full = self.create_icon(32, UI_CANDLE_FULL)
        self.candle_dim = self.create_icon(32, UI_CANDLE_DIM, dim=True)
        self.candle_empty = self.create_icon(32, UI_CANDLE_EMPTY, outline_only=True)
        
        self.will_full = self.create_orb(16, UI_WILL_FULL)
        self.will_empty = self.create_orb(16, UI_WILL_EMPTY, outline=True)

        # Система уведомлений
        self.notification_text = None
        self.notification_timer = 0
        self.notification_duration = 2000

    def create_icon(self, size, color, dim=False, outline_only=False):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        rect = pygame.Rect(0, 0, size, size)
        
        if outline_only:
            pygame.draw.rect(surf, color, rect, 2)
        else:
            pygame.draw.rect(surf, color, rect)
            pygame.draw.rect(surf, 'white', rect, 1) # Блик
            if dim:
                pygame.draw.rect(surf, 'black', (size//3, size//3, size//3, size//3))
        return surf

    def create_orb(self, size, color, outline=False):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        if outline:
            pygame.draw.circle(surf, color, (size//2, size//2), size//2, 1)
        else:
            pygame.draw.circle(surf, color, (size//2, size//2), size//2)
        return surf

    def show_notification(self, text):
        self.notification_text = text
        self.notification_timer = pygame.time.get_ticks() + self.notification_duration

    def draw_panel(self, rect, title=None):
        """Рисует стильную панель с рамкой и заголовком"""
        # Фон
        pygame.draw.rect(self.display_surface, UI_SLOT_BG, rect)
        # Рамка
        pygame.draw.rect(self.display_surface, UI_BORDER_COLOR, rect, 2)
        
        if title:
            # Заголовок на плашке
            title_surf = self.small_font.render(title, True, UI_SELECTION_COLOR)
            title_bg_rect = pygame.Rect(rect.x + 10, rect.y - 10, title_surf.get_width() + 10, 20)
            pygame.draw.rect(self.display_surface, UI_BG_COLOR, title_bg_rect)
            pygame.draw.rect(self.display_surface, UI_BORDER_COLOR, title_bg_rect, 1)
            self.display_surface.blit(title_surf, (title_bg_rect.x + 5, title_bg_rect.y + 2))

    def display(self, player):
        # --- HUD: Свечи (HP) ---
        for i in range(player.candle_amount):
            x, y = 30 + i * 40, 30
            hits_full = (i + 1) * 2
            hits_dim = (i + 1) * 2 - 1
            
            if player.current_hp >= hits_full: self.display_surface.blit(self.candle_full, (x, y))
            elif player.current_hp == hits_dim: self.display_surface.blit(self.candle_dim, (x, y))
            else: self.display_surface.blit(self.candle_empty, (x, y))
                
        # --- HUD: Воля (Мана) ---
        for i in range(player.will_max_charges):
            x, y = 30 + i * 20, 70
            if i < player.will_charges: self.display_surface.blit(self.will_full, (x, y))
            else: self.display_surface.blit(self.will_empty, (x, y))

        # --- HUD: Оружие и Дебаффы ---
        if hasattr(player, 'current_weapon'):
            w_name = player.current_weapon.get_display_name()
            w_surf = self.small_font.render(f"{w_name}", True, 'white')
            # Рисуем подложку для оружия
            bg_rect = pygame.Rect(20, 100, 200, 30)
            pygame.draw.rect(self.display_surface, (0,0,0,100), bg_rect) # Полупрозрачный фон
            self.display_surface.blit(w_surf, (30, 105))

        # Ресурсы (Справа сверху)
        souls_text = f"{player.souls} Душ"
        coins_text = f"{player.coins} Монет"
        
        s_surf = self.small_font.render(souls_text, True, UI_SELECTION_COLOR)
        c_surf = self.small_font.render(coins_text, True, 'white')
        
        self.display_surface.blit(s_surf, (SCREEN_WIDTH - s_surf.get_width() - 30, 30))
        self.display_surface.blit(c_surf, (SCREEN_WIDTH - c_surf.get_width() - 30, 60))

        # Дебаффы
        y_offset = 150 
        for debuff in player.debuff_manager.active_debuffs.values():
            debuff_surf = self.small_font.render(f"[ {debuff.name} ]", True, 'red')
            self.display_surface.blit(debuff_surf, (30, y_offset))
            y_offset += 25

        # Уведомления
        if self.notification_text and pygame.time.get_ticks() < self.notification_timer:
            text_surf = self.font.render(self.notification_text, True, 'gold')
            text_rect = text_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100))
            bg_rect = text_rect.inflate(40, 20)
            
            s = pygame.Surface((bg_rect.width, bg_rect.height))
            s.set_alpha(200); s.fill('black')
            self.display_surface.blit(s, bg_rect)
            pygame.draw.rect(self.display_surface, 'gold', bg_rect, 1)
            self.display_surface.blit(text_surf, text_rect)

    def display_inventory(self, player, current_level_name="hall_hub"):
        # Темный фон
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(UI_INVENTORY_BG_COLOR) 
        self.display_surface.blit(overlay, (0,0))
        
        # Заголовок
        title = self.large_font.render("МЕНЮ", True, 'white')
        pygame.draw.line(self.display_surface, UI_SELECTION_COLOR, (SCREEN_WIDTH//2 - 100, 80), (SCREEN_WIDTH//2 + 100, 80), 2)
        self.display_surface.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 50)))

        # --- ЛЕВАЯ КОЛОНКА: СТАТИСТИКА ---
        stats_rect = pygame.Rect(50, 120, 300, 400)
        self.draw_panel(stats_rect, "СТАТИСТИКА")
        
        weapon_dmg = player.current_weapon.base_damage_mult if hasattr(player, 'current_weapon') else 1.0
        final_dmg = player.base_damage * weapon_dmg
        
        stats = [
            ("HP Уровень", player.hp_level),
            ("DMG Уровень", player.damage_level),
            ("---", ""),
            ("Макс. HP", player.max_hp),
            ("Урон", f"{final_dmg:.1f}"),
            ("Свечи", player.candle_amount),
            ("---", ""),
            ("Души", player.souls),
            ("Монеты", player.coins)
        ]
        
        for i, (label, value) in enumerate(stats):
            y = stats_rect.y + 40 + i * 30
            if label == "---":
                pygame.draw.line(self.display_surface, '#555555', (stats_rect.x + 20, y + 10), (stats_rect.right - 20, y + 10))
                continue
            
            l_surf = self.small_font.render(label, True, 'lightgray')
            v_surf = self.small_font.render(str(value), True, 'white')
            
            self.display_surface.blit(l_surf, (stats_rect.x + 20, y))
            self.display_surface.blit(v_surf, (stats_rect.right - 20 - v_surf.get_width(), y))

        # --- ЦЕНТР: ИНВЕНТАРЬ (Сетка) ---
        center_x = SCREEN_WIDTH // 2
        grid_width = 3 * UI_ITEM_BOX_SIZE + 2 * UI_PADDING
        artifacts_rect = pygame.Rect(center_x - grid_width // 2 - 20, 120, grid_width + 40, 400)
        
        # [ИЗМЕНЕНИЕ] Переименовано с "АРТЕФАКТЫ" на "ИНВЕНТАРЬ"
        self.draw_panel(artifacts_rect, "ИНВЕНТАРЬ")

        start_x = artifacts_rect.x + 20
        start_y = artifacts_rect.y + 40

        for i in range(9): 
            row = i // 3
            col = i % 3
            x = start_x + col * (UI_ITEM_BOX_SIZE + UI_PADDING)
            y = start_y + row * (UI_ITEM_BOX_SIZE + UI_PADDING)
            
            box_rect = pygame.Rect(x, y, UI_ITEM_BOX_SIZE, UI_ITEM_BOX_SIZE)
            pygame.draw.rect(self.display_surface, '#222222', box_rect)
            pygame.draw.rect(self.display_surface, '#444444', box_rect, 1)
            
            item = player.inventory.slots[i]
            if item:
                # Рисуем "иконку" предмета
                pygame.draw.rect(self.display_surface, 'purple', box_rect.inflate(-10, -10))
                # Обрезаем имя для отображения
                name = item.name[:6]
                name_surf = self.small_font.render(name, True, 'white')
                self.display_surface.blit(name_surf, (x + 5, y + 5))

        # --- ПРАВАЯ КОЛОНКА: КАРТА И ПРЕДМЕТЫ ---
        right_rect = pygame.Rect(SCREEN_WIDTH - 350, 120, 300, 400)
        self.draw_panel(right_rect, "КАРТА И ВЕЩИ")
        
        # 1. Карта
        map_area_rect = pygame.Rect(right_rect.x + 20, right_rect.y + 40, 260, 180)
        pygame.draw.rect(self.display_surface, 'black', map_area_rect)
        pygame.draw.rect(self.display_surface, '#333333', map_area_rect, 1)
        
        has_map = any("Карта" in (i.name if i else "") for i in player.inventory.items + [x for x in player.inventory.slots if x])
        
        if has_map:
            level_layout = LEVELS.get(current_level_name)
            if level_layout:
                scale = 3
                map_w = len(level_layout[0]) * scale
                map_h = len(level_layout) * scale
                off_x = map_area_rect.centerx - map_w // 2
                off_y = map_area_rect.centery - map_h // 2
                
                for r, row in enumerate(level_layout):
                    for c, col in enumerate(row):
                        if col == 'X':
                            pygame.draw.rect(self.display_surface, '#555555', (off_x + c*scale, off_y + r*scale, scale, scale))
                
                px = (player.rect.centerx / TILE_SIZE) * scale
                py = (player.rect.centery / TILE_SIZE) * scale
                pygame.draw.circle(self.display_surface, 'red', (off_x + px, off_y + py), 3)
                
                loc_name = self.small_font.render(current_level_name.replace('_', ' ').upper(), True, UI_SELECTION_COLOR)
                self.display_surface.blit(loc_name, (map_area_rect.x, map_area_rect.bottom + 5))
            else:
                t = self.small_font.render("НЕТ ДАННЫХ", True, 'red')
                self.display_surface.blit(t, t.get_rect(center=map_area_rect.center))
        else:
            t = self.small_font.render("КАРТА НЕ НАЙДЕНА", True, 'gray')
            self.display_surface.blit(t, t.get_rect(center=map_area_rect.center))

        # 2. Список вещей
        items_y = map_area_rect.bottom + 40
        self.display_surface.blit(self.small_font.render("РЮКЗАК:", True, 'gray'), (right_rect.x + 20, items_y))
        
        if not player.inventory.items:
            self.display_surface.blit(self.small_font.render("(Пусто)", True, '#444444'), (right_rect.x + 20, items_y + 25))
        else:
            for i, item in enumerate(player.inventory.items[:5]):
                item_text = self.small_font.render(f"- {item.name}", True, 'white')
                self.display_surface.blit(item_text, (right_rect.x + 20, items_y + 25 + i * 20))

        # Подсказка
        hint = self.small_font.render("[TAB] Закрыть   [E] Сменить оружие   [R] Лечение", True, 'gray')
        self.display_surface.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40)))

    def display_dialogue_box(self, name, text):
        rect = pygame.Rect(50, SCREEN_HEIGHT - 180, SCREEN_WIDTH - 100, 150)
        self.draw_panel(rect, name)
        
        words = text.split(' ')
        lines = []
        current_line = []
        for word in words:
            current_line.append(word)
            if len(' '.join(current_line)) > 60:
                lines.append(' '.join(current_line[:-1]))
                current_line = [word]
        lines.append(' '.join(current_line))
        
        for i, line in enumerate(lines):
            t_surf = self.dialogue_font.render(line, True, UI_TEXT_COLOR)
            self.display_surface.blit(t_surf, (rect.x + 30, rect.y + 40 + i * 30))
            
        hint = self.small_font.render("Пробел...", True, 'gray')
        self.display_surface.blit(hint, (rect.right - 100, rect.bottom - 30))

    def show_boss_health(self, boss):
        if boss and boss.is_alive:
            bar_w, bar_h = 700, 15
            x, y = (SCREEN_WIDTH - bar_w)//2, SCREEN_HEIGHT - 50
            pygame.draw.rect(self.display_surface, '#111111', (x, y, bar_w, bar_h))
            ratio = boss.hp / boss.max_hp
            fill_w = int(bar_w * ratio)
            color = '#800000' if boss.phase == 2 else '#4B0082'
            pygame.draw.rect(self.display_surface, color, (x, y, fill_w, bar_h))
            pygame.draw.rect(self.display_surface, 'white', (x, y, bar_w, bar_h), 2)
            name_s = self.font.render(boss.name.upper(), True, 'white')
            self.display_surface.blit(name_s, (x + bar_w//2 - name_s.get_width()//2, y - 30))

    def display_victory(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('white'); overlay.set_alpha(220)
        self.display_surface.blit(overlay, (0,0))
        t1 = self.large_font.render("ПОБЕДА", True, 'gold')
        t2 = self.font.render("Эхо города стихло...", True, 'black')
        self.display_surface.blit(t1, t1.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50)))
        self.display_surface.blit(t2, t2.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20)))

    def display_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('black'); overlay.set_alpha(200)
        self.display_surface.blit(overlay, (0,0))
        t1 = self.large_font.render("ВЫ ЗАБЫТЫ", True, '#8B0000')
        t2 = self.font.render("Нажмите R чтобы вспомнить", True, 'gray')
        self.display_surface.blit(t1, t1.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50)))
        self.display_surface.blit(t2, t2.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20)))