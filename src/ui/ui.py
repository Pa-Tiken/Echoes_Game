# src/ui.py
import pygame
from src.core.settings import *

class UI:
    def __init__(self, surface):
        self.display_surface = surface
        self.font = pygame.font.Font(UI_FONT, UI_FONT_SIZE)
        self.small_font = pygame.font.Font(UI_FONT, 18)
        self.large_font = pygame.font.Font(UI_FONT, 60)
        self.dialogue_font = pygame.font.Font(UI_FONT, 28) # Шрифт покрупнее для текста

        # Графика свечей и воли (как раньше)
        self.candle_full = pygame.Surface((32, 32)); self.candle_full.fill(UI_CANDLE_FULL)
        self.candle_dim = pygame.Surface((32, 32)); self.candle_dim.fill(UI_CANDLE_DIM)
        pygame.draw.rect(self.candle_dim, 'black', (12, 12, 8, 8)) 
        self.candle_empty = pygame.Surface((32, 32)); self.candle_empty.fill(UI_CANDLE_EMPTY)
        
        self.will_full = pygame.Surface((16, 16)); self.will_full.fill(UI_WILL_FULL)
        self.will_empty = pygame.Surface((16, 16)); self.will_empty.fill(UI_WILL_EMPTY)

    # --- НОВЫЙ МЕТОД: ОТРИСОВКА ДИАЛОГА ---
    def display_dialogue_box(self, name, text):
        # 1. Рамка снизу экрана
        rect_height = UI_DIALOGUE_HEIGHT
        rect_y = SCREEN_HEIGHT - rect_height - 20
        rect = pygame.Rect(50, rect_y, SCREEN_WIDTH - 100, rect_height)
        
        # Фон (полупрозрачный)
        s = pygame.Surface((rect.width, rect.height))
        s.set_alpha(220)
        s.fill(UI_DIALOGUE_BG_COLOR)
        self.display_surface.blit(s, rect.topleft)
        
        # Обводка
        pygame.draw.rect(self.display_surface, UI_DIALOGUE_BORDER_COLOR, rect, 3)
        
        # 2. Имя персонажа (над рамкой)
        name_surf = self.font.render(name, True, UI_SELECTION_COLOR)
        name_bg = name_surf.get_rect(bottomleft=(rect.left, rect.top - 5))
        pygame.draw.rect(self.display_surface, UI_DIALOGUE_BG_COLOR, name_bg.inflate(10, 5))
        self.display_surface.blit(name_surf, name_bg)
        
        # 3. Текст диалога (с переносом строк пока не заморачиваемся, считаем что влазит)
        text_surf = self.dialogue_font.render(text, True, UI_TEXT_COLOR)
        self.display_surface.blit(text_surf, (rect.left + 20, rect.top + 20))
        
        # 4. Подсказка "Нажмите пробел"
        hint_surf = self.small_font.render("Пробел ->", True, 'gray')
        self.display_surface.blit(hint_surf, (rect.right - 80, rect.bottom - 30))

    def display(self, player):
        # Свечи
        for i in range(player.candle_amount):
            x, y = 20 + i * 40, 20
            hits_full = (i + 1) * 2
            hits_dim = (i + 1) * 2 - 1
            if player.current_hp >= hits_full: self.display_surface.blit(self.candle_full, (x, y))
            elif player.current_hp == hits_dim: self.display_surface.blit(self.candle_dim, (x, y))
            else: self.display_surface.blit(self.candle_empty, (x, y))
                
        # Воля
        for i in range(player.will_max_charges):
            x, y = 20 + i * 20, 60
            if i < player.will_charges: self.display_surface.blit(self.will_full, (x, y))
            else: self.display_surface.blit(self.will_empty, (x, y))

        # Ресурсы
        souls_surf = self.small_font.render(f"Souls: {player.souls}", True, UI_TEXT_COLOR)
        self.display_surface.blit(souls_surf, (SCREEN_WIDTH - 150, 20))
        coins_surf = self.small_font.render(f"Coins: {player.coins}", True, UI_TEXT_COLOR)
        self.display_surface.blit(coins_surf, (SCREEN_WIDTH - 150, 50))

        # Дебафы
        y_offset = 100
        for debuff in player.debuff_manager.active_debuffs.values():
            debuff_surf = self.small_font.render(f"{debuff.name}: {int(debuff.duration)}s", True, 'red')
            self.display_surface.blit(debuff_surf, (20, y_offset))
            y_offset += 25

    def display_inventory(self, player):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('black'); overlay.set_alpha(200)
        self.display_surface.blit(overlay, (0,0))
        
        t = self.font.render("ИНВЕНТАРЬ", True, UI_TEXT_COLOR)
        self.display_surface.blit(t, (SCREEN_WIDTH//2 - t.get_width()//2, 50))
        
        y = 100
        for item in player.inventory.items:
            s = self.small_font.render(f"- {item.name}: {item.description}", True, 'white')
            self.display_surface.blit(s, (100, y)); y += 30
        
        y += 20; self.display_surface.blit(self.font.render("АРТЕФАКТЫ:", True, 'gold'), (100, y)); y += 40
        for i, slot in enumerate(player.inventory.slots):
            txt = f"{slot.name} ({slot.description})" if slot else "Пусто"
            self.display_surface.blit(self.small_font.render(f"Слот {i+1}: {txt}", True, 'white'), (120, y)); y += 30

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

        # Добавьте этот метод в класс UI
    def display_victory(self):
        # Затемнение
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('white') # Белая вспышка или светлый фон
        overlay.set_alpha(200)
        self.display_surface.blit(overlay, (0,0))
        
        # Текст
        t1 = self.large_font.render("DEMO COMPLETED", True, 'gold')
        t2 = self.font.render("Спасибо за игру!", True, 'black')
        t3 = self.small_font.render("Нажмите ESC для выхода в меню", True, '#333333')
        
        # Центрируем
        r1 = t1.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
        r2 = t2.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 20))
        r3 = t3.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 60))
        
        self.display_surface.blit(t1, r1)
        self.display_surface.blit(t2, r2)
        self.display_surface.blit(t3, r3)