# src/core/settings.py
import pygame

# --- ОСНОВНЫЕ НАСТРОЙКИ ПРИЛОЖЕНИЯ ---
TITLE = "Echoes of the Forgotten"
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TILE_SIZE = 64

# --- РАЗМЕРЫ ИГРОВОГО МИРА (для камеры) ---
WORLD_WIDTH = 4000
WORLD_HEIGHT = 4000

# --- ЦВЕТОВАЯ ПАЛИТРА ---
COLOR_BG = '#1a1a1a'      # Темно-серый фон
COLOR_GROUND = '#333333'  # Цвет стен/пола (заглушка)
COLOR_PLAYER = '#00ff00'  # Цвет игрока (заглушка)

# --- НАСТРОЙКИ КАМЕРЫ ---
# Границы "коробки" (Camera Box), при выходе за которые камера начинает движение
CAMERA_BORDERS = {
    'left': 400, 'right': 400, 'top': 200, 'bottom': 200,
    'camera_width': 480, 'camera_height': 320
}

# --- ФИЗИКА И ПАРАМЕТРЫ ИГРОКА ---
PLAYER_SPEED = 320
GRAVITY = 0.8
JUMP_FORCE = -16
DASH_SPEED = 600
DASH_DURATION = 0.2
DASH_COOLDOWN = 1.2

# Game Feel (Ощущение игры)
KNOCKBACK_SPEED = 500       # Скорость отбрасывания при получении урона
KNOCKBACK_DURATION = 0.2    # Длительность потери управления при ударе
KNOCKBACK_FORCE_Y = -8      # Подброс вверх при ударе
COYOTE_TIME = 0.15          # Время, когда можно прыгнуть после схода с платформы
JUMP_BUFFER_TIME = 0.15     # Буферизация нажатия прыжка перед приземлением

# Способности (Abilities)
ROLL_SPEED = 400
ROLL_DURATION = 0.4
ROLL_IFRAME_DURATION = 0.3  # Время неуязвимости при перекате
ROLL_COOLDOWN = 0.8

WALL_SLIDE_SPEED = 4        # Скорость скольжения по стене
WALL_JUMP_FORCE_X = 500     # Отталкивание от стены
WALL_JUMP_FORCE_Y = -14     # Прыжок вверх от стены

# --- БОЕВАЯ СИСТЕМА ---
ATTACK_COOLDOWN = 0.4
ATTACK_DAMAGE = 4           # Базовый урон
ATTACK_RANGE_X = 64
ATTACK_RANGE_Y = 64
ATTACK_DURATION = 0.2       # Длительность хитбокса атаки
INVULNERABILITY_DURATION = 800 # Время неуязвимости после урона (мс)

# Магия игрока
MAGIC_COST = 1              # Стоимость выстрела в зарядах Воли
MAGIC_DAMAGE = 10
MAGIC_SPEED = 500
MAGIC_COOLDOWN = 0.8

# --- РЕСУРСЫ (ЗДОРОВЬЕ И ВОЛЯ) ---
STARTING_CANDLES = 3        # Стартовое кол-во свечей (HP баров)
HITS_PER_CANDLE = 2         # Сколько ударов выдерживает одна свеча
MAX_TOTAL_HP = 20           # Абсолютный лимит HP

WILL_MAX_CHARGES = 3        # Максимум зарядов магии/лечения
WILL_REGEN_TIME = 35.0      # Время авто-регенерации заряда (сек)

# --- ИНВЕНТАРЬ ---
INVENTORY_SLOTS = 9

# --- ЭКОНОМИКА И ПРОГРЕССИЯ ---
MAX_STAT_LEVEL = 5          # Макс. уровень прокачки стата
MAX_PLAYER_LEVEL = 15       # Максимальный уровень персонажа
SOUL_COST_BASE = 200        # Базовая стоимость уровня
SOUL_COST_MULTIPLIER = 1.3  # Множитель стоимости (экспоненциальный рост)

DAMAGE_BONUS_PER_LEVEL = 1
HP_BONUS_PER_LEVEL = 1

# Дроп с врагов
DROP_SOULS_MIN = 15
DROP_SOULS_MAX = 50
DROP_COINS_MIN = 5
DROP_COINS_MAX = 30

# --- UI (ИНТЕРФЕЙС) ---
UI_FONT = pygame.font.get_default_font()
UI_FONT_SIZE = 18
# Цвета интерфейса
UI_CANDLE_FULL = '#FFA500'
UI_CANDLE_DIM = '#8B4500'
UI_CANDLE_EMPTY = '#333333'
UI_WILL_FULL = '#00BFFF'
UI_WILL_EMPTY = '#191970'
UI_XP_COLOR = '#4169E1'
UI_BG_COLOR = '#222222'
UI_BORDER_COLOR = '#FFFFFF'
UI_TEXT_COLOR = '#EEEEEE'
UI_SELECTION_COLOR = '#FFD700'
UI_DIALOGUE_BG_COLOR = '#000000'
UI_INVENTORY_BG_COLOR = '#151515'
UI_SLOT_BG = '#444444'
UI_ITEM_BOX_SIZE = 64
UI_PADDING = 10

# --- АУДИО ---
SFX_VOLUME = 0.5
MUSIC_VOLUME = 0.3