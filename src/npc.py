# src/npc.py
import pygame
from src.settings import *
from src.debuffs import Debuff # Теперь импортируем класс данных
from src.item import Item

class DrainedNPC(pygame.sprite.Sprite):
    """Класс для Опустошенных NPC (дающих дебаф)."""
    def __init__(self, pos, groups, debuff_manager_ref):
        super().__init__(groups)
        self.image = pygame.Surface((32, 64))
        self.image.fill('purple') 
        self.rect = self.image.get_rect(topleft=pos)
        
        self.debuff_manager = debuff_manager_ref
        self.is_quest_completed = False
        self.is_ignored = False # <--- ИСПРАВЛЕНО: Добавлена инициализация
        
    def interact(self, player):
        """Начало квеста или диалога."""
        print("NPC: ... (Он смотрит сквозь тебя) ...")

    def ignore(self):
        """Применяет дебаф 'Apathy' (Равнодушие), если игрок прошел мимо."""
        if not self.is_ignored:
            # Создаем объект Debuff, а не DebuffManager
            new_debuff = Debuff(
                name='Apathy', 
                description='Скорость снижена на 20%', 
                stat_affected='speed', 
                modifier=0.8, 
                duration=10
            )
            self.debuff_manager.apply_debuff(new_debuff)
            
            self.image.fill('gray') # Визуальный эффект "потухания"
            self.is_ignored = True
            print("Вы проигнорировали NPC. Наложен дебаф 'Apathy'.")

class Vendor(pygame.sprite.Sprite):
    """Класс для NPC-Продавца (торговля и улучшения)."""
    def __init__(self, pos, groups, progression_manager_ref, player_ref):
        super().__init__(groups)
        self.image = pygame.Surface((32, 64))
        self.image.fill(COLOR_VENDOR) 
        self.rect = self.image.get_rect(topleft=pos)
        self.progression_manager = progression_manager_ref
        self.player = player_ref
        self.is_interacting = False
        
        # Инвентарь Продавца
        self.stock = [
            Item(**ITEM_POTION),
            Item(**ITEM_SOUL_JAR),
        ]
        
    def start_interaction(self):
        """Начинает взаимодействие с игроком."""
        self.is_interacting = True
        print("\n--- Открыто меню Продавца ---")
        
        # Раздел улучшений
        print(f"\n--- УЛУЧШЕНИЯ (Души: {self.player.souls}) ---")
        cost_dmg = self.progression_manager.get_cost(self.player.damage_level)
        cost_hp = self.progression_manager.get_cost(self.player.hp_level)
        
        # Проверка на макс уровень для корректного отображения
        dmg_str = f"{cost_dmg} Душ" if cost_dmg > 0 else "МАКС"
        hp_str = f"{cost_hp} Душ" if cost_hp > 0 else "МАКС"

        print(f"1. Улучшить Урон (Тек. Ур. {self.player.damage_level}) -> {dmg_str}")
        print(f"2. Улучшить HP (Тек. Ур. {self.player.hp_level}) -> {hp_str}")

        # Раздел товаров
        print(f"\n--- ТОВАРЫ (Медяки: {self.player.coins}) ---")
        for i, item in enumerate(self.stock):
            print(f"{i+3}. Купить {item.name} - Цена: {item.cost} М. ({item.description})")
            
        print("\n9. Выход")

    def buy_item(self, item_index):
        """Покупка предмета."""
        item_stock_index = item_index - 3
        
        if 0 <= item_stock_index < len(self.stock):
            item_to_buy = self.stock[item_stock_index]
            
            if self.player.coins >= item_to_buy.cost:
                self.player.coins -= item_to_buy.cost
                self.player.inventory.add_item(item_to_buy) 
                print(f"Куплено: {item_to_buy.name}. Остаток Медяков: {self.player.coins}")
                return True
            else:
                print(f"Недостаточно Медяков. Требуется: {item_to_buy.cost}, есть: {self.player.coins}")
                return False
        else:
            print("Неверный номер товара.")
            return False

    def end_interaction(self):
        self.is_interacting = False
        print("--- Закрыто меню Продавца ---\n")
        
    def update(self, dt):
        pass