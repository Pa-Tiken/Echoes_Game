# src/core/camera.py
import pygame
import random
from src.core.settings import *

class CameraGroup(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.offset = pygame.math.Vector2()
        self.half_w = self.display_surface.get_size()[0] // 2
        self.half_h = self.display_surface.get_size()[1] // 2

        self.world_width = 2000 
        self.world_height = 2000
        
        self.shake_timer = 0
        self.shake_intensity = 0

    def set_world_size(self, w, h):
        self.world_width = w
        self.world_height = h

    def start_shake(self, intensity=5, duration=20):
        self.shake_intensity = intensity
        self.shake_timer = duration

    def center_target_camera(self, target):
        self.offset.x = target.rect.centerx - self.half_w
        self.offset.y = target.rect.centery - self.half_h

    def custom_draw(self, player):
        self.center_target_camera(player)
        
        # [ВАЖНО] Ограничение камеры границами уровня
        max_offset_x = self.world_width - SCREEN_WIDTH
        max_offset_y = self.world_height - SCREEN_HEIGHT

        # Если уровень меньше экрана, блокируем смещение на 0
        if max_offset_x < 0: max_offset_x = 0
        if max_offset_y < 0: max_offset_y = 0

        self.offset.x = max(0, min(self.offset.x, max_offset_x))
        self.offset.y = max(0, min(self.offset.y, max_offset_y))

        # Тряска
        shake_offset = pygame.math.Vector2()
        if self.shake_timer > 0:
            self.shake_timer -= 1
            shake_offset.x = random.randint(-self.shake_intensity, self.shake_intensity)
            shake_offset.y = random.randint(-self.shake_intensity, self.shake_intensity)

        final_offset = self.offset + shake_offset

        # Отрисовка спрайтов (сортировка по Y для глубины)
        for sprite in sorted(self.sprites(), key=lambda s: s.rect.centery):
            offset_pos = sprite.rect.topleft - final_offset
            self.display_surface.blit(sprite.image, offset_pos)