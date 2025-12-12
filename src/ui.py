# src/ui.py
import pygame
from src.settings import *

class UI:
    def __init__(self, surface):
        self.display_surface = surface
        
        # Настройки UI
        self.candle_size = 20
        self.candle_spacing = 10
        self.padding_x = 20
        self.padding_y = 20
        
        # Цвета для UI
        self.color_full = (255, 255, 0)      # Желтый (Full Candle)
        self.color_empty = (50, 50, 50)      # Серый (Extinguished Candle)

        # Шрифты (используем системный для прототипа)
        pygame.font.init()
        self.font = pygame.font.Font(None, 24) 

    def draw_candles(self, player):
        """Отрисовка Свечей Памяти (HP)"""
        
        # Рисуем все слоты для свечей
        for i in range(player.max_candles):
            x = self.padding_x + i * (self.candle_size + self.candle_spacing)
            y = self.padding_y
            
            # Определяем цвет
            color = self.color_empty
            if i < player.candles:
                color = self.color_full
                
            pygame.draw.circle(self.display_surface, color, (x, y), self.candle_size // 2)

    def draw_willpower(self, player):
        """Отрисовка шкалы Воли (Willpower)"""
        
        bar_width = 100
        bar_height = 10
        bar_x = self.padding_x
        # Размещаем под свечами
        bar_y = self.padding_y + self.candle_size + 10 
        
        # 1. Фон шкалы (серый)
        pygame.draw.rect(self.display_surface, self.color_empty, (bar_x, bar_y, bar_width, bar_height))
        
        # 2. Прогресс накопления (голубой/циан)
        progress_ratio = player.will_timer / WILL_ACCUMULATION_TIME
        current_width = bar_width * progress_ratio
        
        pygame.draw.rect(self.display_surface, (0, 255, 255), (bar_x, bar_y, current_width, bar_height)) 

        # 3. Количество зарядов
        charge_text = self.font.render(f"Will: {player.will_charges}/{player.will_max_charges}", True, (255, 255, 255))
        self.display_surface.blit(charge_text, (bar_x + bar_width + 10, bar_y - 5))

    def draw_inventory(self, player):
        """Отрисовка сетки инвентаря 3x3"""
        
        slot_size = 40
        slot_spacing = 5
        # Размещаем инвентарь справа
        start_x = SCREEN_WIDTH - (INVENTORY_COLS * (slot_size + slot_spacing) + self.padding_x)
        start_y = self.padding_y

        for i in range(INVENTORY_SLOTS):
            row = i // INVENTORY_COLS
            col = i % INVENTORY_COLS
            
            x = start_x + col * (slot_size + slot_spacing)
            y = start_y + row * (slot_size + slot_spacing)
            
            # Рисуем пустой слот (рамку)
            slot_rect = pygame.Rect(x, y, slot_size, slot_size)
            pygame.draw.rect(self.display_surface, (100, 100, 100), slot_rect, 1) # Серый контур
            
            # Если слот занят, рисуем артефакт (заглушка)
            artifact = player.inventory.slots[i]
            if artifact:
                # Временно: рисуем квадрат с первой буквой названия
                pygame.draw.rect(self.display_surface, (50, 50, 150), slot_rect.inflate(-4, -4)) # Синий фон
                
                # Текст (первая буква)
                text_surface = self.font.render(artifact.name[0], True, (255, 255, 255))
                text_rect = text_surface.get_rect(center=slot_rect.center)
                self.display_surface.blit(text_surface, text_rect)

    def draw_text(self, text, pos, color=(255, 255, 255)):
        """Вспомогательный метод для отрисовки текста."""
        text_surface = self.font.render(text, True, color)
        self.display_surface.blit(text_surface, pos)

    def draw_progression_stats(self, player):
        """Отрисовка валюты и уровней прогрессии."""
        
        start_x = self.padding_x
        # Размещаем ниже свечей (Candles) и Воли (Willpower)
        start_y = self.padding_y + 100 
        line_height = 20

        # 1. Души (Souls)
        souls_text = f"Души: {player.souls}"
        self.draw_text(souls_text, (start_x, start_y))
        
        # 2. Медяки (Coins)
        coins_text = f"Медяки: {player.coins}"
        self.draw_text(coins_text, (start_x, start_y + line_height))

        # 3. Уровень Урона
        damage_text = f"Урон: Ур. {player.damage_level}"
        # Выделим уровни цветом для лучшей читаемости
        self.draw_text(damage_text, (start_x, start_y + line_height * 2), color=(255, 100, 100)) 

        # 4. Уровень HP
        hp_text = f"HP: Ур. {player.hp_level}"
        self.draw_text(hp_text, (start_x, start_y + line_height * 3), color=(100, 255, 100))

    def display(self, player):
        """Отрисовка всего HUD"""
        self.draw_candles(player)
        self.draw_willpower(player)
        self.draw_inventory(player)
        self.draw_progression_stats(player)