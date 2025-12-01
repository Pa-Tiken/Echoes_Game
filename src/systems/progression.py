"""
Echoes of the Forgotten - Система прогрессии
Уровень и опыт персонажа
"""

class ProgressionSystem:
    """Система прогрессии персонажа (уровень и опыт)"""
    
    def __init__(self):
        """Начальные значения"""
        self.level = 1
        self.experience = 0
        
        # Сколько опыта нужно до следующего уровня.
        # Позже подгоним под GDD, пока простая формула.
        self.exp_to_next = self._calc_exp_to_next(self.level)
    
    def _calc_exp_to_next(self, level: int) -> int:
        """Посчитать, сколько опыта нужно до следующего уровня"""
        # Простейшая формула: растёт линейно
        # Можно будет заменить на точные значения из GDD.
        return 50 + (level - 1) * 25
    
    def add_experience(self, amount: int) -> bool:
        """
        Добавить опыт.
        
        Returns:
            bool: True, если был ап уровня, False иначе.
        """
        self.experience += amount
        leveled_up = False
        
        # Можно получать несколько уровней, если опыта много
        while self.experience >= self.exp_to_next and self.level < 15:
            self.experience -= self.exp_to_next
            self.level += 1
            self.exp_to_next = self._calc_exp_to_next(self.level)
            leveled_up = True
        
        return leveled_up
    
    def get_progress(self) -> float:
        """
        Текущий прогресс к следующему уровню (0.0–1.0).
        """
        if self.level >= 15:
            return 1.0
        if self.exp_to_next <= 0:
            return 0.0
        return max(0.0, min(1.0, self.experience / self.exp_to_next))
    
    def debug_info(self) -> str:
        """Отладочная строка для печати в консоль"""
        return f"Уровень: {self.level}, Опыта: {self.experience}/{self.exp_to_next}"
