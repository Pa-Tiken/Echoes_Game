"""
Echoes of the Forgotten - Система прогрессии и уровней
Строго по таблице GDD v7.5
"""


class ProgressionSystem:
    """Система уровней персонажа с таблицей опыта из GDD"""
    
    # Таблица душ для каждого уровня (GDD v7.5)
    SOULS_REQUIRED = {
        1: 0,      # Стартовый уровень
        2: 100,
        3: 115,
        4: 130,
        5: 145,
        6: 160,
        7: 175,
        8: 190,
        9: 205,
        10: 220,
        11: 235,
        12: 250,
        13: 265,
        14: 280,
        15: 295,
    }
    
    def __init__(self):
        """Инициализация системы прогрессии"""
        self.level = 1
        self.experience = 0  # Текущие собранные Души
        self.exp_to_next = self.SOULS_REQUIRED[2]  # Сколько нужно до уровня 2
        self.max_level = 15
    
    def gain_experience(self, souls: int) -> bool:
        """
        Получить опыт (Души)
        Возвращает True если уровень повысился
        """
        self.experience += souls
        
        # Проверяем, достаточно ли душ для повышения уровня
        if self.level < self.max_level:
            if self.experience >= self.SOULS_REQUIRED[self.level + 1]:
                return self._level_up()
        
        return False
    
    def _level_up(self) -> bool:
        """Повысить уровень"""
        if self.level >= self.max_level:
            return False
        
        self.level += 1
        
        # Пересчитываем exp_to_next
        if self.level < self.max_level:
            self.exp_to_next = self.SOULS_REQUIRED[self.level + 1]
        else:
            self.exp_to_next = 0  # На максимальном уровне
        
        print(f"⬆️ УРОВЕНЬ ПОВЫШЕН! Теперь уровень: {self.level}")
        return True
    
    def get_souls_for_next_level(self) -> int:
        """Получить количество душ, которые нужны до следующего уровня"""
        if self.level >= self.max_level:
            return 0
        return self.SOULS_REQUIRED[self.level + 1] - self.experience
    
    def get_progress_percent(self) -> int:
        """Получить прогресс до следующего уровня в процентах (0-100)"""
        if self.level >= self.max_level:
            return 100
        
        current_threshold = self.SOULS_REQUIRED[self.level]
        next_threshold = self.SOULS_REQUIRED[self.level + 1]
        
        if next_threshold == current_threshold:
            return 100
        
        progress = self.experience - current_threshold
        required = next_threshold - current_threshold
        
        return int((progress / required) * 100)
    
    def debug_info(self) -> str:
        """Информация для отладки"""
        return (
            f"Уровень: {self.level}/{self.max_level} | "
            f"Души: {self.experience} | "
            f"До следующего: {self.get_souls_for_next_level()}"
        )