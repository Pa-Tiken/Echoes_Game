# src/maps.py
from src.core.settings import TILE_SIZE

# V = Победный Артефакт (Victory Item)

LEVELS = {
    'hall_hub': [
        'XXXXXXXXXXXXXXXXXXXX',
        'X  2               X', 
        'X XXX              X',
        'X                  X', 
        'X P   C    T       1', 
        'XXXXXXXXXXXXXXXXXXXX',
    ],
    
    'level_1': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                                                    X',
        'X         I                                          X',
        'X        XXX           F                             X',
        'X             M                                      B', 
        'X     E      XXX           E                       XXX', 
        'X    XXXX                 XXXX                    XXXX',
        'H P         XXXXXX   SSS                       SSSXXXX',
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],

    'boss_arena_1': [
        'XXXXXXXXXXXXXXXXXXXX',
        'X                  X',
        'X                  X',
        'X                  X',
        'X                  X',
        'X   P          B   X', 
        '1                  X', 
        'XXXXXXXXXXXXXXXXXXXX',
    ],
    
    'level_2': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                                                      X',
        'X      E        I      E           C                   B', 
        'X    XXXXXX    XXX    XXXXXX     XXXXX               XXX',
        'X                                         XXXXXX       X',
        'X           XXXXXX                 F                   X',
        'X                                                      X',
        'X      P                  X      SSSS                  X',
        'X   H XXX                 X                            X', 
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ],
    
    'boss_arena_2': [
        'XXXXXXXXXXXXXXXXXXXX',
        'X                  X',
        'X                  X',
        'X                  X',
        'X                  X',
        'X   P          K   X', 
        '3                  X', # '3' ведет в Финальную Комнату
        'XXXXXXXXXXXXXXXXXXXX',
    ],

    # НОВАЯ ЛОКАЦИЯ: Требует Рывок (Dash)
    'victory_chamber': [
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
        'X                                  X',
        'X                                  X',
        'X      C                           X',
        'X     XXX                          X',
        'X                                  X',
        'X P          F                     X', # F - враг, чтобы не скучно было
        'XXXX      XXXXXXX      XXXXXXXXXXXXX', # Пропасть
        'X        SXXXXXXXS    S            X', # Шипы внизу
        'X         XXXXXXX      X     V     X', # V - Победа
        'X2                     XXXXXXXXXXXXX', # 2 - Назад (если упал)
        'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    ]
}