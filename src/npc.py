# src/npc.py
import pygame
from src.settings import *

class EmptyNPC(pygame.sprite.Sprite):
    def __init__(self, pos, groups, debuff_manager_ref):
        super().__init__(groups)
        self.image = pygame.Surface((32, 64))
        self.image.fill('purple') # Пурпурный цвет для NPC
        self.rect = self.image.get_rect(topleft=pos)
        
        self.debuff_manager = debuff_manager_ref
        self.is_quest_completed = False
        
    def interact(self, player):
        """Начало квеста или диалога."""
        print("NPC: Здравствуй, ты помнишь меня?")

    def ignore(self):
        """Игрок проигнорировал NPC (например, отошел слишком далеко)."""
        if not self.is_quest_completed:
            # Дебаф за игнорирование первого NPC из GDD - 'Apathy'
            self.debuff_manager.apply_debuff('Apathy') 
            self.is_quest_completed = True # Считаем, что решение принято
            print("NPC: Ты прошел мимо... Я чувствую пустоту.")