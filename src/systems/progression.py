# src/systems/progression.py
import math
from src.core.settings import *

class ProgressionManager:
    """Менеджер RPG-системы: Опыт, Уровни, Очки Навыков."""
    
    def __init__(self, player_ref):
        self.player = player_ref
        # Если загружаем старый сейв без новых полей, инициализируем их
        if self.player:
            self.sync_from_player()

    def sync_from_player(self):
        """Гарантирует наличие атрибутов прогрессии у игрока."""
        if not hasattr(self.player, 'current_level'): self.player.current_level = 1
        if not hasattr(self.player, 'skill_points'): self.player.skill_points = 0
        if not hasattr(self.player, 'xp_current'): self.player.xp_current = 0

    def get_souls_needed(self):
        """
        Расчет стоимости следующего уровня.
        Формула: База * (Множитель ^ (Уровень - 1))
        """
        if self.player.current_level >= MAX_PLAYER_LEVEL:
            return 0
        cost = SOUL_COST_BASE * (SOUL_COST_MULTIPLIER ** (self.player.current_level - 1))
        return int(cost)

    def add_souls(self, amount):
        """Добавляет опыт (души) и проверяет Level Up."""
        self.sync_from_player()
        self.player.xp_current += amount
        
        needed = self.get_souls_needed()
        # Цикл while на случай, если дали столько опыта, что хватит на несколько уровней
        while needed > 0 and self.player.xp_current >= needed and self.player.current_level < MAX_PLAYER_LEVEL:
            self.player.xp_current -= needed
            self.player.current_level += 1
            self.player.skill_points += 1 # +1 SP за уровень
            print(f"УРОВЕНЬ ПОВЫШЕН! Текущий: {self.player.current_level}, SP: {self.player.skill_points}")
            needed = self.get_souls_needed()

    def upgrade_stat(self, stat_name):
        """Покупка улучшения за Очко Навыка (SP)."""
        if self.player.skill_points <= 0:
            return False

        success = False
        # Прокачка HP (увеличение уровня свечей)
        if stat_name == 'hp' and self.player.hp_level < MAX_STAT_LEVEL:
            self.player.hp_level += 1
            success = True
        # Прокачка Урона
        elif stat_name == 'dmg' and self.player.damage_level < MAX_STAT_LEVEL:
            self.player.damage_level += 1
            success = True
        # Прокачка Воли (увеличение макс. зарядов)
        elif stat_name == 'will' and (self.player.will_max_charges - WILL_MAX_CHARGES) < MAX_STAT_LEVEL:
            self.player.will_max_charges += 1
            self.player.will_charges = self.player.will_max_charges # Восстанавливаем при прокачке
            success = True
            
        if success:
            self.player.skill_points -= 1
            self.player.recalc_stats() # Применяем изменения немедленно
            return True
        
        return False