"""
Echoes of the Forgotten - UI система
HUD, меню, диалоги и другой интерфейс
"""

import pygame


class HUD:
    """Heads-Up Display - информация на экране"""
    
    def __init__(self, width=1280, height=720):
        """Инициализация HUD
        
        Args:
            width: Ширина экрана
            height: Высота экрана
        """
        self.width = width
        self.height = height
        self.font_small = pygame.font.Font(None, 20)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_large = pygame.font.Font(None, 48)
        self.show_inventory = False
    
    def draw_player_stats(self, surface, player):
        """Отрисовать статистику игрока
        
        Args:
            surface: Поверхность для отрисовки
            player: Объект игрока
        """
        # Свечи Памяти
        health_text = self.font_small.render(
            f"Свечи: {player.current_candles}/{player.max_candles}",
            True, (255, 200, 100)
        )
        surface.blit(health_text, (10, 10))
        
        # Рисуем свечи визуально
        candle_x = 10
        candle_y = 30
        for i in range(player.max_candles):
            if i < player.current_candles:
                pygame.draw.rect(surface, (255, 200, 0), (candle_x + i * 35, candle_y, 30, 15))
            else:
                pygame.draw.rect(surface, (100, 100, 100), (candle_x + i * 35, candle_y, 30, 15))
            pygame.draw.rect(surface, (255, 255, 255), (candle_x + i * 35, candle_y, 30, 15), 1)
        
        # Воля
        will_text = self.font_small.render(
            f"Воля: {player.health_system.current_will:.1f}/{player.health_system.max_will}",
            True, (100, 200, 255)
        )
        surface.blit(will_text, (10, 55))
    
    def draw_resources(self, surface, player):
        """Отрисовать ресурсы
        
        Args:
            surface: Поверхность для отрисовки
            player: Объект игрока
        """
        souls_text = self.font_small.render(
            f"👻 Души: {player.inventory.souls}",
            True, (150, 150, 255)
        )
        surface.blit(souls_text, (10, 80))
        
        coins_text = self.font_small.render(
            f"💰 Медяки: {player.inventory.coins}",
            True, (200, 200, 0)
        )
        surface.blit(coins_text, (10, 100))
    
    def draw_weapon_info(self, surface, player):
        """Отрисовать информацию об оружии
        
        Args:
            surface: Поверхность для отрисовки
            player: Объект игрока
        """
        if player.inventory.current_weapon:
            weapon = player.inventory.current_weapon
            weapon_text = self.font_small.render(
                f"⚔️ {weapon.name} (Урон: {weapon.get_total_damage()}, Уровень: {weapon.upgrade_level})",
                True, (255, 100, 100)
            )
            surface.blit(weapon_text, (10, 120))
    
    def draw_fps(self, surface, clock):
        """Отрисовать FPS
        
        Args:
            surface: Поверхность для отрисовки
            clock: Объект pygame.time.Clock()
        """
        fps_text = self.font_small.render(
            f"FPS: {int(clock.get_fps())}",
            True, (100, 255, 100)
        )
        surface.blit(fps_text, (self.width - 150, 10))
    
    def draw_coordinates(self, surface, player):
        """Отрисовать координаты (для отладки)
        
        Args:
            surface: Поверхность для отрисовки
            player: Объект игрока
        """
        coord_text = self.font_small.render(
            f"Позиция: {int(player.x)}, {int(player.y)}",
            True, (150, 150, 255)
        )
        surface.blit(coord_text, (self.width - 300, 40))
    
    def draw_controls_hint(self, surface):
        """Отрисовать подсказку управления"""
        hint_text = self.font_small.render(
            "TAB: Инвентарь | ← → : Движение | SPACE : Прыжок | A : Атака",
            True, (200, 200, 200)
        )
        surface.blit(hint_text, (self.width // 2 - 250, self.height - 25))

    def draw_progression(self, surface, player):
        """Показать уровень и опыт"""
        level = player.progression.level
        exp = player.progression.experience
        exp_to_next = player.progression.exp_to_next

        level_text = self.font_small.render(
            f"Уровень: {level}  Опыта: {exp}/{exp_to_next}", True, (100, 200, 255)
        )
        surface.blit(level_text, (10, 140))

        width = 180
        bar_y = 170
        prog = player.progression.get_progress_percent()
        pygame.draw.rect(surface, (100, 100, 100), (10, bar_y, width, 10))
        pygame.draw.rect(surface, (50, 220, 120), (10, bar_y, int(width * prog), 10))
        pygame.draw.rect(surface, (40, 40, 40), (10, bar_y, width, 10), 1)
    
    def draw_all(self, surface, player, clock):
        """Отрисовать весь HUD
        
        Args:
            surface: Поверхность для отрисовки
            player: Объект игрока
            clock: Объект pygame.time.Clock()
        """
        self.draw_player_stats(surface, player)
        self.draw_resources(surface, player)
        self.draw_weapon_info(surface, player)
        self.draw_fps(surface, clock)
        self.draw_coordinates(surface, player)
        self.draw_controls_hint(surface)
        self.draw_progression(surface, player)

class FloatingText:
    """Всплывающий текст (урон, исцеление и т.д.)"""
    
    def __init__(self, x, y, text, color=(255, 255, 255), duration=60):
        """Инициализация всплывающего текста
        
        Args:
            x: Позиция X
            y: Позиция Y
            text: Текст для вывода
            color: Цвет текста
            duration: Длительность в кадрах
        """
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.duration = duration
        self.timer = duration
        self.font = pygame.font.Font(None, 28)
    
    def update(self, dt):
        """Обновить текст
        
        Args:
            dt: Дельта-время
        """
        self.timer -= 1
        self.y -= 1
    
    def draw(self, surface):
        """Отрисовать текст"""
        alpha = int(255 * (self.timer / self.duration))
        text_surface = self.font.render(self.text, True, self.color)
        text_surface.set_alpha(alpha)
        surface.blit(text_surface, (self.x, self.y))
    
    def is_alive(self):
        """Проверить живой ли текст"""
        return self.timer > 0
