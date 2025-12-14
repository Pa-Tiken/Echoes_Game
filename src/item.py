# src/item.py

class Item:
    """Базовый класс для предметов (расходников)."""
    def __init__(self, name, description, cost, effect):
        self.name = name
        self.description = description
        self.cost = cost
        self.effect = effect
        
    def __repr__(self):
        return f"{self.name} (Цена: {self.cost} М.)"