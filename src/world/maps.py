# src/world/maps.py
from src.core.settings import TILE_SIZE

# ХАБ: Центральная комната
LEVELS = {
    'hall_hub': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                  F               X', 
        'X  1                            3  X', 
        'X XXX      T   P  C       XXX      X', # <--- ДОБАВИЛ 'P' СЮДА (Рядом с Торговцем и Чекпоинтом)
        'X      XXXXXXXXXXXXXX              X',
        'X              2                   X', 
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],
    
    # --- ВЕТКА 1: ХРАМ (Музыкант, Воин) ---
    'level_1': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                                                      X',
        'H         I                          M                 B', 
        'XXXXX    XXX                        XXX              XXX',
        'X                  E       E                XXX        X', 
        'X               XXXXXXX  XXXXXXX                       X',
        'X    P                                                 X', 
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],
    'boss_arena_1': [
        'XXXXXXXXXXXXXXXXXXXX',
        'X                  X',
        'X                  X',
        'X         B        X', 
        'X                  X',
        'X P                X', 
        '1                  X', 
        'XXXXXXXXXXXXXXXXXXXX',
    ],

    # --- ВЕТКА 2: ПОДЗЕМЕЛЬЕ (Солдат, Хранитель) ---
    'level_2': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X H                                                    X',
        'X XXX                                                  X',
        'X            E               I                         B', 
        'X          XXXXX            XXX                      XXX',
        'X                                                      X',
        'X   P               M                       XXX        X', 
        'X XXXXX            XXX             E                   X',
        'X                                XXXXX                 X',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],
    'boss_arena_2': [
        'XXXXXXXXXXXXXXXXXXXX',
        'X                  X',
        'X         K        X', 
        'X                  X',
        'X                  X',
        'X P                X', 
        '2                  X', 
        'XXXXXXXXXXXXXXXXXXXX',
    ],

    # --- ВЕТКА 3: САДЫ (Садовник, Пустая Душа) ---
    'level_3': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                                                      B', 
        'X                E       SSS       E                 XXX',
        'X H     P       XXX     XXXXX     XXX                  X',
        'X XXX                                        M         X', 
        'X           I                              XXXXX       X',
        'X          XXX             F                           X',
        'X                         XXXX                         X',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],
    'boss_arena_3': [
        'XXXXXXXXXXXXXXXXXXXX',
        'X                  X',
        'X         S        X', 
        'X                  X',
        'X P                X', 
        '3                  X', 
        'XXXXXXXXXXXXXXXXXXXX',
    ],

    # --- ФИНАЛ: СЕРДЦЕ ГОРОДА ---
    'final_arena': [
        'XXXXXXXXXXXXXXXXXXXX',
        'X                  X',
        'X                  X',
        'X         Z        X', 
        'X                  X',
        'X   P              X', 
        'H                  X', 
        'XXXXXXXXXXXXXXXXXXXX',
    ]
}