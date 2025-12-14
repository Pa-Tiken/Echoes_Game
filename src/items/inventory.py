# src/inventory.py
from src.core.settings import *

class Artifact:
    """Базовый класс для артефактов."""
    # ДОБАВЛЕН АРГУМЕНТ cost (цена)
    def __init__(self, name, description, buff_type, value, cost):
        self.name = name
        self.description = description
        self.buff_type = buff_type  # Например: 'hp_max', 'damage_up', 'speed_up'
        self.value = value
        self.cost = cost # <-- ИСПРАВЛЕНИЕ: Теперь у артефакта есть цена
        
    def get_buff(self):
        """Возвращает тип и значение бонуса."""
        return self.buff_type, self.value

class Inventory:
    """Инвентарь 3x3 для артефактов."""
    def __init__(self):
        # Хранилище: список размером 9 (INVENTORY_SLOTS), инициализированный None
        self.slots = [None] * INVENTORY_SLOTS
        self.items = []

    def add_item(self, item):
        """Добавляет расходный предмет."""
        self.items.append(item)

    def get_item_by_name(self, name):
        """Находит предмет по имени для использования."""
        for item in self.items:
            if item.name == name:
                return item
        return None

    def remove_item(self, item):
        """Удаляет предмет из инвентаря после использования."""
        if item in self.items:
            self.items.remove(item)
            return True
        return False
    
    def add_artifact(self, artifact):
        """Добавляет артефакт в первый свободный слот."""
        for i, slot in enumerate(self.slots):
            if slot is None:
                self.slots[i] = artifact
                print(f"Артефакт '{artifact.name}' добавлен в слот {i}.")
                return True
        print("Инвентарь полон!")
        return False
        
    def get_active_buffs(self):
        """Собирает бонусы от всех экипированных артефактов."""
        buffs = {}
        for artifact in self.slots:
            if artifact:
                buff_type, value = artifact.get_buff()
                # Суммируем бонусы (например, два артефакта на урон)
                buffs[buff_type] = buffs.get(buff_type, 0) + value
        return buffs