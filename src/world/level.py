# src/world/level.py
import pygame
from src.core.settings import *
from src.world.maps import LEVELS
from src.world.objects import Bonfire, Trap, Transition, Tile
from src.items.item import Item, Pickup 
from src.entities.enemy import FlyingEnemy 
from src.entities.npc import Vendor, ForgottenNPC

class Level:
    """Парсер карт и спавнер объектов."""
    def __init__(self, game, level_name):
        self.game = game
        self.display_surface = pygame.display.get_surface()
        self.level_name = level_name
        
        # Очистка всех групп спрайтов перед загрузкой нового уровня
        self.game.all_sprites.empty(); self.game.obstacles.empty(); self.game.enemies.empty()
        self.game.bosses.empty(); self.game.checkpoints.empty(); self.game.pickups.empty()
        self.game.traps.empty(); self.game.transitions.empty(); self.game.damage_texts.empty()
        
        self.create_map()

    def create_map(self):
        # Получаем структуру уровня из словаря LEVELS (или грузим хаб по умолчанию)
        layout = LEVELS.get(self.level_name, LEVELS['hall_hub'])
        rows = len(layout); cols = max(len(row) for row in layout) 
        
        # Устанавливаем размеры мира для камеры
        self.game.all_sprites.set_world_size(cols * TILE_SIZE, rows * TILE_SIZE)
        
        # Парсинг карты (строка за строкой)
        for r, row in enumerate(layout):
            for c, cell in enumerate(row):
                x, y = c * TILE_SIZE, r * TILE_SIZE
                # Уникальный ID для объекта (для системы сохранений)
                uid = f"{self.level_name}_{c}_{r}"
                enemy_uid = f"enemy_{uid}"
                
                # --- ИГРОК ---
                if cell == 'P':
                    if self.game.player:
                        self.game.player.rect.topleft = (x, y)
                        self.game.player.pos = pygame.math.Vector2(x, y)
                        self.game.all_sprites.add(self.game.player)
                    else: 
                        self.game.create_player((x, y))
                    # Центрируем камеру сразу
                    self.game.all_sprites.center_target_camera(self.game.player if self.game.player else self.game.all_sprites)

                # --- ОБЪЕКТЫ ---
                elif cell == 'X': self.game.create_tile((x, y))
                elif cell == 'E': # Наземный враг (с проверкой на смерть)
                    if self.game.player and enemy_uid not in self.game.player.world_state:
                        self.game.create_enemy((x, y), uid=enemy_uid)
                    elif not self.game.player:
                         self.game.create_enemy((x, y), uid=enemy_uid)
                         
                elif cell == 'F': # Летающий враг
                    if self.game.player and enemy_uid not in self.game.player.world_state:
                        enemy = FlyingEnemy((x, y), [self.game.all_sprites, self.game.enemies], self.game.obstacles, self.game.grant_resources, self.game.audio_manager, self.game.trigger_shake, uid=enemy_uid)
                        if self.game.player: enemy.import_player(self.game.player)
                    elif not self.game.player:
                        enemy = FlyingEnemy((x, y), [self.game.all_sprites, self.game.enemies], self.game.obstacles, self.game.grant_resources, self.game.audio_manager, self.game.trigger_shake, uid=enemy_uid)
                        
                elif cell == 'S': # Шипы или Босс-душа
                    if 'boss' in self.level_name: 
                        self.game.create_boss((x, y), 'empty_soul', uid=uid)
                    else: Trap((x, y), [self.game.all_sprites, self.game.traps], 'spikes')
                elif cell == 'C': Bonfire((x, y + TILE_SIZE), [self.game.all_sprites, self.game.checkpoints])
                elif cell == 'T': Vendor((x, y + TILE_SIZE - 64), [self.game.all_sprites], self.game.progression_manager, self.game.player)
                
                # --- ПЕРЕХОДЫ ---
                elif cell == '1': Transition((x, y), TILE_SIZE, 'level_1', [self.game.all_sprites, self.game.transitions])
                elif cell == '2': Transition((x, y), TILE_SIZE, 'level_2', [self.game.all_sprites, self.game.transitions])
                elif cell == '3': Transition((x, y), TILE_SIZE, 'level_3', [self.game.all_sprites, self.game.transitions])
                elif cell == 'H': Transition((x, y), TILE_SIZE, 'hall_hub', [self.game.all_sprites, self.game.transitions])
                
                # --- УНИКАЛЬНЫЕ ВРАГИ ---
                elif cell == 'G': # Страж со щитом
                    if self.game.player and enemy_uid not in self.game.player.world_state:
                        from src.entities.enemy import ShieldEnemy
                        enemy = ShieldEnemy((x, y), [self.game.all_sprites, self.game.enemies], self.game.obstacles, self.game.grant_resources, self.game.audio_manager, self.game.trigger_shake, uid=enemy_uid)
                        if self.game.player: enemy.import_player(self.game.player)
                    elif not self.game.player:
                         from src.entities.enemy import ShieldEnemy
                         enemy = ShieldEnemy((x, y), [self.game.all_sprites, self.game.enemies], self.game.obstacles, self.game.grant_resources, self.game.audio_manager, self.game.trigger_shake, uid=enemy_uid)

                # --- БОССЫ ---
                elif cell == 'B':
                    if self.level_name == 'level_1': Transition((x, y), TILE_SIZE, 'boss_arena_1', [self.game.all_sprites, self.game.transitions])
                    elif self.level_name == 'boss_arena_1': self.game.create_boss((x, y), 'warrior', uid=uid)
                    elif self.level_name == 'level_2': Transition((x, y), TILE_SIZE, 'boss_arena_2', [self.game.all_sprites, self.game.transitions])
                    elif self.level_name == 'level_3': Transition((x, y), TILE_SIZE, 'boss_arena_3', [self.game.all_sprites, self.game.transitions])
                
                elif cell == 'K': self.game.create_boss((x, y), 'keeper', uid=uid)
                elif cell == 'Z': self.game.create_boss((x, y), 'progenitor', uid=uid)
                
                # --- NPC ---
                elif cell == 'M':
                    npc_id = {'level_1': 'musician', 'level_2': 'soldier', 'level_3': 'gardener'}.get(self.level_name, 'musician')
                    ForgottenNPC((x, y + TILE_SIZE - 64), [self.game.all_sprites], self.game.debuff_manager, npc_id)
                
                # --- КВЕСТОВЫЕ ПРЕДМЕТЫ ---
                elif cell == 'I' and uid not in self.game.player.world_state:
                    item_map = {
                        'level_1': ('Забытая Мелодия', 'Музыка для души'),
                        'level_2': ('Значок Стража', 'Знак доблести'),
                        'level_3': ('Семена Жизни', 'Надежда на жизнь')
                    }
                    if self.level_name in item_map:
                        name, desc = item_map[self.level_name]
                        Pickup((x+32, y+32), [self.game.all_sprites, self.game.pickups], Item(name, desc, 0, "Quest"), uid=uid)

    def run(self):
        """Проверка переходов на другие уровни."""
        if self.game.player:
            hit_door = pygame.sprite.spritecollideany(self.game.player, self.game.transitions)
            if hit_door: self.game.change_level(hit_door.target_level)