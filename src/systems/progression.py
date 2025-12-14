# src/progression.py
import math
from src.core.settings import *

class ProgressionManager:
    """Управляет расчетом стоимости и применением улучшений"""
    
    def __init__(self, player_ref):
        self.player = player_ref

    def get_cost(self, current_level):
        """
        Рассчитывает стоимость следующего уровня.
        Формула: Base * (Multiplier ^ Level)
        """
        if current_level >= MAX_LEVEL_STAT:
            return 999999 # Невозможно купить
        
        cost = SOUL_COST_BASE * (SOUL_COST_MULTIPLIER ** current_level)
        return math.floor(cost) # Округляем вниз до целого
    
    def upgrade_damage(self):
        current_level = self.player.damage_level
        cost = self.get_cost(current_level)
        
        if current_level >= MAX_LEVEL_STAT:
            return False
            
        if self.player.souls >= cost:
            self.player.souls -= cost
            self.player.damage_level += 1
            print(f"Урон повышен до Ур. {self.player.damage_level}")
            return True
        return False

    def upgrade_hp(self):
        current_level = self.player.hp_level
        cost = self.get_cost(current_level)
        
        if current_level >= MAX_LEVEL_STAT:
            return False
            
        if self.player.souls >= cost:
            self.player.souls -= cost
            self.player.hp_level += 1
            print(f"HP повышено до Ур. {self.player.hp_level}")
            # Применяем изменения (Player обновит max_hp в своем update)
            return True
        return False