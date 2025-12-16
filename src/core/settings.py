# src/core/settings.py
import pygame

# --- ОСНОВНЫЕ ---
TITLE = "Echoes of the Forgotten"
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TILE_SIZE = 64

# --- РАЗМЕРЫ МИРА ---
WORLD_WIDTH = 4000
WORLD_HEIGHT = 4000

# --- ЦВЕТА ИГРЫ ---
COLOR_BG = '#1a1a1a'
COLOR_GROUND = '#333333'
COLOR_PLAYER = '#00ff00'

# --- КАМЕРА ---
CAMERA_BORDERS = {
    'left': 400, 'right': 400, 'top': 200, 'bottom': 200,
    'camera_width': 480, 'camera_height': 320
}

# --- ИГРОК ---
PLAYER_SPEED = 320         # [БАЛАНС] Чуть быстрее (было 300)
GRAVITY = 0.8
JUMP_FORCE = -16
DASH_SPEED = 600
DASH_DURATION = 0.2
DASH_COOLDOWN = 1.2        # [БАЛАНС] Кулдаун снижен (был 1.5)

# Game Feel
KNOCKBACK_SPEED = 500       
KNOCKBACK_DURATION = 0.2    
KNOCKBACK_FORCE_Y = -8      
COYOTE_TIME = 0.15      
JUMP_BUFFER_TIME = 0.15 

# Abilities
ROLL_SPEED = 400
ROLL_DURATION = 0.4        
ROLL_IFRAME_DURATION = 0.3 
ROLL_COOLDOWN = 0.8

WALL_SLIDE_SPEED = 4      
WALL_JUMP_FORCE_X = 500   
WALL_JUMP_FORCE_Y = -14   

# --- БОЙ ---
ATTACK_COOLDOWN = 0.4
ATTACK_DAMAGE = 4          # [БАЛАНС] Базовый урон мечом выше (был 3)
ATTACK_RANGE_X = 64
ATTACK_RANGE_Y = 64
ATTACK_DURATION = 0.2
INVULNERABILITY_DURATION = 800 # [БАЛАНС] Окно неуязвимости меньше (было 1000)

# [БАЛАНС] Магия игрока
MAGIC_COST = 1          
MAGIC_DAMAGE = 10       # [БАЛАНС] Сила магии удвоена (было 5)
MAGIC_SPEED = 500       
MAGIC_COOLDOWN = 0.8    # [БАЛАНС] Но стрелять можно реже (было 0.5)

# --- ЗДОРОВЬЕ И ВОЛЯ ---
STARTING_CANDLES = 3      
HITS_PER_CANDLE = 2       
MAX_TOTAL_HP = 20 

WILL_MAX_CHARGES = 3
WILL_REGEN_TIME = 35.0     # [БАЛАНС] Восстановление быстрее (было 45.0)

# --- ИНВЕНТАРЬ ---
INVENTORY_SLOTS = 9 

# --- ЭКОНОМИКА ---
DAMAGE_BONUS_PER_LEVEL = 1 
HP_BONUS_PER_LEVEL = 1
MAX_LEVEL_STAT = 10
SOUL_COST_BASE = 150       # [БАЛАНС] Начальная цена выше (было 100)
SOUL_COST_MULTIPLIER = 1.2 # [БАЛАНС] Прогрессия цены круче (было 1.15)

DROP_SOULS_MIN = 15
DROP_SOULS_MAX = 50
DROP_COINS_MIN = 5
DROP_COINS_MAX = 30

# --- UI ---
UI_FONT = pygame.font.get_default_font() 
UI_FONT_SIZE = 18
UI_CANDLE_FULL = '#FFA500' 
UI_CANDLE_DIM = '#8B4500'  
UI_CANDLE_EMPTY = '#333333' 
UI_WILL_FULL = '#00BFFF'   
UI_WILL_EMPTY = '#191970'  
UI_BG_COLOR = '#222222'
UI_BORDER_COLOR = '#FFFFFF'
UI_TEXT_COLOR = '#EEEEEE'
UI_SELECTION_COLOR = '#FFD700' 
UI_DIALOGUE_BG_COLOR = '#000000'
UI_DIALOGUE_BORDER_COLOR = '#FFFFFF'
UI_DIALOGUE_HEIGHT = 150
UI_INVENTORY_BG_COLOR = '#151515'
UI_SLOT_BG = '#444444'
UI_ITEM_BOX_SIZE = 64 
UI_PADDING = 10

# --- АУДИО ---
SFX_VOLUME = 0.5
MUSIC_VOLUME = 0.3