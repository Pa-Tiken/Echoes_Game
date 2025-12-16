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
        if direction == 'up':
            self.index = (self.index - 1) % len(self.options)
        elif direction == 'down':
            self.index = (self.index + 1) % len(self.options)

    def select(self):
        return self.options[self.index]

    def draw(self):
        # Фон (можно потом заменить на картинку)
        self.display_surface.fill(COLOR_BG)
        
        # Заголовок
        title_surf = self.title_font.render(self.title, True, UI_SELECTION_COLOR)
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.display_surface.blit(title_surf, title_rect)
        
        # Линия под заголовком
        pygame.draw.line(self.display_surface, 'white', (title_rect.left - 20, title_rect.bottom + 10), (title_rect.right + 20, title_rect.bottom + 10), 2)

        # Опции
        for i, option in enumerate(self.options):
            color = UI_SELECTION_COLOR if i == self.index else 'gray'
            text = f"> {option} <" if i == self.index else option
            
            opt_surf = self.font.render(text, True, color)
            opt_rect = opt_surf.get_rect(center=(SCREEN_WIDTH // 2, 300 + i * self.padding))
            
            self.display_surface.blit(opt_surf, opt_rect)
            
        # Футер
        footer = self.small_font.render("v0.3 Prototype - Стрелки для навигации, Enter для выбора", True, '#333333')
        self.display_surface.blit(footer, (20, SCREEN_HEIGHT - 30))

class MainMenu(Menu):
    def __init__(self):
        super().__init__(['Новая Игра', 'Продолжить', 'Выход'], TITLE)

class LevelUpMenu(Menu):
    def __init__(self, player, progression_manager):
        super().__init__(['Урон (+1)', 'Здоровье (+1)', 'Выход'], "ВОЗВЫШЕНИЕ")
        self.player = player
        self.progression_manager = progression_manager

    def select(self):
        choice = self.options[self.index]
        if choice == 'Выход':
            return True
        
        cost = self.progression_manager.get_upgrade_cost()
        if self.player.souls >= cost:
            if 'Урон' in choice:
                self.progression_manager.upgrade_stat('damage')
            elif 'Здоровье' in choice:
                self.progression_manager.upgrade_stat('hp')
        return False

    def draw(self):
        # Переопределяем draw, чтобы показать инфо о душах
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('black'); overlay.set_alpha(230)
        self.display_surface.blit(overlay, (0,0))
        
        title = self.title_font.render(self.title, True, UI_SELECTION_COLOR)
        self.display_surface.blit(title, title.get_rect(center=(SCREEN_WIDTH//2, 100)))
        
        info = f"Души: {self.player.souls} | Стоимость: {self.progression_manager.get_upgrade_cost()}"
        info_surf = self.small_font.render(info, True, 'white')
        self.display_surface.blit(info_surf, info_surf.get_rect(center=(SCREEN_WIDTH//2, 160)))

        for i, option in enumerate(self.options):
            color = UI_SELECTION_COLOR if i == self.index else 'gray'
            prefix = "> " if i == self.index else ""
            
            # Доп инфо для статов
            if 'Урон' in option:
                val = f"(Тек: {self.player.damage_level})"
            elif 'Здоровье' in option:
                val = f"(Тек: {self.player.hp_level})"
            else:
                val = ""
                
            text = f"{prefix}{option} {val}"
            opt_surf = self.font.render(text, True, color)
            self.display_surface.blit(opt_surf, opt_surf.get_rect(center=(SCREEN_WIDTH//2, 250 + i * 60)))

class ShopMenu(Menu):
    def __init__(self, player, vendor):
        self.items = [
            {'name': 'Зелье', 'cost': 10, 'id': 'potion'},
            {'name': 'Карта: Хаб', 'cost': 50, 'id': 'map_hub'},
            {'name': 'Выход', 'cost': 0, 'id': 'exit'}
        ]
        opts = [f"{i['name']} ({i['cost']})" if i['cost'] > 0 else i['name'] for i in self.items]
        super().__init__(opts, "ТОРГОВЕЦ")
        self.player = player
        self.vendor = vendor

    def select(self):
        item = self.items[self.index]
        if item['id'] == 'exit':
            return 'exit'
        
        if self.player.coins >= item['cost']:
            self.player.coins -= item['cost']
            # Логика выдачи предмета (упрощенно)
            # В реальной игре нужно проверять, есть ли карта уже
            from src.items.item import Item # Импорт тут, чтобы избежать циклов
            
            if item['id'] == 'map_hub':
                new_item = Item("Карта: Хаб", "Схема местности", 0, "Map")
                self.player.inventory.add_item(new_item)
            
            return f"Bought {item['name']}"
        return "Not enough coins"