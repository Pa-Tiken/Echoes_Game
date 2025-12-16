# src/systems/debuffs.py

class Debuff:
    """Контейнер данных для одного эффекта."""
    def __init__(self, name, description, stat_affected, modifier, duration=0):
        self.name = name
        self.description = description
        self.stat_affected = stat_affected # Название стата: 'speed', 'damage_up', 'defense_down'
        self.modifier = modifier           # Числовое значение (0.5 = 50%, 1.2 = 120%)
        self.duration = duration           # Длительность (для временных эффектов)

class DebuffManager:
    """Центральный менеджер активных эффектов игрока."""
    def __init__(self):
        self.active_debuffs = {} # Словарь {name: DebuffObject}

    def apply_debuff(self, debuff):
        """Накладывает новый дебаф или обновляет существующий."""
        if debuff.name not in self.active_debuffs:
            print(f"!!! Активирован дебаф: {debuff.name} ({debuff.description}) !!!")
        self.active_debuffs[debuff.name] = debuff

    def remove_debuff(self, debuff_name):
        """Снимает дебаф (например, после выполнения квеста)."""
        if debuff_name in self.active_debuffs:
            del self.active_debuffs[debuff_name]
            print(f"Дебаф снят: {debuff_name}")

    def is_debuff_active(self, debuff_name):
        return debuff_name in self.active_debuffs

    def get_debuff_modifier(self, stat_name):
        """
        Вычисляет итоговый множитель для конкретной характеристики.
        Пример: если два дебафа снижают скорость на 0.8 и 0.9, вернет 0.72.
        """
        total_modifier = 1.0
        for debuff in self.active_debuffs.values():
            if debuff.stat_affected == stat_name:
                total_modifier *= debuff.modifier
        return total_modifier

    def update(self, dt):
        """Логика таймеров для дебафов (задел на будущее)."""
        pass