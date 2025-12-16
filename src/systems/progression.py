# src/systems/progression.py
import math
from src.core.settings import *

class ProgressionManager:
    """Управляет накоплением опыта (душ), уровнями и очками навыков."""
    
    def __init__(self, player_ref):
        self.player = player_ref
        # Инициализация переменных, если их нет у игрока (для обратной совместимости или старта)
        if self.player:
            self.sync_from_player()

    def sync_from_player(self):
        """Убеждаемся, что у игрока есть нужные атрибуты."""
        if not hasattr(self.player, 'current_level'): self.player.current_level = 1
        if not hasattr(self.player, 'skill_points'): self.player.skill_points = 0
        if not hasattr(self.player, 'xp_current'): self.player.xp_current = 0

    def get_souls_needed(self):
        """Расчет необходимого опыта для следующего уровня."""
        if self.player.current_level >= MAX_PLAYER_LEVEL:
            return 0
        # Формула: Base * (Multiplier ^ (Level - 1))
        cost = SOUL_COST_BASE * (SOUL_COST_MULTIPLIER ** (self.player.current_level - 1))
        return int(cost)

    def add_souls(self, amount):
        """Начисление опыта и проверка повышения уровня."""
        self.sync_from_player()

        if self.player.current_level >= MAX_PLAYER_LEVEL:
            return # Макс уровень, опыт не идет

        self.player.xp_current += amount
        needed = self.get_souls_needed()

        # Цикл повышения уровня (если дали много опыта сразу)
        while needed > 0 and self.player.xp_current >= needed and self.player.current_level < MAX_PLAYER_LEVEL:
            self.player.xp_current -= needed
            self.player.current_level += 1
            self.player.skill_points += 1 # 1 очко навыков за уровень
            print(f"УРОВЕНЬ ПОВЫШЕН! Текущий: {self.player.current_level}, Очки навыков: {self.player.skill_points}")
            needed = self.get_souls_needed()

    def upgrade_stat(self, stat_name):
        """Распределение очков навыков."""
        if self.player.skill_points <= 0:
            return False

        success = False
        if stat_name == 'hp' and self.player.hp_level < MAX_STAT_LEVEL:
            self.player.hp_level += 1
            success = True
        elif stat_name == 'dmg' and self.player.damage_level < MAX_STAT_LEVEL:
            self.player.damage_level += 1
            success = True
        elif stat_name == 'will' and (self.player.will_max_charges - WILL_MAX_CHARGES) < MAX_STAT_LEVEL:
            # Увеличиваем макс. заряды (база 3 + уровень)
            self.player.will_max_charges += 1
            self.player.will_charges = self.player.will_max_charges # Восстанавливаем при прокачке
            success = True

        if success:
            self.player.skill_points -= 1
            print(f"Прокачано {stat_name}. Очков осталось: {self.player.skill_points}")
            return True
            
        return False