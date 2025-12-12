# src/debuffs.py

class DebuffManager:
    """Управляет активными дебафами, полученными за игнорирование NPC."""
    def __init__(self):
        # Словарь, где ключ - название дебафа (например, 'Apathy'), 
        # а значение - уровень дебафа или булево значение
        self.active_debuffs = {} 

    def apply_debuff(self, debuff_name, value=True):
        """Добавляет или обновляет дебаф."""
        if debuff_name not in self.active_debuffs:
            print(f"!!! Активирован дебаф: {debuff_name} !!!")
        self.active_debuffs[debuff_name] = value

    def is_debuff_active(self, debuff_name):
        """Проверяет, активен ли дебаф."""
        return debuff_name in self.active_debuffs

    def get_debuff_modifier(self, stat_name):
        """
        Возвращает модификатор к характеристике в зависимости от активных дебафов.
        """
        modifier = 1.0  # Базовый множитель
        
        # Пример дебафа из GDD: Апатия (Apathy) -> Уменьшение скорости
        if self.is_debuff_active('Apathy'):
            if stat_name == 'speed':
                modifier *= 0.8 # Снижение скорости на 20%
        
        # Пример дебафа из GDD: Страх (Fear) -> Увеличение кулдауна
        if self.is_debuff_active('Fear'):
            if stat_name == 'attack_cooldown':
                modifier *= 1.3 # Увеличение кулдауна атаки на 30%

        # Можно добавить дебафы к HP, урону и т.д.
        
        return modifier

    def update(self, dt):
        """Может использоваться для таймеров дебафов, если они временные."""
        pass # Сейчас дебафы постоянны, пока не будет реализована очистка.