# src/ui/ui_menus.py
import pygame
import os
from src.core.settings import *

class Menu:
    """Базовый класс для всех текстовых меню."""
    def __init__(self, options, title):
        self.display_surface = pygame.display.get_surface()
        self.font = pygame.font.Font(UI_FONT, 36)
        self.title_font = pygame.font.Font(UI_FONT, 60)
        self.small_font = pygame.font.Font(UI_FONT, 20)
        self.options = options
        self.title = title
        self.index = 0
        self.padding = 60
        self.button_rects = [] # Для обработки кликов мыши

    def navigate(self, direction):
        """Перемещение выделения клавиатурой."""
        if direction == 'up': self.index = (self.index - 1) % len(self.options)
        elif direction == 'down': self.index = (self.index + 1) % len(self.options)

    def select(self): return self.options[self.index]

    def update_mouse(self, mouse_pos, mouse_click):
        """Обработка наведения и кликов мыши."""
        for i, (rect, option) in enumerate(self.button_rects):
            if rect.collidepoint(mouse_pos):
                self.index = i # Выделяем опцию под курсором
                if mouse_click:
                    return option # Возвращаем выбранное действие
        return None

    def draw_background_panel(self, width, height):
        """Рисует подложку меню по центру экрана."""
        rect = pygame.Rect(0, 0, width, height)
        rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        pygame.draw.rect(self.display_surface, UI_INVENTORY_BG_COLOR, rect)
        pygame.draw.rect(self.display_surface, UI_BORDER_COLOR, rect, 2)
        return rect

    def draw(self):
        """Стандартная отрисовка вертикального списка опций."""
        self.button_rects = [] # Очистка зон клика
        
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
            self.button_rects.append((opt_rect, option))

class SlotMenu(Menu):
    """Меню выбора слота сохранения (1, 2, 3)."""
    def __init__(self):
        slots = []
        for i in range(1, 4):
            status = "Пусто"
            if os.path.exists(f'save_slot_{i}.json'): status = "Есть данные"
            slots.append(f"Слот {i} [{status}]")
        slots.append("Назад")
        super().__init__(slots, "ВЫБОР СЛОТА")

    def get_slot_index(self):
        """Возвращает номер слота (1-3) или None."""
        if self.index < 3: return self.index + 1
        return None

class MainMenu(Menu):
    """Главное меню игры."""
    def __init__(self): super().__init__(['Продолжить', 'Новая Игра', 'Загрузить', 'Настройки', 'Выход'], TITLE)

class SettingsMenu(Menu):
    """Меню настроек (Полноэкранный режим, Звук)."""
    def __init__(self, game):
        super().__init__(['Полный экран: ВЫКЛ', 'Звуки: ВЫКЛ', 'Музыка: ВЫКЛ', 'Назад'], "НАСТРОЙКИ")
        self.game = game
        self.fullscreen = False
        self.update_labels()

    def update_labels(self):
        """Обновляет текст кнопок в зависимости от текущих настроек."""
        fs = "ВКЛ" if self.fullscreen else "ВЫКЛ"
        sfx = "ВКЛ" if self.game.audio_manager.enabled else "ВЫКЛ"
        self.options = [f'Полный экран: {fs}', f'Звук: {sfx}', 'Назад']

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.game.toggle_fullscreen()
        self.update_labels()

    def toggle_sound(self):
        self.game.audio_manager.enabled = not self.game.audio_manager.enabled
        if self.game.audio_manager.enabled: self.game.audio_manager.load_assets()
        else: pygame.mixer.stop(); pygame.mixer.music.stop()
        self.update_labels()

    def select_action(self, choice):
        if "Полный экран" in choice: self.toggle_fullscreen()
        elif "Звук" in choice: self.toggle_sound()
        elif choice == 'Назад': return 'back'

class BonfireMenu(Menu):
    """Меню у костра (Сохранение, Прокачка)."""
    def __init__(self): super().__init__(['Сохранить', 'Навыки', 'Уйти'], "У КОСТРА")
    
    def draw(self):
        self.button_rects = []
        
        # Затемнение фона игры
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill('black'); overlay.set_alpha(150)
        self.display_surface.blit(overlay, (0, 0))
        
        panel_rect = self.draw_background_panel(500, 400)
        
        title_surf = self.title_font.render(self.title, True, '#FF4500')
        title_rect = title_surf.get_rect(midtop=(panel_rect.centerx, panel_rect.top + 40))
        self.display_surface.blit(title_surf, title_rect)
        
        start_y = panel_rect.top + 150
        for i, option in enumerate(self.options):
            color = UI_SELECTION_COLOR if i == self.index else 'gray'
            text_str = f"~ {option} ~" if i == self.index else option
            
            opt_surf = self.font.render(text_str, True, color)
            opt_rect = opt_surf.get_rect(center=(panel_rect.centerx, start_y + i * self.padding))
            self.display_surface.blit(opt_surf, opt_rect)
            self.button_rects.append((opt_rect, option))

class SkillDistributionMenu(Menu):
    """Меню распределения очков навыков."""
    def __init__(self, player, pm):
        super().__init__(['Свечи (HP)', 'Боевые навыки (DMG)', 'Воля', 'Назад'], "НАВЫКИ")
        self.player = player
        self.pm = pm

    def draw(self):
        self.button_rects = []
        self.display_surface.fill(COLOR_BG)
        
        info_y = 100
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

        pygame.draw.line(self.display_surface, 'white', (SCREEN_WIDTH//2 - 200, info_y + 10), (SCREEN_WIDTH//2 + 200, info_y + 10), 2)

        button_start_y = info_y + 50
        for i, option in enumerate(self.options):
            color = UI_SELECTION_COLOR if i == self.index else 'gray'
            text = f"> {option} <" if i == self.index else option
            cost_text = ""
            if option in ['Свечи (HP)', 'Боевые навыки (DMG)', 'Воля']:
                if self.player.skill_points > 0: cost_text = " (1 SP)"
                else: 
                    cost_text = " (Нет очков)"
                    if i == self.index: color = '#8B0000' # Красный, если нельзя купить
            
            full_text = text + (cost_text if i == self.index else "")
            opt_surf = self.font.render(full_text, True, color)
            opt_rect = opt_surf.get_rect(center=(SCREEN_WIDTH // 2, button_start_y + i * self.padding))
            self.display_surface.blit(opt_surf, opt_rect)
            self.button_rects.append((opt_rect, option))

class ShopMenu(Menu):
    """Меню торговца (динамический список товаров)."""
    def __init__(self, player, vendor):
        self.items = [{'name': 'Зелье', 'cost': 10, 'id': 'potion'}, {'name': 'Карта: Хаб', 'cost': 50, 'id': 'map_hub'}, {'name': 'Выход', 'cost': 0, 'id': 'exit'}]
        opts = []
        for i in self.items:
            s = f"{i['name']}"
            if i['cost'] > 0: s += f" : {i['cost']} $"
            opts.append(s)
            
        super().__init__(opts, "ТОРГОВЕЦ")
        self.player = player
        self.vendor = vendor

    def draw(self):
        super().draw()

    def select(self):
        item = self.items[self.index]
        if item['id'] == 'exit': return 'exit'
        
        # Логика покупки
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