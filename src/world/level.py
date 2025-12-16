# src/world/level.py
import pygame
from src.core.settings import *
from src.world.maps import LEVELS
from src.world.objects import Bonfire, Trap, Transition, Tile
from src.items.item import Item, Pickup 
from src.entities.enemy import FlyingEnemy 
from src.entities.npc import Vendor, ForgottenNPC, NPC_DATA

class Level:
    def __init__(self, game, level_name):
        self.game = game
        self.display_surface = pygame.display.get_surface()
        self.level_name = level_name
        self.game.all_sprites.empty(); self.game.obstacles.empty(); self.game.enemies.empty()
        self.game.bosses.empty(); self.game.checkpoints.empty(); self.game.pickups.empty()
        self.game.traps.empty(); self.game.transitions.empty(); self.game.damage_texts.empty()
        self.create_map()

    def create_map(self):
        layout = LEVELS.get(self.level_name, LEVELS['hall_hub'])
        rows = len(layout); cols = max(len(row) for row in layout) 
        self.game.all_sprites.set_world_size(cols * TILE_SIZE, rows * TILE_SIZE)
        
        # Проход 1: Игрок
        for r, row in enumerate(layout):
            for c, cell in enumerate(row):
                if cell == 'P':
                    x, y = c * TILE_SIZE, r * TILE_SIZE
                    if self.game.player:
                        self.game.player.rect.topleft = (x, y)
                        self.game.player.pos = pygame.math.Vector2(x, y)
                        self.game.all_sprites.add(self.game.player)
                    else: self.game.create_player((x, y))
                    self.game.all_sprites.camera_box.center = (x, y)

        # Проход 2: Объекты
        for r, row in enumerate(layout):
            for c, cell in enumerate(row):
                x, y = c * TILE_SIZE, r * TILE_SIZE
                uid = f"{self.level_name}_{c}_{r}"
                
                if cell == 'X': self.game.create_tile((x, y))
                elif cell == 'E': self.game.create_enemy((x, y))
                elif cell == 'F': 
                    if self.level_name == 'hall_hub': Transition((x, y), TILE_SIZE, 'final_arena', [self.game.all_sprites, self.game.transitions])
                    else: 
                        enemy = FlyingEnemy((x, y), [self.game.all_sprites, self.game.enemies], self.game.obstacles, self.game.grant_resources)
                        if self.game.player: enemy.import_player(self.game.player)
                elif cell == 'S': 
                    if 'boss' in self.level_name: 
                        if uid not in self.game.player.world_state: self.game.create_boss((x, y), 'empty_soul', uid=uid)
                    else: Trap((x, y), [self.game.all_sprites, self.game.traps], 'spikes')
                elif cell == 'C': Bonfire((x, y + TILE_SIZE), [self.game.all_sprites, self.game.checkpoints])
                elif cell == 'T': Vendor((x, y + TILE_SIZE - 64), [self.game.all_sprites], self.game.progression_manager, self.game.player)
                elif cell == '1': Transition((x, y), TILE_SIZE, 'level_1', [self.game.all_sprites, self.game.transitions])
                elif cell == '2': Transition((x, y), TILE_SIZE, 'level_2', [self.game.all_sprites, self.game.transitions])
                elif cell == '3': Transition((x, y), TILE_SIZE, 'level_3', [self.game.all_sprites, self.game.transitions])
                elif cell == 'H': Transition((x, y), TILE_SIZE, 'hall_hub', [self.game.all_sprites, self.game.transitions])
                elif cell == 'G':
                    from src.entities.enemy import ShieldEnemy
                    enemy = ShieldEnemy((x, y), [self.game.all_sprites, self.game.enemies], self.game.obstacles, self.game.grant_resources)
                    if self.game.player: enemy.import_player(self.game.player)
                elif cell == 'B':
                    if self.level_name == 'level_1': Transition((x, y), TILE_SIZE, 'boss_arena_1', [self.game.all_sprites, self.game.transitions])
                    elif self.level_name == 'boss_arena_1' and uid not in self.game.player.world_state: self.game.create_boss((x, y), 'warrior', uid=uid)
                    elif self.level_name == 'level_2': Transition((x, y), TILE_SIZE, 'boss_arena_2', [self.game.all_sprites, self.game.transitions])
                    elif self.level_name == 'level_3': Transition((x, y), TILE_SIZE, 'boss_arena_3', [self.game.all_sprites, self.game.transitions])
                elif cell == 'K' and uid not in self.game.player.world_state: self.game.create_boss((x, y), 'keeper', uid=uid)
                elif cell == 'Z' and uid not in self.game.player.world_state: self.game.create_boss((x, y), 'progenitor', uid=uid)
                elif cell == 'M':
                    npc_id = {'level_1': 'musician', 'level_2': 'soldier', 'level_3': 'gardener'}.get(self.level_name, 'musician')
                    ForgottenNPC((x, y + TILE_SIZE - 64), [self.game.all_sprites], self.game.debuff_manager, npc_id)
                elif cell == 'I' and uid not in self.game.player.world_state:
                    item_name = {'level_1': 'Забытая Мелодия', 'level_2': 'Значок Стража', 'level_3': 'Семена Жизни'}.get(self.level_name, 'Неизвестно')
                    Pickup((x+32, y+32), [self.game.all_sprites, self.game.pickups], Item(item_name, "Квест", 0, "Quest"), uid=uid)

    def run(self):
        if self.game.player:
            hit_door = pygame.sprite.spritecollideany(self.game.player, self.game.transitions)
            if hit_door: self.game.change_level(hit_door.target_level)