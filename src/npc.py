# src/npc.py
import pygame
from src.settings import *
from src.debuffs import Debuff 
from src.item import Item
from src.progression import ProgressionManager
from src.inventory import Artifact 

# БЫЛО: DrainedNPC -> СТАЛО: ForgottenNPC
class ForgottenNPC(pygame.sprite.Sprite):
    """Класс для Забытых (The Forgotten). Ключевые NPC сюжета."""
    def __init__(self, pos, groups, debuff_manager_ref, name="Забытый", quest_item_name=None):
        super().__init__(groups)
        self.image = pygame.Surface((32, 64))
        self.image.fill('purple') 
        self.rect = self.image.get_rect(topleft=pos)
        
        self.debuff_manager = debuff_manager_ref
        self.name = name 
        self.quest_item_name = quest_item_name 
        self.is_quest_completed = False
        self.is_ignored = False 
        
    def interact(self, player):
        print(f"\n--- {self.name} ---")
        
        if self.is_quest_completed:
            print(f"{self.name}: Спасибо... Я снова чувствую.")
            return

        # Проверка наличия предмета
        found_item = player.inventory.get_item_by_name(self.quest_item_name)

        if found_item:
            print(f"Герой: Я нашел это. ({self.quest_item_name})")
            print(f"{self.name}: Это... мое. Я вспоминаю!")
            self.complete_quest(player, found_item)
        else:
            print(f"{self.name}: ... (Взгляд пуст. Требуется: {self.quest_item_name})")

    def complete_quest(self, player, item):
        self.is_quest_completed = True
        self.image.fill('#00FFFF') # Голубой цвет очищения
        player.inventory.remove_item(item)
        
        # Награда по GDD: +30 душ
        player.souls += 30
        print(f"КВЕСТ ЗАВЕРШЕН! +30 Душ. (Всего: {player.souls})")

    def ignore(self):
        """
        Логика игнорирования (пока упрощенная).
        В будущем здесь будет таймер на 1 минуту и уникальные дебафы.
        """
        if not self.is_ignored and not self.is_quest_completed:
            new_debuff = Debuff('Apathy', 'Скорость -20%', 'speed', 0.8, 10) 
            self.debuff_manager.apply_debuff(new_debuff)
            self.image.fill('gray') 
            self.is_ignored = True
            
    def update(self, dt):
        pass 

class Vendor(pygame.sprite.Sprite):
    def __init__(self, pos, groups, progression_manager_ref, player_ref):
        super().__init__(groups)
        self.image = pygame.Surface((32, 64))
        self.image.fill('green') 
        self.rect = self.image.get_rect(topleft=pos)
        
        self.progression_manager = progression_manager_ref
        self.player = player_ref
        self.is_interacting = False
        
        # Товары
        self.stock = [
            Item("Зелье Свечи", "Восстанавливает 1 свечу", 10, 'Heal_1_Candle'),
            Item("Мешок Душ", "+50 Душ", 50, 'Souls_50'),
            # Артефакт с ценой
            Artifact("Талисман Скорости", "Скорость +5%", 'speed_up', 0.05, cost=100) 
        ]

    def start_interaction(self):
        self.is_interacting = True
        print("\n--- ТОРГОВЕЦ: Приветствую! ---")
        self.display_menu()

    def end_interaction(self):
        self.is_interacting = False
        print("\n--- Торговец: До встречи! ---")
        
    def display_menu(self):
        cost_dmg = self.progression_manager.get_cost(self.player.damage_level)
        cost_hp = self.progression_manager.get_cost(self.player.hp_level)
        
        dmg_str = f"{cost_dmg} Душ" if cost_dmg > 0 else "МАКС"
        hp_str = f"{cost_hp} Душ" if cost_hp > 0 else "МАКС"

        print(f"\n--- УЛУЧШЕНИЯ (Души: {self.player.souls}) ---")
        print(f"1. Улучшить Урон (Тек. Ур. {self.player.damage_level}) -> {dmg_str}")
        print(f"2. Улучшить HP (Тек. Ур. {self.player.hp_level}) -> {hp_str}")

        print(f"\n--- ТОВАРЫ (Медяки: {self.player.coins}) ---")
        for i, item in enumerate(self.stock):
            print(f"{i+3}. Купить {item.name} - Цена: {item.cost} М. ({item.description})")
            
        print("\n9. Выход")

    def buy_item(self, item_index):
        item_stock_index = item_index - 3
        
        if 0 <= item_stock_index < len(self.stock):
            item_to_buy = self.stock[item_stock_index]
            
            if self.player.coins >= item_to_buy.cost:
                self.player.coins -= item_to_buy.cost
                
                if isinstance(item_to_buy, Artifact):
                    if self.player.inventory.add_artifact(item_to_buy):
                         print(f"Куплено: {item_to_buy.name}")
                elif isinstance(item_to_buy, Item):
                    self.player.inventory.add_item(item_to_buy)
                    print(f"Куплено: {item_to_buy.name}")
                return
            else:
                print("Недостаточно монет.")
                return
        
        print("Неверный выбор.")
        
    def update(self, dt):
        pass