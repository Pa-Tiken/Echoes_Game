# src/camera.py
import pygame
from src.core.settings import *

class CameraGroup(pygame.sprite.Group):

    def __init__(self):
        super().__init__()
        self.display_surface = pygame.display.get_surface()

        self.half_w = self.display_surface.get_size()[0] // 2
        self.half_h = self.display_surface.get_size()[1] // 2
        
        self.offset = pygame.math.Vector2()
        
        # Размеры мира (по умолчанию, обновятся уровнем)
        self.world_size = (WORLD_WIDTH, WORLD_HEIGHT)
        
        # --- CAMERA BOX (Мертвая зона) ---
        # Создаем рамку в центре экрана.
        # Если игрок внутри рамки, камера не двигается.
        # Если игрок толкает рамку, камера движется.
        # Размеры рамки: ширина 200, высота 100 (можно менять для настройки "свободы")
        self.camera_box = pygame.Rect(0, 0, 300, 150)

    def set_world_size(self, width, height):
        """Обновляет границы мира для камеры."""
        self.world_size = (width, height)

    def center_target_camera(self, target):
        """Логика 'Коробки'."""
        
        # 1. Центрируем коробку на игроке, но с ограничениями
        # Если игрок ушел левее коробки -> двигаем коробку влево
        if target.rect.left < self.camera_box.left:
            self.camera_box.left = target.rect.left
        # Если игрок ушел правее -> двигаем вправо
        if target.rect.right > self.camera_box.right:
            self.camera_box.right = target.rect.right
        # То же для верха/низа
        if target.rect.top < self.camera_box.top:
            self.camera_box.top = target.rect.top
        if target.rect.bottom > self.camera_box.bottom:
            self.camera_box.bottom = target.rect.bottom

        # 2. Вычисляем смещение на основе ЦЕНТРА КОРОБКИ, а не игрока
        self.offset.x = self.camera_box.centerx - self.half_w
        self.offset.y = self.camera_box.centery - self.half_h

        # 3. Ограничиваем камеру границами мира (чтобы не видеть черные полосы)
        # Левая граница
        if self.offset.x < 0:
            self.offset.x = 0
        # Правая граница
        if self.offset.x > self.world_size[0] - self.display_surface.get_size()[0]:
            self.offset.x = self.world_size[0] - self.display_surface.get_size()[0]
            
        # Верхняя граница
        if self.offset.y < 0:
            self.offset.y = 0
        # Нижняя граница
        if self.offset.y > self.world_size[1] - self.display_surface.get_size()[1]:
            self.offset.y = self.world_size[1] - self.display_surface.get_size()[1]

        # Синхронизируем коробку с ограничениями (чтобы она не улетала за камеру у стен)
        # Это сложная математика, но для простоты просто оставим как есть,
        # так как rect игрока все равно вернет коробку на место.

    def custom_draw(self, player):

        self.center_target_camera(player)

        # Отрисовка спрайтов
        for sprite in sorted(self.sprites(), key=lambda sprite: sprite.rect.bottom):

            offset_pos = sprite.rect.topleft - self.offset
            
            self.display_surface.blit(sprite.image, offset_pos)
            
        # ОТЛАДКА: Раскомментируйте строки ниже, чтобы видеть "Коробку камеры" (красный прямоугольник)
        # box_rect = self.camera_box.copy()
        # box_rect.topleft -= self.offset
        # pygame.draw.rect(self.display_surface, 'red', box_rect, 2)