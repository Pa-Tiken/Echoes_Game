# src/ui/ui_menus.py
import pygame
from src.core.settings import *

class Menu:
    def __init__(self, options, title):
        self.display_surface = pygame.display.get_surface()
        self.font = pygame.font.Font(UI_FONT, 36)
        self.title_font = pygame.font.Font(UI_FONT, 60)
        self.small_font = pygame.font.Font(UI_FONT, 20)
        self.options = options
        self.title = title
        self.index = 0
        self.padding = 60

    def navigate(self, direction):
        if direction == 'up': self.index = (self.index - 1) % len(self.options)
        elif direction == 'down': self.index = (self.index + 1) % len(self.options)

    def select(self): return self.options[self.index]

    def draw(self):
        self.display_surface.fill(COLOR_BG)
        title_surf = self.title_font.render(self.title, True, UI_SELECTION_COLOR)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.display_surface.blit(title_surf, title_rect)
        pygame.draw.line(self.display_surface, 'white', (title_rect.left, title_rect.bottom + 10), (title_rect.right, title_rect.bottom + 10), 2)

        for i, option in enumerate(self.options):
            color = UI_SELECTION_COLOR if i == self.index else 'gray'
            text = f"> {option} <" if i == self.index else option
            opt_surf = self.font.render(text, True, color)
            opt_rect = opt_surf.get_rect(center=(SCREEN_WIDTH // 2, 300 + i * self.padding))
            self.display_surface.blit(opt_surf, opt_rect)

class MainMenu(Menu):
    def __init__(self): super().__init__(['Новая Игра', 'Продолжить', 'Выход'], TITLE)

class BonfireMenu(Menu):
    def __init__(self): super().__init__(['Сохранить прогресс', 'Распределение навыков', 'Уйти'], "У КОСТРА")

class SkillDistributionMenu(Menu):
    def __init__(self, player, pm):
        super().__init__(['Свечи (HP)', 'Боевые навыки (DMG)', 'Воля', 'Назад'], "НАВЫКИ")
        self.player = player
        self.pm = pm

    def draw(self):
        self.display_surface.fill(COLOR_BG)
        title_surf = self.title_font.render(self.title, True, UI_SELECTION_COLOR)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.display_surface.blit(title_surf, title_rect)
        pygame.draw.line(self.display_surface, 'white', (title_rect.left, title_rect.bottom + 10), (title_rect.right, title_rect.bottom + 10), 2)
        
        info_y = 160
        stats = [
            f"Уровень: {self.player.current_level} / {MAX_PLAYER_LEVEL}",
            f"Очки навыков: {self.player.skill_points}",
            "--------------------",
            f"HP: Ур. {self.player.hp_level}/{MAX_STAT_LEVEL}",
            f"DMG: Ур. {self.player.damage_level}/{MAX_STAT_LEVEL}",
            f"Воля: {self.player.will_max_charges} зарядов"
        ]
        if self.player.current_level >= MAX_PLAYER_LEVEL: stats[0] += " (МАКС)"

        for line in stats:
            surf = self.small_font.render(line, True, 'white')
            rect = surf.get_rect(center=(SCREEN_WIDTH // 2, info_y))
            self.display_surface.blit(surf, rect)
            info_y += 30

        button_start_y = info_y + 40
        for i, option in enumerate(self.options):
            color = UI_SELECTION_COLOR if i == self.index else 'gray'
            text = f"> {option} <" if i == self.index else option
            cost_text = ""
            if option in ['Свечи (HP)', 'Боевые навыки (DMG)', 'Воля']:
                if self.player.skill_points > 0: cost_text = " (1 SP)"
                else: 
                    cost_text = " (Нет очков)"
                    if i == self.index: color = 'red'
            
            full_text = text + (cost_text if i == self.index else "")
            opt_surf = self.font.render(full_text, True, color)
            opt_rect = opt_surf.get_rect(center=(SCREEN_WIDTH // 2, button_start_y + i * self.padding))
            self.display_surface.blit(opt_surf, opt_rect)

class ShopMenu(Menu):
    def __init__(self, player, vendor):
        self.items = [{'name': 'Зелье', 'cost': 10, 'id': 'potion'}, {'name': 'Карта: Хаб', 'cost': 50, 'id': 'map_hub'}, {'name': 'Выход', 'cost': 0, 'id': 'exit'}]
        opts = [f"{i['name']} ({i['cost']})" if i['cost'] > 0 else i['name'] for i in self.items]
        super().__init__(opts, "ТОРГОВЕЦ")
        self.player = player
        self.vendor = vendor

    def select(self):
        item = self.items[self.index]
        if item['id'] == 'exit': return 'exit'
        
        if self.player.coins >= item['cost']:
            
            from src.items.item import Item 
            
            if item['id'] == 'map_hub':
                has_map = any(i.name == "Карта: Хаб" for i in self.player.inventory.items)
                if not has_map:
                    self.player.coins -= item['cost']
                    self.player.inventory.add_item(Item("Карта: Хаб", "Схема", 0, "Map"))
                    return f"Куплено: {item['name']}"
                else:
                    return "Уже есть!"
                    
            elif item['id'] == 'potion':
                if self.player.current_hp < self.player.max_hp:
                    self.player.coins -= item['cost']
                    self.player.current_hp = min(self.player.current_hp + 2, self.player.max_hp)
                    return "Здоровье восстановлено"
                else:
                    return "Здоровье полно!"
            
            return f"Куплено: {item['name']}"
        return "Не хватает монет!"

class LevelUpMenu(Menu):
    def __init__(self, player, progression_manager): super().__init__(['Выход'], "УРОВЕНЬ")