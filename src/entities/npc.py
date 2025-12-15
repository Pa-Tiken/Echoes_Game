# src/entities/npc.py
import pygame
from src.core.settings import *
from src.systems.debuffs import Debuff 
from src.items.item import Item
from src.items.inventory import Artifact 

class ForgottenNPC(pygame.sprite.Sprite):
    def __init__(self, pos, groups, debuff_manager_ref, name="Забытый", quest_item_name=None, debuff_data=None):
        super().__init__(groups)
        self.image = pygame.Surface((32, 64))
        self.image.fill('purple') 
        self.rect = self.image.get_rect(topleft=pos)
        
        self.debuff_manager = debuff_manager_ref
        self.name = name 
        self.quest_item_name = quest_item_name 
        
        # Данные дебафа при игнорировании (из GDD)
        # Формат: (Имя, Описание, Стат, Модификатор)
        self.debuff_data = debuff_data if debuff_data else ('Вина', 'Вы прошли мимо...', 'damage', 0.9)
        
        # Состояния: 'idle', 'waiting_choice', 'quest_active', 'ignored', 'completed'
        self.state = 'idle'
        
        # Таймер игнорирования (1 минута = 60000 мс)
        self.ignore_timer = 60000 
        self.timer_active = False

    def make_choice(self, choice):
        """Обработка выбора игрока: 'help' или 'ignore'"""
        if choice == 'help':
            print(f"Квест принят: найти {self.quest_item_name}")
            self.state = 'quest_active'
            self.timer_active = False # Останавливаем таймер, если вернулись помочь
            return [f"Найдите: {self.quest_item_name}", "Я буду ждать."]
            
        elif choice == 'ignore':
            print("Игрок выбрал игнорировать.")
            self.state = 'ignored'
            self.timer_active = True # Запускаем таймер дебафа
            return ["...", "(Вы проходите мимо)"]

    def complete_quest(self, player, item):
        """Завершение квеста"""
        self.state = 'completed'
        self.image.fill('#00FFFF') # Визуально меняется
        player.inventory.remove_item(item)
        player.souls += 30 # Награда по GDD
        
        print(f"{self.name} отправляется в Чертоги Света.")
        return ["Спасибо...", "Я вспомнил!", "(Он исчезает в свете)"]

    def check_quest_completion(self, player):
        found_item = player.inventory.get_item_by_name(self.quest_item_name)
        if found_item:
            return self.complete_quest(player, found_item)
        else:
            return ["У вас нет того, что мне нужно...", f"Найдите: {self.quest_item_name}"]

    def update(self, dt):
        # Логика таймера дебафа
        if self.state == 'ignored' and self.timer_active:
            self.ignore_timer -= dt * 1000 # dt в секундах
            if self.ignore_timer <= 0:
                self.apply_curse()
                self.timer_active = False 

    def apply_curse(self):
        print(f"!!! НАЛОЖЕН ДЕБАФ ЗА ИГНОРИРОВАНИЕ {self.name} !!!")
        d_name, d_desc, d_stat, d_mod = self.debuff_data
        # Вечный дебаф
        new_debuff = Debuff(d_name, d_desc, d_stat, d_mod, duration=999999)
        self.debuff_manager.apply_debuff(new_debuff)
        self.image.fill('gray') 

class Vendor(pygame.sprite.Sprite):
    def __init__(self, pos, groups, progression_manager_ref, player_ref):
        super().__init__(groups)
        self.image = pygame.Surface((32, 64))
        self.image.fill('green') 
        self.rect = self.image.get_rect(topleft=pos)
        
        self.player = player_ref
        
        # Список товаров (Artifact и Item)
        self.stock = [
            Item("Зелье Свечи", "Восстанавливает 1 свечу", 50, 'Heal_1_Candle'),
            Item("Мешок Душ", "+50 Душ", 100, 'Souls_50'),
            Artifact("Карта: Хаб", "Показывает местность", 'map_hub', 0, cost=50),
            Artifact("Кольцо Силы", "Урон +10%", 'damage_up', 0.1, cost=200) 
        ]
    
    def update(self, dt):
        pass