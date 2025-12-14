# src/camera.py
import pygame
from src.settings import *

class CameraGroup(pygame.sprite.Group):
    """
    Группа спрайтов, которая управляет смещением всех объектов
    для имитации следования камеры за игроком.
    """
    def __init__(self):
        super().__init__()
        self.display_surface = pygame.display.get_surface()

        # Смещение (сдвиг) камеры
        self.offset = pygame.math.Vector2()
        
        # Размеры экрана (для центрирования)
        self.half_w = self.display_surface.get_size()[0] // 2
        self.half_h = self.display_surface.get_size()[1] // 2
        
        # Ссылка на игрока (будет установлена позже)
        self.player = None 

        # Размеры игрового мира
        self.world_size = (WORLD_WIDTH, WORLD_HEIGHT)

    def center_target_camera(self, target):
        """
        Центрирование камеры на объекте (игроке). 
        Рассчитываем смещение так, чтобы игрок был в центре экрана.
        """
        # 1. Рассчитываем базовое смещение
        self.offset.x = target.rect.centerx - self.half_w
        self.offset.y = target.rect.centery - self.half_h
        
        # 2. Ограничиваем смещение, чтобы камера не выходила за границы мира
        
        # Горизонтальное ограничение
        if self.offset.x < 0:
            self.offset.x = 0
        elif self.offset.x > self.world_size[0] - self.display_surface.get_size()[0]:
            self.offset.x = self.world_size[0] - self.display_surface.get_size()[0]

        # Вертикальное ограничение
        if self.offset.y < 0:
            self.offset.y = 0
        elif self.offset.y > self.world_size[1] - self.display_surface.get_size()[1]:
            self.offset.y = self.world_size[1] - self.display_surface.get_size()[1]

    def custom_draw(self, player):
        """
        Метод отрисовки, который применяет смещение ко всем спрайтам.
        """
        self.player = player
        self.center_target_camera(player)

        # Отрисовка всех спрайтов
        for sprite in sorted(self.sprites(), key=lambda sprite: sprite.rect.bottom):
            
            # Применяем смещение к исходной позиции спрайта
            offset_pos = sprite.rect.topleft - self.offset
            self.display_surface.blit(sprite.image, offset_pos)