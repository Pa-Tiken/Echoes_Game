# src/level.py
import pygame
from src.settings import *
from src.maps import LEVELS
from src.player import Player
from src.npc import Vendor, ForgottenNPC 
from src.checkpoint import Checkpoint
from src.item import Item, Pickup 
from src.enemy import Enemy 
from src.boss import Boss 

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
                
                # --- ЛОГИКА БОССОВ ---
                elif cell == 'B':
                    if self.level_name == 'boss_arena_1':
                        # Создаем Воина (type='warrior')
                        self.game.create_boss((x, y), 'warrior')
                    elif self.level_name == 'level_1':
                        Transition((x, y), TILE_SIZE, 'boss_arena_1', [self.game.all_sprites, self.transitions])
                    elif self.level_name == 'level_2': # Дверь в конце уровня 2
                        Transition((x, y), TILE_SIZE, 'boss_arena_2', [self.game.all_sprites, self.transitions])

                elif cell == 'K': # K = Keeper (Хранитель)
                    if self.level_name == 'boss_arena_2':
                        self.game.create_boss((x, y), 'keeper')

                elif cell == 'C':
                    Checkpoint((x, y + TILE_SIZE), [self.game.all_sprites, self.game.checkpoints])
                elif cell == 'T':
                    Vendor((x, y + TILE_SIZE - 64), [self.game.all_sprites], self.game.progression_manager, self.game.player)
                elif cell == 'M': 
                    ForgottenNPC(
                        pos=(x, y + TILE_SIZE - 64), 
                        groups=[self.game.all_sprites], 
                        debuff_manager_ref=self.game.debuff_manager,
                        name="Музыкант",          
                        quest_item_name="Забытая Мелодия" 
                    )
                elif cell == 'I': 
                    quest_item = Item("Забытая Мелодия", "Старый лист с нотами", 0, "Quest")
                    Pickup((x + TILE_SIZE//2, y + TILE_SIZE//2), 
                           [self.game.all_sprites, self.game.pickups], 
                           quest_item)

                # --- ДВЕРИ ---
                elif cell == '1':
                    target = 'level_1'
                    Transition((x, y), TILE_SIZE, target, [self.game.all_sprites, self.transitions])
                elif cell == '2':
                    target = 'level_2'
                    Transition((x, y), TILE_SIZE, target, [self.game.all_sprites, self.transitions])
                elif cell == 'H':
                    Transition((x, y), TILE_SIZE, 'hall_hub', [self.game.all_sprites, self.transitions])

    def run(self):
        hit_door = pygame.sprite.spritecollideany(self.game.player, self.transitions)
        if hit_door:
            print(f"Переход в локацию: {hit_door.target_level}")
            self.game.change_level(hit_door.target_level)