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

        self.world_width = 2000 # Default
        self.world_height = 2000
        
        self.camera_box = pygame.Rect(0, 0, CAMERA_BORDERS['camera_width'], CAMERA_BORDERS['camera_height'])
        self.camera_borders = CAMERA_BORDERS
        
        # [НОВОЕ] Переменные для тряски
        self.shake_timer = 0
        self.shake_intensity = 0

    def set_world_size(self, w, h):
        self.world_width = w
        self.world_height = h

    def start_shake(self, intensity=5, duration=20):
        """Запуск тряски экрана"""
        self.shake_intensity = intensity
        self.shake_timer = duration

    def box_target_camera(self, target):
        if self.camera_box.left < self.camera_borders['left']: self.camera_box.left = self.camera_borders['left']
        if self.camera_box.right > self.world_width - self.camera_borders['right']: self.camera_box.right = self.world_width - self.camera_borders['right']
        if self.camera_box.top < self.camera_borders['top']: self.camera_box.top = self.camera_borders['top']
        if self.camera_box.bottom > self.world_height - self.camera_borders['bottom']: self.camera_box.bottom = self.world_height - self.camera_borders['bottom']

        self.offset.x = self.camera_box.left - self.camera_borders['left']
        self.offset.y = self.camera_box.top - self.camera_borders['top']

    def center_target_camera(self, target):
        self.offset.x = target.rect.centerx - self.half_w
        self.offset.y = target.rect.centery - self.half_h

    def custom_draw(self, player):
        # Логика следования камеры
        self.center_target_camera(player)
        
        # Ограничение камеры краями мира
        self.offset.x = max(0, min(self.offset.x, self.world_width - SCREEN_WIDTH))
        self.offset.y = max(0, min(self.offset.y, self.world_height - SCREEN_HEIGHT))

        # [НОВОЕ] Применение тряски
        shake_offset = pygame.math.Vector2()
        if self.shake_timer > 0:
            self.shake_timer -= 1
            shake_offset.x = random.randint(-self.shake_intensity, self.shake_intensity)
            shake_offset.y = random.randint(-self.shake_intensity, self.shake_intensity)

        final_offset = self.offset + shake_offset

        # Отрисовка спрайтов с учетом оффсета
        for sprite in sorted(self.sprites(), key=lambda s: s.rect.centery):
            offset_pos = sprite.rect.topleft - final_offset
            self.display_surface.blit(sprite.image, offset_pos)
            
            # Дебаг хитбоксов (можно убрать)
            # if hasattr(sprite, 'hitbox'):
            #    pygame.draw.rect(self.display_surface, 'red', sprite.hitbox.move(-final_offset), 1)