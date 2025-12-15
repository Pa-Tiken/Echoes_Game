# src/items/weapon.py
import pygame
from src.core.settings import *

class Weapon:
    def __init__(self, name, w_type, base_damage_mult, cooldown, range_rect_size, color):
        self.name = name
        self.type = w_type # 'light', 'medium', 'heavy'
        
        # Статы из GDD
        self.base_damage_mult = base_damage_mult
        self.cooldown = cooldown
        self.range_size = range_rect_size # (width, height)
        self.color = color
        
        # Прокачка
        self.level = 0
        self.max_level = 5
        
    def get_damage_modifier(self):
        # [GDD] +10% урона за уровень
        return self.base_damage_mult * (1 + 0.1 * self.level)

    def get_display_name(self):
        lvl_str = f"+{self.level}" if self.level > 0 else ""
        return f"{self.name} {lvl_str}"

    def upgrade(self):
        if self.level < self.max_level:
            self.level += 1
            return True
        return False

# --- ПРЕСЕТЫ ОРУЖИЯ (Согласно GDD) ---
# Light: Быстрое (0.3с), Малый урон (0.9x), Малая дальность
WEAPON_DAGGER = Weapon(
    name="Старый Кинжал",
    w_type="light",
    base_damage_mult=0.9,
    cooldown=0.3, 
    range_rect_size=(48, 48), # Чуть меньше тайла
    color='#00FF00' # Зеленый след
)

# Medium: Среднее (0.5с), Норм урон (1.2x), Средняя дальность
WEAPON_SWORD = Weapon(
    name="Ржавый Меч",
    w_type="medium",
    base_damage_mult=1.2,
    cooldown=0.5,
    range_rect_size=(80, 80), # Чуть больше тайла
    color='#FFFFFF' # Белый след
)

# Heavy: Медленное (0.9с), Огромный урон (2.0x), Большая дальность
WEAPON_AXE = Weapon(
    name="Тяжелый Топор",
    w_type="heavy",
    base_damage_mult=2.0,
    cooldown=0.9,
    range_rect_size=(110, 110), # Почти 2 тайла
    color='#FF0000' # Красный след
)