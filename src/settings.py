# src/settings.py

# Параметры экрана
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
TILE_SIZE = 64
FPS = 60
TITLE = "Echoes of the Forgotten"

# Цвета (Временные, для прототипа)
COLOR_BG = '#1a1a2e'      # Темно-синий, готический
COLOR_PLAYER = '#e94560'  # Контрастный для героя
COLOR_GROUND = '#16213e'  # Цвет платформ

# Физика и Геймплей (Настройка под GDD)
GRAVITY = 0.8
PLAYER_SPEED = 300       # Пикселей в секунду (важно для dt)
JUMP_FORCE = -16
DASH_SPEED = 600
DASH_DURATION = 0.5      # (из GDD: Dash-рывок)
INVULNERABILITY_DURATION = 1.0  # Время мигания после получения урона
WILL_ACCUMULATION_TIME = 45.0  # (из GDD: 45 сек для полного накопления)
WILL_MAX_CHARGES = 1          # Начальный максимальный заряд
WILL_HEAL_AMOUNT = 1          # Восстановление одной свечи до Full

INVENTORY_SLOTS = 9         # 3x3 = 9 слотов
INVENTORY_ROWS = 3
INVENTORY_COLS = 3

# Боевые характеристики
MAX_CANDLES = 3
ATTACK_COOLDOWN = 0.4
PLAYER_DAMAGE = 1       # Урон от легкого меча (стартовый)
ATTACK_RANGE_X = 50     # Длина хитбокса
ATTACK_RANGE_Y = 32     # Высота хитбокса
ATTACK_DURATION = 0.15  # Время жизни хитбокса (должно быть меньше ATTACK_COOLDOWN)

# --- ПРОГРЕССИЯ ---
SOUL_COST_BASE = 50           # Начальная стоимость первого улучшения
SOUL_COST_MULTIPLIER = 1.5    # Множитель стоимости
MAX_LEVEL_STAT = 5            # Максимальный уровень каждого параметра (Урон, HP)
DAMAGE_BONUS_PER_LEVEL = 1    # Бонус к урону за уровень
HP_BONUS_PER_LEVEL = 1        # Бонус к HP за уровень (1 свеча)

COLOR_VENDOR = 'green' # Цвет для NPC-Продавца

# --- ТОВАРЫ (CONSUMABLES) ---
ITEM_POTION = {
    'name': 'Зелье Памяти',
    'cost': 25, 
    'effect': 'Heal_1_Candle', 
    'description': 'Восстанавливает одну Свечу Памяти.'
}

ITEM_SOUL_JAR = {
    'name': 'Банка с Душами',
    'cost': 50,
    'effect': 'Souls_50',
    'description': 'Содержит 50 Душ.'
}

# Слои отрисовки (чтобы декор не перекрывал игрока)
LAYERS = {
    'bg': 0,
    'ground': 1,
    'main': 2,    # Игрок и враги
    'foreground': 3
}

# --- МИР И КАМЕРА ---
WORLD_WIDTH = 2560  # Например, два экрана в ширину
WORLD_HEIGHT = 1440 # Например, два экрана в высоту