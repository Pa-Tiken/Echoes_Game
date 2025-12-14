# src/ui.py
import pygame
from src.settings import *

class UI:
    def __init__(self, surface):
        self.display_surface = surface
        self.font = pygame.font.Font(UI_FONT, UI_FONT_SIZE)
        self.small_font = pygame.font.Font(UI_FONT, 18)
        self.large_font = pygame.font.Font(UI_FONT, 60)

        # --- ГРАФИКА СВЕЧЕЙ (3 стадии) ---
        # 1. Полная (2 хита)
        self.candle_full = pygame.Surface((32, 32))
        self.candle_full.fill(UI_CANDLE_FULL)
        
        # 2. Тусклая (1 хит)
        self.candle_dim = pygame.Surface((32, 32))
        self.candle_dim.fill(UI_CANDLE_DIM)
        # Рисуем "фитиль" чтобы отличить визуально
        pygame.draw.rect(self.candle_dim, 'black', (12, 12, 8, 8)) 

        # 3. Погасшая (0 хитов)
        self.candle_empty = pygame.Surface((32, 32))
        self.candle_empty.fill(UI_CANDLE_EMPTY)
        
        # Воля
        self.will_full = pygame.Surface((16, 16))
        self.will_full.fill(UI_WILL_FULL)
        self.will_empty = pygame.Surface((16, 16))
        self.will_empty.fill(UI_WILL_EMPTY)

    def display_bar(self, current, max_amount, bg_rect, color):
        pygame.draw.rect(self.display_surface, UI_BG_COLOR, bg_rect)
        ratio = current / max_amount
        current_width = bg_rect.width * ratio
        current_rect = bg_rect.copy()
        current_rect.width = current_width
        pygame.draw.rect(self.display_surface, color, current_rect)
        pygame.draw.rect(self.display_surface, UI_BORDER_COLOR, bg_rect, 3)

    def display(self, player):
        # 1. СВЕЧИ
        # Цикл по количеству свечей (контейнеров)
        for i in range(player.candle_amount):
            x = 20 + i * 40
            y = 20
            
            # Логика:
            # i=0 (1-я свеча): отвечает за HP 1 и 2
            # i=1 (2-я свеча): отвечает за HP 3 и 4
            # i=2 (3-я свеча): отвечает за HP 5 и 6
            
            hits_needed_full = (i + 1) * 2
            hits_needed_dim = (i + 1) * 2 - 1
            
            if player.current_hp >= hits_needed_full:
                self.display_surface.blit(self.candle_full, (x, y))
            elif player.current_hp == hits_needed_dim:
                self.display_surface.blit(self.candle_dim, (x, y))
            else:
                self.display_surface.blit(self.candle_empty, (x, y))
                
        # 2. ВОЛЯ
        for i in range(player.will_max_charges):
            x = 20 + i * 20
            y = 60
            if i < player.will_charges:
                self.display_surface.blit(self.will_full, (x, y))
            else:
                self.display_surface.blit(self.will_empty, (x, y))

        # 3. Ресурсы
        souls_surf = self.small_font.render(f"Souls: {player.souls}", True, UI_TEXT_COLOR)
        souls_rect = souls_surf.get_rect(topright=(SCREEN_WIDTH - 20, 20))
        pygame.draw.rect(self.display_surface, UI_BG_COLOR, souls_rect.inflate(10, 10))
        self.display_surface.blit(souls_surf, souls_rect)

        coins_surf = self.small_font.render(f"Coins: {player.coins}", True, UI_TEXT_COLOR)
        coins_rect = coins_surf.get_rect(topright=(SCREEN_WIDTH - 20, 50))
        pygame.draw.rect(self.display_surface, UI_BG_COLOR, coins_rect.inflate(10, 10))
        self.display_surface.blit(coins_surf, coins_rect)

        # 4. Дебафы
        y_offset = 100
        active_debuffs = player.debuff_manager.active_debuffs
        for debuff_name, debuff in active_debuffs.items():
            debuff_surf = self.small_font.render(f"{debuff.name}: {int(debuff.duration)}s", True, 'red')
            self.display_surface.blit(debuff_surf, (20, y_offset))
            y_offset += 25

    def display_inventory(self, player):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('black')
        overlay.set_alpha(200)
        self.display_surface.blit(overlay, (0,0))
        
        title_surf = self.font.render("ИНВЕНТАРЬ", True, UI_TEXT_COLOR)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.display_surface.blit(title_surf, title_rect)
        
        y = 100
        for item in player.inventory.items:
            item_surf = self.small_font.render(f"- {item.name}: {item.description}", True, 'white')
            self.display_surface.blit(item_surf, (100, y))
            y += 30

        y += 20
        art_title = self.font.render("АРТЕФАКТЫ:", True, 'gold')
        self.display_surface.blit(art_title, (100, y))
        y += 40
        
        for i, slot in enumerate(player.inventory.slots):
            slot_text = "Пусто"
            if slot: slot_text = f"{slot.name} ({slot.description})"
            slot_surf = self.small_font.render(f"Слот {i+1}: {slot_text}", True, 'white')
            self.display_surface.blit(slot_surf, (120, y))
            y += 30

    def show_boss_health(self, boss):
        if boss and boss.is_alive:
            bar_width = 600
            bar_height = 20
            x = (SCREEN_WIDTH // 2) - (bar_width // 2)
            y = SCREEN_HEIGHT - 50
            
            bg_rect = pygame.Rect(x, y, bar_width, bar_height)
            pygame.draw.rect(self.display_surface, '#111111', bg_rect)
            
            ratio = boss.hp / boss.max_hp
            curr_width = bar_width * ratio
            curr_rect = pygame.Rect(x, y, curr_width, bar_height)
            
            color = 'red' if boss.phase == 2 else '#800080' 
            pygame.draw.rect(self.display_surface, color, curr_rect)
            pygame.draw.rect(self.display_surface, UI_BORDER_COLOR, bg_rect, 3)
            
            name_surf = self.small_font.render(boss.name, True, UI_TEXT_COLOR)
            name_rect = name_surf.get_rect(midbottom=(bg_rect.centerx, bg_rect.top - 5))
            self.display_surface.blit(name_surf, name_rect)

    def display_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('black')
        overlay.set_alpha(180) 
        self.display_surface.blit(overlay, (0,0))
        
        title_surf = self.large_font.render("ЗАБВЕНИЕ", True, 'red')
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.display_surface.blit(title_surf, title_rect)
        
        hint_surf = self.font.render("Нажмите R для возрождения", True, 'white')
        hint_rect = hint_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.display_surface.blit(hint_surf, hint_rect)