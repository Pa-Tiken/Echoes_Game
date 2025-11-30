"""
Echoes of the Forgotten - Система боя
Расчёт урона, критические удары, отброс
"""

import random


class CombatSystem:
    """Система боя"""
    
    def __init__(self):
        """Инициализация боевой системы"""
        self.crit_chance = 0.1  # 10% шанс крита
        self.crit_multiplier = 1.5
    
    def calculate_damage(self, weapon_damage, player_damage_stat, 
                        target_defense=0, is_critical=False):
        """Рассчитать урон
        
        Args:
            weapon_damage: Урон от оружия
            player_damage_stat: Статистика урона персонажа
            target_defense: Защита цели (опционально)
            is_critical: Критический ли удар
            
        Returns:
            Итоговый урон
        """
        # Базовый урон
        total_damage = weapon_damage + player_damage_stat - target_defense
        
        # Минимум 1 урон
        total_damage = max(1, total_damage)
        
        # Критический удар
        if is_critical:
            total_damage = int(total_damage * self.crit_multiplier)
        
        return total_damage
    
    def roll_critical(self):
        """Определить попадание ли критический удар
        
        Returns:
            True если критический удар
        """
        return random.random() < self.crit_chance
    
    def calculate_knockback(self, damage, base_knockback=5):
        """Рассчитать отброс на основе урона
        
        Args:
            damage: Урон
            base_knockback: Базовый отброс
            
        Returns:
            Величина отброса
        """
        return base_knockback + (damage // 2)
