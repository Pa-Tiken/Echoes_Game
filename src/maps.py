# src/maps.py
from src.settings import TILE_SIZE

# B1 = Забытый Воин
# B2 = Хранитель Забытого (Новый босс)

LEVELS = {
    'hall_hub': [
        'XXXXXXXXXXXXXXXXXXXX',
        'X  2               X', # Вход в Уровень 2
        'X XXX              X',
        'X                  X', 
        'X P   C    T       1', 
        'XXXXXXXXXXXXXXXXXXXX',
    ],
    
    'level_1': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                                                    X',
        'X         I                                          X',
        'X        XXX                                         X',
        'X             M                                      B', # B -> boss_arena_1
        'X     E      XXX           E                       XXX', 
        'X    XXXX                 XXXX                    XXXX',
        'H P         XXXXXX                               XXXXX', 
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    'boss_arena_1': [
        'XXXXXXXXXXXXXXXXXXXX',
        'X                  X',
        'X                  X',
        'X                  X',
        'X                  X',
        'X   P          B   X', # B = Warrior
        '1                  X', 
        'XXXXXXXXXXXXXXXXXXXX',
    ],
    
    'level_2': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                                                      X',
        'X      E        I      E           C                   B', # B -> boss_arena_2
        'X    XXXXXX    XXX    XXXXXX     XXXXX               XXX',
        'X                                                      X',
        'X           XXXXXX                                     X',
        'X                                                      X',
        'X      P                  X                            X', 
        'X   H XXX                 X                            X', 
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],
    
    'boss_arena_2': [
        'XXXXXXXXXXXXXXXXXXXX',
        'X                  X',
        'X                  X',
        'X                  X',
        'X                  X',
        'X   P          K   X', # K = Keeper (Хранитель)
        '2                  X', # Назад в Level 2
        'XXXXXXXXXXXXXXXXXXXX',
    ]
}