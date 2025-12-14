# src/level.py
import pygame
from src.core.settings import *
from src.world.maps import LEVELS
from src.entities.player import Player
from src.entities.npc import Vendor, ForgottenNPC 
from src.world.checkpoint import Checkpoint
from src.items.item import Item, Pickup 
from src.entities.enemy import Enemy, FlyingEnemy 
from src.entities.boss import Boss 
from src.world.traps import Trap 

class Transition(pygame.sprite.Sprite):
    def __init__(self, pos, size, target_level, groups):
        super().__init__(groups)
        self.image = pygame.Surface((size, size))
        self.image.fill('blue')
        self.image.set_alpha(100) 
        self.rect = self.image.get_rect(topleft=pos)
        self.target_level = target_level

class Level:
    def __init__(self, game, level_name):
        self.game = game
        self.display_surface = pygame.display.get_surface()
        self.level_name = level_name
        
        self.game.all_sprites.empty()
        self.game.obstacles.empty()
        self.game.enemies.empty()
        self.game.bosses.empty()
        self.game.checkpoints.empty()
        self.game.pickups.empty()
        self.game.traps.empty() # Не забываем чистить ловушки
        self.transitions = pygame.sprite.Group() 

        self.create_map()

    def create_map(self):
        layout = LEVELS.get(self.level_name, LEVELS['hall_hub'])
        
        rows = len(layout)
        cols = max(len(row) for row in layout) 
        map_width = cols * TILE_SIZE
        map_height = rows * TILE_SIZE
        
        self.game.all_sprites.set_world_size(map_width, map_height)
        
        for row_index, row in enumerate(layout):
            for col_index, cell in enumerate(row):
                x = col_index * TILE_SIZE
                y = row_index * TILE_SIZE
                
                if cell == 'X':
                    self.game.create_tile((x, y))
                elif cell == 'P':
                    if self.game.player:
                        self.game.player.rect.topleft = (x, y)
                        self.game.player.pos = pygame.math.Vector2(x, y)
                        self.game.all_sprites.add(self.game.player)
                        self.game.all_sprites.camera_box.center = self.game.player.rect.center
                    else:
                        self.game.create_player((x, y))
                        self.game.all_sprites.camera_box.center = (x, y)
                        
                elif cell == 'E':
                    self.game.create_enemy((x, y))
                elif cell == 'F': 
                    enemy = FlyingEnemy((x, y), [self.game.all_sprites, self.game.enemies], self.game.obstacles, self.game.grant_resources)
                    if self.game.player: enemy.import_player(self.game.player)
                
                elif cell == 'S': 
                    Trap((x, y), [self.game.all_sprites, self.game.traps], 'spikes')

                # --- ФИНАЛЬНЫЙ ПРЕДМЕТ ---
                elif cell == 'V':
                    # Создаем особый предмет с эффектом WIN_GAME
                    win_item = Item("Сердце Забытого", "Конец Демо-версии", 0, "WIN_GAME")
                    # Используем Pickup но визуально можно сделать его другим цветом потом
                    Pickup((x + TILE_SIZE//2, y + TILE_SIZE//2), 
                           [self.game.all_sprites, self.game.pickups], 
                           win_item, item_type='victory') # Тип victory

                elif cell == 'B':
                    if self.level_name == 'boss_arena_1':
                        self.game.create_boss((x, y), 'warrior')
                    elif self.level_name == 'level_1':
                        Transition((x, y), TILE_SIZE, 'boss_arena_1', [self.game.all_sprites, self.transitions])
                    elif self.level_name == 'level_2': 
                        Transition((x, y), TILE_SIZE, 'boss_arena_2', [self.game.all_sprites, self.transitions])

                elif cell == 'K': 
                    if self.level_name == 'boss_arena_2':
                        self.game.create_boss((x, y), 'keeper')

                elif cell == 'C':
                    Checkpoint((x, y + TILE_SIZE), [self.game.all_sprites, self.game.checkpoints])
                elif cell == 'T':
                    Vendor((x, y + TILE_SIZE - 64), [self.game.all_sprites], self.game.progression_manager, self.game.player)
                elif cell == 'M': 
                    ForgottenNPC((x, y + TILE_SIZE - 64), [self.game.all_sprites], self.game.debuff_manager, "Музыкант", "Забытая Мелодия")
                elif cell == 'I': 
                    quest_item = Item("Забытая Мелодия", "Старый лист с нотами", 0, "Quest")
                    Pickup((x + TILE_SIZE//2, y + TILE_SIZE//2), [self.game.all_sprites, self.game.pickups], quest_item)

                # --- ПЕРЕХОДЫ ---
                elif cell == '1':
                    Transition((x, y), TILE_SIZE, 'level_1', [self.game.all_sprites, self.transitions])
                elif cell == '2':
                    # Из финала можно вернуться в level_2, если упал
                    target = 'level_2' if self.level_name == 'victory_chamber' else 'level_2'
                    Transition((x, y), TILE_SIZE, target, [self.game.all_sprites, self.transitions])
                elif cell == '3': # Переход в финал
                    Transition((x, y), TILE_SIZE, 'victory_chamber', [self.game.all_sprites, self.transitions])
                elif cell == 'H':
                    Transition((x, y), TILE_SIZE, 'hall_hub', [self.game.all_sprites, self.transitions])

    def run(self):
        hit_door = pygame.sprite.spritecollideany(self.game.player, self.transitions)
        if hit_door:
            print(f"Переход в локацию: {hit_door.target_level}")
            self.game.change_level(hit_door.target_level)