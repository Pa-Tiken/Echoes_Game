# src/world/maps.py
from src.core.settings import TILE_SIZE

# I - Квестовый предмет (Важно!)
# M - Квестовый NPC
LEVELS = {
    'hall_hub': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                                              X',
        'X   T                   C                M     X', 
        'X XXXXX               XXXXX            XXXXX   X',
        'X X 1 X               X 2 X            X 3 X   X',
        'X X   X               X   X            X   X   X',
        'X X   X               X   X            X   X   X',
        'X                   P                          X',
        'X                                              X',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],
    
    # LEVEL 1: Предмет спрятан в начале уровня на возвышенности (требует прыжков)
    'level_1': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X H P        X                                                     X',
        'XXXXX        X                                                     X',
        'X   X      XXXXX                                         B         X',
        'X   X       E  I                                       XXXXX       X', # I здесь на платформе
        'X   XXXXXXXXXXXXX                                    XX     XX     X',
        'X                 X           F                    XX         XX   X',
        'X                 X         XXXXX                XX             XXXX',
        'X       S         X       XX     XX            XX                  X',
        'X    XXXXXXX      X     XX         XX        XX                    X', 
        'X                 X   XX             XX    XX             M        X', # NPC внизу
        'X                 XXXX                 XXXX             XXXXX      X',
        'X                                                                  X', 
        'X                                                                  X',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    'boss_arena_1': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                              X',
        'X                              X',
        'X             B                X',
        'X                              X',
        'X P                            X', 
        '1                              X', 
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    # LEVEL 2: Предмет высоко в труднодоступном месте (нужен double jump)
    'level_2': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X H P         X              I                                     X', # I высоко наверху
        'XXXXXXX       X            XXXXX                                   X',
        'X     X       X                                              B     X',
        'X  E  X       X   XXXXX                                   XXXXX    X',
        'X     X                    F                            XX     X   X',
        'X     X                  XXXXX                        XX       X   X',
        'X     X       X    G                                 XX         X  X',
        'X     X       X  XXXXX                             XX           X  X',
        'X     X       X          X                       XX             X  X',
        'X     X       X          X  M                  XX               X  X',
        'X     X S S S X S S S S S XXXXX S S S S S S S X                 X  X',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    'boss_arena_2': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                              X',
        'X             K                X',
        'X      X             X         X',
        'X                              X',
        'X P                            X',
        '2                              X',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    # LEVEL 3: Предмет в шахте для Wall Jump
    'level_3': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                                            X',
        'X  B                                         X',
        'X XXX               F                        X',
        'X X X             XXXXX                      X',
        'X X X                                        X',
        'X X X    G                   G               X',
        'X X X  XXXXX               XXXXX             X',
        'X X X         X    I    X                    X', # I В узкой шахте (Wall Jump)
        'X X X         X  XXXXX  X                    X',
        'X X X         X         X                    X',
        'X X X         X         X        M           X',
        'X X X         X         X      XXXXX         X',
        'X X X S S S S X S S S S X S S                X',
        'X H P         X         X                    X',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    'boss_arena_3': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                              X',
        'X             S                X',
        'X                              X',
        'X                              X',
        'X P                            X', 
        '3                              X', 
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    'final_arena': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                                  X',
        'X                Z                 X',
        'X                                  X',
        'X   P                              X',
        'H                                  X',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ]
}