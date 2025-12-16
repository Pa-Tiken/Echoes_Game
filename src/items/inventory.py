# src/inventory.py
from src.core.settings import *

class Artifact:
    """Класс для экипируемых предметов (пассивные бонусы)."""
    def __init__(self, name, description, buff_type, value, cost):
        self.name = name
        self.description = description
        self.buff_type = buff_type  # Тип бонуса: 'hp_max', 'damage_up', 'speed_up'
        self.value = value
        self.cost = cost
        
    def get_buff(self):
        """Возвращает кортеж (тип, значение)."""
        return self.buff_type, self.value

class Inventory:
    """Управление предметами и артефактами игрока."""
    def __init__(self):
        # Слоты для артефактов (фиксированный размер)
        self.slots = [None] * INVENTORY_SLOTS
        # Список обычных предметов (безразмерный)
        self.items = []

    def add_item(self, item):
        self.items.append(item)

    def get_item_by_name(self, name):
        for item in self.items:
            if item.name == name:
                return item
        return None

    def remove_item(self, item):
        if item in self.items:
            self.items.remove(item)
            return True
        return False
    
    def add_artifact(self, artifact):
        """Помещает артефакт в первый свободный слот."""
        for i, slot in enumerate(self.slots):
            if slot is None:
                self.slots[i] = artifact
                print(f"Артефакт '{artifact.name}' добавлен в слот {i}.")
                return True
        print("Инвентарь полон!")
        return False
        
    def get_active_buffs(self):
        """Суммирует все бонусы от надетых артефактов."""
        buffs = {}
        for artifact in self.slots:
            if artifact:
                buff_type, value = artifact.get_buff()
                buffs[buff_type] = buffs.get(buff_type, 0) + value
        return buffs