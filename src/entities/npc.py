# src/entities/npc.py
import pygame
from src.core.settings import *
from src.systems.debuffs import Debuff 
from src.items.item import Item
from src.items.inventory import Artifact 

# [GDD] БАЗА ДАННЫХ ЗАБЫТЫХ (Полная информация о квестах и диалогах)
NPC_DATA = {
    'mother_son': {
        'name': "Мать и Сын", 'location': "Резонансные Кварталы",
        'dialogue_intro': ["(Мы держимся за руки...)", "(Но я не чувствую тепла.)"],
        'dialogue_quest': ["Наш медальон...", "Он был един."],
        'dialogue_success': ["Тепло... Я люблю тебя, сынок!", "Мы вместе."],
        'quest_item': "Семейный Медальон", 'quest_desc': "Найти: Семейный Медальон",
        'debuff': ('Вечная печаль', 'Урон снижен на 20%', 'damage_up', 0.8),
        'souls_reward': 60
    },
    'musician': {
        'name': "Музыкант", 'location': "Храм Забвения",
        'dialogue_intro': ["(Пальцы помнят ноты...)", "(Но сердце забыло радость...)"],
        'dialogue_quest': ["Найди мои ноты...", "Я должен сыграть."],
        'dialogue_success': ["Музыка... Я чувствую её!", "Спасибо. Я иду в Чертоги."],
        'quest_item': "Забытая Мелодия", 'quest_desc': "Найти: Забытая Мелодия",
        'debuff': ('Немота мира', 'Звуки тише на 50%', 'audio_volume', 0.5),
        'souls_reward': 30
    },
    # ... (остальные данные NPC)
    'soldier': {
        'name': "Солдат", 'location': "Подземелья Воинов",
        'dialogue_intro': ["(Меч тяжел...)", "(Зачем я держу его?)"],
        'dialogue_quest': ["Мой старый значок...", "Он был символом долга."],
        'dialogue_success': ["Долг... Честь... Я вспомнил!", "Моя вахта окончена."],
        'quest_item': "Значок Стража", 'quest_desc': "Найти: Значок Стража",
        'debuff': ('Потерянная защита', 'Враги бьют сильнее', 'defense_down', 1.3),
        'souls_reward': 30
    },
    'gardener': {
        'name': "Садовник", 'location': "Теневые Сады",
        'dialogue_intro': ["(Цветы мертвы...)", "(Почему мне всё равно?)"],
        'dialogue_quest': ["Семена жизни...", "Они должны быть здесь."],
        'dialogue_success': ["Жизнь... Как это прекрасно!", "Я посажу новый сад."],
        'quest_item': "Семена Жизни", 'quest_desc': "Найти: Семена Жизни",
        'debuff': ('Мёртвая земля', '-3 Макс HP, Скорость -15%', 'speed', 0.85),
        'souls_reward': 30
    },
    # ...
}

class ForgottenNPC(pygame.sprite.Sprite):
    def __init__(self, pos, groups, debuff_manager_ref, npc_id="musician"):
        super().__init__(groups)
        self.image = pygame.Surface((32, 64))
        
        # Цветовая кодировка для разных NPC
        colors = {
            'musician': 'purple', 'soldier': 'brown', 'mother_son': 'pink',
            'gardener': 'green', 'scientist': 'cyan', 'teacher': 'orange',
            'healer': 'white', 'grandmother': 'gray', 'monk': 'yellow',
            'worker': 'red'
        }
        self.image.fill(colors.get(npc_id, 'blue'))
            
        self.rect = self.image.get_rect(topleft=pos)
        self.debuff_manager = debuff_manager_ref
        self.npc_id = npc_id
        
        # Загрузка данных из словаря
        data = NPC_DATA.get(npc_id, NPC_DATA['musician'])
        self.name = data['name']
        self.quest_item_name = data['quest_item']
        self.lines_intro = data['dialogue_intro']
        self.lines_quest = data['dialogue_quest']
        self.lines_success = data['dialogue_success']
        self.quest_desc = data['quest_desc']
        self.debuff_data = data['debuff']
        self.souls_reward = data['souls_reward']
        
        self.state = 'idle'
        self.ignore_timer = 60000 # Время до проклятия (если игрок выбрал игнорировать)
        self.timer_active = False

    def interact(self, player):
        """Возвращает линии диалога в зависимости от статуса квеста."""
        if self.state == 'idle': return [self.lines_intro[0], self.lines_intro[1]]
        elif self.state == 'quest_active': return self.check_quest_completion(player)
        elif self.state == 'ignored': return ["...", "(Вы проходите мимо, чувствуя вину)"]
        return []

    def make_choice(self, choice):
        """Обработка выбора игрока в меню (Помочь/Игнорировать)."""
        if choice == 'help':
            print(f"Квест принят: {self.name}")
            self.state = 'quest_active'; self.timer_active = False 
            return self.lines_quest
        elif choice == 'ignore':
            print("Игрок выбрал игнорировать.")
            self.state = 'ignored'; self.timer_active = True 
            return ["...", "(Вы отводите взгляд)"]

    def complete_quest(self, player, item):
        """Завершение квеста: награда, снятие дебафа."""
        self.state = 'completed'
        self.image.fill('#00FFFF') 
        player.inventory.remove_item(item)
        player.souls += self.souls_reward
        player.saved_npcs_count += 1
        
        # Снятие проклятия, если оно было
        d_name = self.debuff_data[0]
        if self.debuff_manager.is_debuff_active(d_name):
            self.debuff_manager.remove_debuff(d_name)

        print(f"{self.name} спасен! (Всего: {player.saved_npcs_count})")
        return self.lines_success

    def check_quest_completion(self, player):
        """Проверяет наличие предмета в инвентаре."""
        found_item = player.inventory.get_item_by_name(self.quest_item_name)
        if found_item: return self.complete_quest(player, found_item)
        else: return ["У вас нет того, что мне нужно...", self.quest_desc]

    def update(self, dt):
        """Таймер игнорирования (накладывает проклятие)."""
        if self.state == 'ignored' and self.timer_active:
            self.ignore_timer -= dt * 1000 
            if self.ignore_timer <= 0: self.apply_curse(); self.timer_active = False 

    def apply_curse(self):
        """Активация дебафа."""
        print(f"!!! НАЛОЖЕН ДЕБАФ: {self.debuff_data[0]} !!!")
        d_name, d_desc, d_stat, d_mod = self.debuff_data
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
        # Ассортимент магазина
        self.stock = [
            Item("Зелье Свечи", "Восст. 1 свечу", 50, 'Heal_1_Candle'),
            Artifact("Кольцо Силы", "Урон +10%", 'damage_up', 0.1, cost=200),
            Item("Карта: Хаб", "Карта местности", 50, 'map_hub')
        ]
        self.is_interacting = False 
    def start_interaction(self): self.is_interacting = True
    def end_interaction(self): self.is_interacting = False
    def update(self, dt): pass