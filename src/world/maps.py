# src/world/maps.py
from src.core.settings import TILE_SIZE

# ОБОЗНАЧЕНИЯ:
# X - Стена/Пол
# P - Игрок (Точка входа)
# E - Враг (Наземный)
# F - Враг (Летающий)
# G - Страж со щитом (Shield Guardian) [НОВОЕ]
# B - Босс / Переход к боссу
# C - Чекпоинт
# T - Торговец
# M - NPC
# I - Предмет
# S - Шипы
# H - Выход в Хаб
# 1, 2, 3 - Переходы между уровнями

LEVELS = {
    # --- ХАБ ---
    'hall_hub': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                                      X',
        'X                                      X',
        'X              F                       X',
        'X            XXXXX                     X',
        'X           X     X                    X',
        'X   1      X       X       3           X',
        'X XXXXX    T   P   C     XXXXX         X', 
        'X      X XXXXXXXXXXXXXXX X             X',
        'X      X               X X             X',
        'X              2                       X', 
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],
    
    # --- УРОВЕНЬ 1: ХРАМ ---
    'level_1': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                                                              X',
        'H                                                              B', 
        'XXXXX                                                       XXXX',
        'X       E                                                      X',
        'X     XXXXX                                            XXXX    X',
        'X               F                                              X',
        'X            XXXXXXX                            XXXX           X',
        'X                                          E                   X',
        'X    P                  S               XXXXXXX                X',
        'X  XXXXX    XXXXX     XXXXX                                    X',
        'X                                   F              M           X', 
        'X                         G      XXXXXXX         XXXXX         X', # E заменен на G
        'X                       XXXXX    X                             X',
        'X           I                    X                             X', 
        'X         XXXXX                  X                             X',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    'boss_arena_1': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                          X',
        'X                          X',
        'X         B                X', 
        'X                          X',
        'X P                        X', 
        '1                          X', 
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    # --- УРОВЕНЬ 2: ПОДЗЕМЕЛЬЕ ---
    'level_2': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X H                                                X',
        'X XXX                                              X',
        'X   X                                              B',
        'X   X        E       G                             X', # E заменен на G
        'X   XXXXXXXXXXXX   XXXX                            X',
        'X              X   X            I                  X', 
        'X   P          X   X    XXXXXXXXXXXXXXXX           X',
        'X XXXXX        X   X                   X           X',
        'X       S    E     X        M          X     G     X', # E заменен на G
        'X      XXXXXXXXXXXXX      XXXXX        XXXXXXXXXXXXX',
        'X                  X                   X           X',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    'boss_arena_2': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                          X',
        'X         K                X', 
        'X     X       X      X     X', 
        'X                          X',
        'X P                        X', 
        '2                          X', 
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    # --- УРОВЕНЬ 3: САДЫ ---
    'level_3': [
        'XXXXXXXXXXXX',
        'X     B    X', 
        'X    XXX   X',
        'X    X X   X',
        'X    X X   X',
        'X    X X   X',
        'X    X X   X',
        'X    X X   X',
        'X  F   X   X',
        'X      X   X',
        'XXXXXXXX   XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X      F             G           S             X', # E заменен на G
        'X    XXXX     XXXXXXXXXXXX     XXXXX           X',
        'X      M                                       X', 
        'X    XXXXX           I                         X',
        'X                  XXXXX                       X',
        'X H     P                                      X',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    'boss_arena_3': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                          X',
        'X         S                X', 
        'X                          X',
        'X   X            X     X   X', 
        'X P                        X', 
        '3                          X', 
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    'final_arena': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                              X',
        'X              Z               X', 
        'X                              X',
        'X   P                          X',
        'H                              X',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ]
}