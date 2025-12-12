# src/progression.py
import math
from src.settings import *

class ProgressionManager:
    """Управляет расчетом стоимости и применением улучшений"""
    
    def __init__(self, player_ref):
        self.player = player_ref

    def get_cost(self, current_level):
        """Рассчитывает стоимость следующего уровня"""
        if current_level >= MAX_LEVEL_STAT:
            return 0 # Уже максимум
        
        cost = SOUL_COST_BASE * (SOUL_COST_MULTIPLIER ** current_level)
        return math.ceil(cost)
    
    def upgrade_damage(self):
        """Повышает уровень урона"""
        current_level = self.player.damage_level
        cost = self.get_cost(current_level)
        
        if current_level >= MAX_LEVEL_STAT:
            print("Урон уже максимального уровня.")
            return False
            
        if self.player.souls >= cost:
            self.player.souls -= cost
            self.player.damage_level += 1
            print(f"Урон повышен до Ур. {self.player.damage_level}. Следующая стоимость: {self.get_cost(self.player.damage_level)}")
            return True
        else:
            print(f"Недостаточно Душ. Требуется: {cost}, есть: {self.player.souls}")
            return False

    def upgrade_hp(self):
        """Повышает уровень максимального HP (Свечей)"""
        current_level = self.player.hp_level
        cost = self.get_cost(current_level)
        
        if current_level >= MAX_LEVEL_STAT:
            print("HP уже максимального уровня.")
            return False
            
        if self.player.souls >= cost:
            self.player.souls -= cost
            self.player.hp_level += 1
            print(f"HP повышено до Ур. {self.player.hp_level}. Следующая стоимость: {self.get_cost(self.player.hp_level)}")
            # Бонус к HP применяется автоматически в Player.apply_artifact_buffs, 
            # где мы будем использовать hp_level для расчета MAX_CANDLES.
            return True
        else:
            print(f"Недостаточно Душ. Требуется: {cost}, есть: {self.player.souls}")
            return False