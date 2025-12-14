# src/debuffs.py

class Debuff:
    """Класс-контейнер для данных о дебафе."""
    def __init__(self, name, description, stat_affected, modifier, duration=0):
        self.name = name
        self.description = description
        self.stat_affected = stat_affected
        self.modifier = modifier
        self.duration = duration

class DebuffManager:
    """Управляет активными дебафами."""
    def __init__(self):
        # Словарь: ключ = название дебафа, значение = объект Debuff
        self.active_debuffs = {} 

    def apply_debuff(self, debuff):
        """Добавляет или обновляет дебаф."""
        if debuff.name not in self.active_debuffs:
            print(f"!!! Активирован дебаф: {debuff.name} ({debuff.description}) !!!")
        self.active_debuffs[debuff.name] = debuff

    def is_debuff_active(self, debuff_name):
        """Проверяет, активен ли дебаф по имени."""
        return debuff_name in self.active_debuffs

    def get_debuff_modifier(self, stat_name):
        """
        Возвращает модификатор к характеристике в зависимости от активных дебафов.
        """
        total_modifier = 1.0
        
        for debuff in self.active_debuffs.values():
            if debuff.stat_affected == stat_name:
                total_modifier *= debuff.modifier
        
        return total_modifier

    def update(self, dt):
        """Логика таймеров для дебафов (задел на будущее)."""
        pass