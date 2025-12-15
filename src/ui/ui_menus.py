# src/ui/ui_menus.py
import pygame
import os
from src.core.settings import *

class MainMenu:
    def __init__(self):
        self.display_surface = pygame.display.get_surface()
        self.font = pygame.font.Font(UI_FONT, 50)
        self.small_font = pygame.font.Font(UI_FONT, 30)
        
        self.has_save = os.path.exists('save_file.json')
        
        self.options = ['Новая Игра']
        if self.has_save:
            self.options.append('Продолжить')
        self.options.append('Выход')
        
        self.selection_index = 0
        
    def navigate(self, direction):
        if direction == 'up':
            self.selection_index = (self.selection_index - 1) % len(self.options)
        elif direction == 'down':
            self.selection_index = (self.selection_index + 1) % len(self.options)

    def select(self):
        return self.options[self.selection_index]

    def draw(self):
        self.display_surface.fill(COLOR_BG)
        title_surf = self.font.render(TITLE, True, UI_SELECTION_COLOR)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.display_surface.blit(title_surf, title_rect)
        
        for i, option in enumerate(self.options):
            color = UI_SELECTION_COLOR if i == self.selection_index else UI_TEXT_COLOR
            option_surf = self.small_font.render(option, True, color)
            option_rect = option_surf.get_rect(center=(SCREEN_WIDTH // 2, 300 + i * 60))
            self.display_surface.blit(option_surf, option_rect)
            
        hint_surf = pygame.font.Font(None, 20).render("Используйте W/S и SPACE", True, '#555555')
        self.display_surface.blit(hint_surf, (10, SCREEN_HEIGHT - 30))

class ShopMenu:
    def __init__(self, player, vendor):
        self.player = player
        self.vendor = vendor
        self.display_surface = pygame.display.get_surface()
        self.font = pygame.font.Font(UI_FONT, 30)
        self.small_font = pygame.font.Font(UI_FONT, 20)
        
        self.options = vendor.stock + ["Выход"]
        self.selection_index = 0
        
        self.menu_rect = pygame.Rect(0, 0, 700, 500)
        self.menu_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

    def navigate(self, direction):
        if direction == 'up':
            self.selection_index = (self.selection_index - 1) % len(self.options)
        elif direction == 'down':
            self.selection_index = (self.selection_index + 1) % len(self.options)

    def select(self):
        selected = self.options[self.selection_index]
        if selected == "Выход":
            return "exit"
        
        if self.player.coins >= selected.cost:
            success = False
            # Локальный импорт, чтобы избежать circular import
            from src.items.inventory import Artifact 
            
            if isinstance(selected, Artifact):
                success = self.player.inventory.add_artifact(selected)
            else: 
                self.player.inventory.add_item(selected)
                success = True 
            
            if success:
                self.player.coins -= selected.cost
                return f"Куплено: {selected.name}"
            else:
                return "Нет места!"
        else:
            return "Недостаточно монет!"

    def draw(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('black'); overlay.set_alpha(200)
        self.display_surface.blit(overlay, (0, 0))
        
        pygame.draw.rect(self.display_surface, UI_BG_COLOR, self.menu_rect)
        pygame.draw.rect(self.display_surface, UI_BORDER_COLOR, self.menu_rect, 4)
        
        title = self.font.render("ТОРГОВЕЦ", True, 'gold')
        self.display_surface.blit(title, (self.menu_rect.centerx - title.get_width()//2, self.menu_rect.top + 20))
        
        coins_surf = self.small_font.render(f"Ваши монеты: {self.player.coins}", True, 'yellow')
        self.display_surface.blit(coins_surf, (self.menu_rect.right - 200, self.menu_rect.top + 30))

        start_y = self.menu_rect.top + 100
        for i, option in enumerate(self.options):
            color = UI_SELECTION_COLOR if i == self.selection_index else UI_TEXT_COLOR
            
            if option == "Выход":
                text = "Выход"
                price_text = ""
            else:
                text = f"{option.name}"
                price_text = f"{option.cost} мед."
            
            txt_surf = self.font.render(text, True, color)
            self.display_surface.blit(txt_surf, (self.menu_rect.left + 50, start_y + i * 40))
            
            if price_text:
                price_surf = self.font.render(price_text, True, 'gold' if self.player.coins >= option.cost else 'red')
                self.display_surface.blit(price_surf, (self.menu_rect.right - 150, start_y + i * 40))
                
            if i == self.selection_index and option != "Выход":
                desc = self.small_font.render(option.description, True, 'gray')
                self.display_surface.blit(desc, (self.menu_rect.left + 50, self.menu_rect.bottom - 50))

class LevelUpMenu:
    def __init__(self, player, progression_manager):
        self.player = player
        self.pm = progression_manager
        self.display_surface = pygame.display.get_surface()
        self.font = pygame.font.Font(UI_FONT, 30)
        self.small_font = pygame.font.Font(UI_FONT, 20)
        
        self.options = ['Повысить Урон', 'Повысить HP', 'Выход']
        self.selection_index = 0
        
        self.menu_rect = pygame.Rect(0, 0, 600, 400)
        self.menu_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

    def navigate(self, direction):
        if direction == 'up':
            self.selection_index = (self.selection_index - 1) % len(self.options)
        elif direction == 'down':
            self.selection_index = (self.selection_index + 1) % len(self.options)

    def select(self):
        if self.selection_index == 0: 
            self.pm.upgrade_damage()
        elif self.selection_index == 1: 
            self.pm.upgrade_hp()
        elif self.selection_index == 2: 
            return True 
        return False

    def draw(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('black')
        overlay.set_alpha(200)
        self.display_surface.blit(overlay, (0, 0))
        
        pygame.draw.rect(self.display_surface, UI_BG_COLOR, self.menu_rect)
        pygame.draw.rect(self.display_surface, UI_BORDER_COLOR, self.menu_rect, 4)
        
        title_surf = self.font.render("АЛТАРЬ ПАМЯТИ", True, UI_SELECTION_COLOR)
        title_rect = title_surf.get_rect(center=(self.menu_rect.centerx, self.menu_rect.top + 40))
        self.display_surface.blit(title_surf, title_rect)
        
        souls_surf = self.small_font.render(f"Доступно Душ: {self.player.souls}", True, 'white')
        self.display_surface.blit(souls_surf, (self.menu_rect.left + 20, self.menu_rect.top + 80))

        y = self.menu_rect.top + 130
        for i, option in enumerate(self.options):
            color = UI_SELECTION_COLOR if i == self.selection_index else UI_TEXT_COLOR
            text = option
            
            if i == 0: 
                lvl = self.player.damage_level
                cost = self.pm.get_cost(lvl)
                if lvl < MAX_LEVEL_STAT:
                    text += f" (Ур. {lvl} -> {lvl+1}) | Цена: {cost}"
                else:
                    text += " (МАКС)"
            elif i == 1: 
                lvl = self.player.hp_level
                cost = self.pm.get_cost(lvl)
                if lvl < MAX_LEVEL_STAT:
                    text += f" (Ур. {lvl} -> {lvl+1}) | Цена: {cost}"
                else:
                    text += " (МАКС)"
            
            option_surf = self.font.render(text, True, color)
            option_rect = option_surf.get_rect(center=(self.menu_rect.centerx, y))
            self.display_surface.blit(option_surf, option_rect)
            y += 60