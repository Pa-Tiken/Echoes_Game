# src/world/level.py
import pygame
from src.core.settings import *
from src.world.maps import LEVELS
from src.world.objects import Checkpoint, Trap, Transition, Tile
from src.items.item import Item, Pickup 
from src.entities.enemy import FlyingEnemy 
from src.entities.npc import Vendor, ForgottenNPC, NPC_DATA

class Level:
    def __init__(self, game, level_name):
        self.game = game
        self.display_surface = pygame.display.get_surface()
        self.level_name = level_name
        
        # Очистка групп
        self.game.all_sprites.empty()
        self.game.obstacles.empty()
        self.game.enemies.empty()
        self.game.bosses.empty()
        self.game.checkpoints.empty()
        self.game.pickups.empty()
        self.game.traps.empty()
        self.game.transitions.empty() 
        self.game.damage_texts.empty() # Чистим текст тоже

        self.create_map()

    def create_map(self):
        layout = LEVELS.get(self.level_name, LEVELS['hall_hub'])
        rows = len(layout)
        cols = max(len(row) for row in layout) 
        map_width = cols * TILE_SIZE
        map_height = rows * TILE_SIZE
        self.game.all_sprites.set_world_size(map_width, map_height)
        
        # --- ПРОХОД 1: Ищем Игрока (P) ---
        # Нам нужно создать игрока ПЕРВЫМ, чтобы NPC и Враги могли получить ссылку на него
        player_found = False
        for row_index, row in enumerate(layout):
            for col_index, cell in enumerate(row):
                if cell == 'P':
                    x = col_index * TILE_SIZE
                    y = row_index * TILE_SIZE
                    if self.game.player:
                        self.game.player.rect.topleft = (x, y)
                        self.game.player.pos = pygame.math.Vector2(x, y)
                        self.game.all_sprites.add(self.game.player)
                    else:
                        self.game.create_player((x, y))
                    self.game.all_sprites.camera_box.center = (x, y)
                    player_found = True
                    
        # Если игрока нет на карте (баг?), создаем его в 0,0
        if not player_found and not self.game.player:
             self.game.create_player((100, 100))

        # --- ПРОХОД 2: Все остальное ---
        for row_index, row in enumerate(layout):
            for col_index, cell in enumerate(row):
                x = col_index * TILE_SIZE
                y = row_index * TILE_SIZE
                
                obj_uid = f"{self.level_name}_{col_index}_{row_index}"
                is_dead_or_collected = False
                if self.game.player and obj_uid in self.game.player.world_state:
                    is_dead_or_collected = True

                if cell == 'X': self.game.create_tile((x, y))
                # P уже обработан
                elif cell == 'E': self.game.create_enemy((x, y))
                elif cell == 'F': 
                    if self.level_name == 'hall_hub': 
                        Transition((x, y), TILE_SIZE, 'final_arena', [self.game.all_sprites, self.game.transitions])
                    else: 
                        enemy = FlyingEnemy((x, y), [self.game.all_sprites, self.game.enemies], self.game.obstacles, self.game.grant_resources)
                        if self.game.player: enemy.import_player(self.game.player)
                
                elif cell == 'S': 
                    if 'boss' in self.level_name: 
                        if not is_dead_or_collected:
                            self.game.create_boss((x, y), 'empty_soul', uid=obj_uid)
                    else: Trap((x, y), [self.game.all_sprites, self.game.traps], 'spikes')

                elif cell == 'Z': 
                    if not is_dead_or_collected:
                        self.game.create_boss((x, y), 'progenitor', uid=obj_uid)

                elif cell == 'B':
                    if self.level_name == 'level_1': Transition((x, y), TILE_SIZE, 'boss_arena_1', [self.game.all_sprites, self.game.transitions])
                    elif self.level_name == 'boss_arena_1': 
                        if not is_dead_or_collected:
                            self.game.create_boss((x, y), 'warrior', uid=obj_uid)
                    elif self.level_name == 'level_2': Transition((x, y), TILE_SIZE, 'boss_arena_2', [self.game.all_sprites, self.game.transitions])
                    elif self.level_name == 'level_3': Transition((x, y), TILE_SIZE, 'boss_arena_3', [self.game.all_sprites, self.game.transitions])

                elif cell == 'K': 
                    if self.level_name == 'boss_arena_2': 
                        if not is_dead_or_collected:
                            self.game.create_boss((x, y), 'keeper', uid=obj_uid)

                elif cell == 'C': Checkpoint((x, y + TILE_SIZE), [self.game.all_sprites, self.game.checkpoints])
                elif cell == 'T': 
                    # Теперь self.game.player точно существует
                    Vendor((x, y + TILE_SIZE - 64), [self.game.all_sprites], self.game.progression_manager, self.game.player)
                    
                elif cell == 'M': 
                    npc_id = 'musician'
                    if self.level_name == 'level_1': npc_id = 'musician'
                    elif self.level_name == 'level_2': npc_id = 'soldier'
                    elif self.level_name == 'level_3': npc_id = 'gardener'
                    ForgottenNPC((x, y + TILE_SIZE - 64), [self.game.all_sprites], self.game.debuff_manager, npc_id)
                    
                elif cell == 'I': 
                    if not is_dead_or_collected:
                        item_name = "Неизвестно"; item_desc = "..."
                        # Исправляем порядок аргументов Item здесь тоже, если нужно
                        if self.level_name == 'level_1': item_name = "Забытая Мелодия"; item_desc = "Старый лист с нотами"
                        elif self.level_name == 'level_2': item_name = "Значок Стража"; item_desc = "Старый военный жетон"
                        elif self.level_name == 'level_3': item_name = "Семена Жизни"; item_desc = "Светящиеся семена"
                        
                        quest_item = Item(item_name, item_desc, 0, "Quest")
                        Pickup((x + TILE_SIZE//2, y + TILE_SIZE//2), [self.game.all_sprites, self.game.pickups], quest_item, uid=obj_uid)

                elif cell == '1': Transition((x, y), TILE_SIZE, 'level_1', [self.game.all_sprites, self.game.transitions])
                elif cell == '2': Transition((x, y), TILE_SIZE, 'level_2', [self.game.all_sprites, self.game.transitions])
                elif cell == '3': Transition((x, y), TILE_SIZE, 'level_3', [self.game.all_sprites, self.game.transitions])
                elif cell == 'H': Transition((x, y), TILE_SIZE, 'hall_hub', [self.game.all_sprites, self.game.transitions])

                elif cell == 'G':
                    from src.entities.enemy import ShieldEnemy
                    enemy = ShieldEnemy((x, y), [self.game.all_sprites, self.game.enemies], 
                                       self.game.obstacles, self.game.grant_resources, 
                                       self.game.audio_manager, self.game.trigger_shake)
                    if self.game.player:
                        enemy.import_player(self.game.player)

    def run(self):
        if self.game.player:
            hit_door = pygame.sprite.spritecollideany(self.game.player, self.game.transitions)
            if hit_door:
                print(f"Переход в локацию: {hit_door.target_level}")
                self.game.change_level(hit_door.target_level)