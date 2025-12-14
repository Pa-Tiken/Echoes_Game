# src/npc.py
import pygame
from src.core.settings import *
from src.systems.debuffs import Debuff 
from src.items.item import Item
from src.systems.progression import ProgressionManager
from src.items.inventory import Artifact 

class ForgottenNPC(pygame.sprite.Sprite):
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
        """Возвращает кортеж (имя, список_строк) для отображения в UI"""
        
        if self.is_quest_completed:
            return (self.name, ["Спасибо тебе, путник...", "Я снова чувствую музыку.", "Мир вокруг стал ярче."])

        # Проверка наличия предмета
        found_item = player.inventory.get_item_by_name(self.quest_item_name)

        if found_item:
            # Выполняем квест сразу
            self.complete_quest(player, found_item)
            return (self.name, [
                f"Это... {self.quest_item_name}?", 
                "Невероятно! Я вспоминаю...", 
                "Прими эти души в знак благодарности."
            ])
        else:
            return (self.name, [
                "...", 
                "Пустота внутри...", 
                f"Мне кажется, я потерял {self.quest_item_name}..."
            ])

    def complete_quest(self, player, item):
        self.is_quest_completed = True
        self.image.fill('#00FFFF') 
        player.inventory.remove_item(item)
        player.souls += 30

    def ignore(self):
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
        
        self.stock = [
            Item("Зелье Свечи", "Восстанавливает 1 свечу", 10, 'Heal_1_Candle'),
            Item("Мешок Душ", "+50 Душ", 50, 'Souls_50'),
            Artifact("Талисман Скорости", "Скорость +5%", 'speed_up', 0.05, cost=100) 
        ]

    def start_interaction(self):
        self.is_interacting = True
        # Для торговца логика другая - он просто включает флаг, 
        # а отрисовкой меню занимается MainGame loop. 
        # Но можно добавить приветственную фразу:
        return ("Торговец", ["Приветствую, странник!", "Нужны товары? (Нажми 1-9)"])

    def end_interaction(self):
        self.is_interacting = False
        
    def buy_item(self, item_index):
        stock_index = item_index - 1
        if 0 <= stock_index < len(self.stock):
            item_to_buy = self.stock[stock_index]
            if self.player.coins >= item_to_buy.cost:
                self.player.coins -= item_to_buy.cost
                if isinstance(item_to_buy, Artifact):
                    if self.player.inventory.add_artifact(item_to_buy):
                         return f"Куплено: {item_to_buy.name}"
                elif isinstance(item_to_buy, Item):
                    self.player.inventory.add_item(item_to_buy)
                    return f"Куплено: {item_to_buy.name}"
            else:
                return "Недостаточно монет!"
        return "Нет такого товара."
        
    def update(self, dt):
        pass