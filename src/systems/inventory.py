"""
Echoes of the Forgotten - Система инвентаря
Управление предметами, оружием и ресурсами
"""


class Item:
    """Базовый класс предмета"""
    
    def __init__(self, item_id, name, item_type="consumable"):
        """Инициализация предмета
        
        Args:
            item_id: ID предмета
            name: Имя предмета
            item_type: Тип (weapon, consumable, key_item)
        """
        self.item_id = item_id
        self.name = name
        self.item_type = item_type
        self.quantity = 1
    
    def __str__(self):
        return f"{self.name} x{self.quantity}"


class Weapon(Item):
    """Оружие"""
    
    def __init__(self, weapon_id, name, damage, attack_speed, upgrade_level=0):
        """Инициализация оружия
        
        Args:
            weapon_id: ID оружия
            name: Имя оружия
            damage: Базовый урон
            attack_speed: Скорость атаки
            upgrade_level: Уровень улучшения
        """
        super().__init__(weapon_id, name, "weapon")
        self.base_damage = damage
        self.attack_speed = attack_speed
        self.upgrade_level = upgrade_level
        self.max_upgrade = 5
    
    def get_total_damage(self):
        """Получить итоговый урон с улучшениями"""
        # Каждый уровень +1 урон
        return self.base_damage + self.upgrade_level
    
    def can_upgrade(self):
        """Может ли улучшить оружие"""
        return self.upgrade_level < self.max_upgrade
    
    def upgrade(self):
        """Улучшить оружие"""
        if self.can_upgrade():
            self.upgrade_level += 1
            return True
        return False
    
    def __str__(self):
        return f"{self.name} (Урон: {self.get_total_damage()}, Уровень: {self.upgrade_level})"


class Inventory:
    """Инвентарь персонажа (3x3 сетка)"""
    
    SLOTS = 9
    COLS = 3
    ROWS = 3
    
    def __init__(self):
        """Инициализация инвентаря"""
        self.slots = [None] * self.SLOTS
        
        # Ресурсы
        self.souls = 0
        self.coins = 0
        
        # Текущее оружие
        self.current_weapon = None
        self.add_starting_weapon()
    
    def add_starting_weapon(self):
        """Добавить стартовое оружие"""
        start_weapon = Weapon(
            weapon_id="dagger",
            name="Кинжал",
            damage=3,
            attack_speed=0.5,
            upgrade_level=0
        )
        self.current_weapon = start_weapon
        print(f"✅ Выдано оружие: {start_weapon}")
    
    def add_item(self, item):
        """Добавить предмет в инвентарь
        
        Args:
            item: Объект предмета
            
        Returns:
            True если успешно добавлено
        """
        # Находим первый пустой слот
        for i in range(self.SLOTS):
            if self.slots[i] is None:
                self.slots[i] = item
                print(f"✅ Добавлено в инвентарь: {item}")
                return True
        
        print(f"❌ Инвентарь полон!")
        return False
    
    def remove_item(self, slot):
        """Удалить предмет из слота
        
        Args:
            slot: Номер слота (0-8)
            
        Returns:
            Удалённый предмет или None
        """
        if 0 <= slot < self.SLOTS:
            item = self.slots[slot]
            self.slots[slot] = None
            return item
        return None
    
    def switch_weapon(self, slot):
        """Сменить оружие
        
        Args:
            slot: Номер слота
            
        Returns:
            True если успешно смена
        """
        if 0 <= slot < self.SLOTS and self.slots[slot] is not None:
            item = self.slots[slot]
            if isinstance(item, Weapon):
                old_weapon = self.current_weapon
                self.current_weapon = item
                print(f"⚔️ Оружие сменено с {old_weapon.name} на {item.name}")
                return True
        
        return False
    
    def add_souls(self, amount):
        """Добавить Души
        
        Args:
            amount: Количество Душ
        """
        self.souls += amount
        print(f"👻 +{amount} Душ! Всего: {self.souls}")
    
    def add_coins(self, amount):
        """Добавить Медяки
        
        Args:
            amount: Количество Медяков
        """
        self.coins += amount
        print(f"💰 +{amount} Медяков! Всего: {self.coins}")
    
    def spend_coins(self, amount):
        """Потратить Медяки
        
        Args:
            amount: Количество Медяков
            
        Returns:
            True если хватило Медяков
        """
        if self.coins >= amount:
            self.coins -= amount
            return True
        return False
    
    def can_afford(self, cost):
        """Проверить хватает ли Медяков
        
        Args:
            cost: Стоимость
            
        Returns:
            True если хватает
        """
        return self.coins >= cost
    
    def get_slot_position(self, slot):
        """Получить позицию слота (x, y)
        
        Args:
            slot: Номер слота (0-8)
            
        Returns:
            Кортеж (col, row)
        """
        col = slot % self.COLS
        row = slot // self.COLS
        return col, row
    
    def get_inventory_info(self):
        """Получить информацию об инвентаре"""
        info = f"Инвентарь ({self.SLOTS} слотов):\n"
        for i, item in enumerate(self.slots):
            col, row = self.get_slot_position(i)
            if item:
                info += f"  [{row}][{col}]: {item}\n"
        info += f"\nРесурсы:\n  Души: {self.souls}\n  Медяки: {self.coins}\n"
        info += f"Текущее оружие: {self.current_weapon}\n"
        return info
