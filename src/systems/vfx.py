# src/systems/vfx.py
import pygame
from src.core.settings import *

class VFXManager:
    def __init__(self):
        self.display_surface = pygame.display.get_surface()
        # Поверхность тьмы (на весь экран)
        self.darkness = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        # [ИЗМЕНЕНИЕ] Стартовый цвет сделал светлее (было 50 -> стало 150)
        self.darkness.fill((150, 150, 160)) 
        
        # Переменные для затухания экрана
        self.fade_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.fade_surf.fill('black')
        self.fade_alpha = 0
        self.fade_speed = 300
        self.fade_state = None 
        
        self.lights = {}
        self.generate_lights()
        
        self.pulse_value = 0
        self.pulse_dir = 1

    def generate_lights(self):
        sizes = [100, 200, 300, 400, 600, 800]
        for size in sizes:
            surf = pygame.Surface((size, size), pygame.SRCALPHA)
            
            radius = size // 2
            center = (radius, radius)
            surf.fill((0,0,0)) 
            
            for r in range(radius, 0, -2):
                alpha = int(255 * (1 - (r / radius) ** 0.5))
                color = (alpha, alpha, alpha) 
                pygame.draw.circle(surf, color, center, r)
                
            self.lights[size] = surf

    def get_light_surf(self, radius):
        # Находим ближайший размер текстуры света
        closest_size = min(self.lights.keys(), key=lambda x: abs(x - radius*2))
        image = self.lights[closest_size]
        # Если нужно, масштабируем
        if closest_size != radius * 2:
            image = pygame.transform.scale(image, (radius*2, radius*2))
        return image

    def draw_light(self, pos, radius, color=None):
        light_surf = self.get_light_surf(radius)
        rect = light_surf.get_rect(center=pos)
        # Добавляем свет на поверхность тьмы (осветляем её)
        self.darkness.blit(light_surf, rect, special_flags=pygame.BLEND_ADD)

    def start_fade(self, direction='out'):
        self.fade_state = direction
        self.fade_alpha = 255 if direction == 'in' else 0

    def update(self, dt):
        # Пульсация
        self.pulse_value += dt * 2 * self.pulse_dir
        if self.pulse_value > 1: self.pulse_dir = -1
        elif self.pulse_value < 0: self.pulse_dir = 1

        # Фейд (затемнение/осветление при переходе)
        if self.fade_state == 'out':
            self.fade_alpha += self.fade_speed * dt
            if self.fade_alpha >= 255:
                self.fade_alpha = 255
                self.fade_state = 'complete_out'
        elif self.fade_state == 'in':
            self.fade_alpha -= self.fade_speed * dt
            if self.fade_alpha <= 0:
                self.fade_alpha = 0
                self.fade_state = None

    def draw_fade(self):
        if self.fade_alpha > 0:
            self.fade_surf.set_alpha(int(self.fade_alpha))
            self.display_surface.blit(self.fade_surf, (0, 0))

    def draw(self, game):
        # --- НАСТРОЙКИ ЯРКОСТИ (AMBIENT) ---
        # Было: (100, 100, 110) -> Стало: (180, 180, 190)
        # Чем ближе к 255, тем светлее игра.
        # Чем ближе к 0, тем темнее.
        ambient = (180, 180, 190) 
        
        if game.current_level_obj and 'boss' in game.current_level_obj.level_name:
            # На боссах делаем чуть темнее для атмосферы (было 50 -> стало 120)
            ambient = (120, 120, 140) 
            
        self.darkness.fill(ambient)

        camera_offset = game.all_sprites.offset

        # 1. Свет ИГРОКА
        if game.player:
            base_radius = 250 + (game.player.current_hp / game.player.max_hp) * 100
            pulse_radius = base_radius + self.pulse_value * 20
            screen_pos = game.player.rect.center - camera_offset
            self.draw_light(screen_pos, int(pulse_radius))

        # 2. Свет СНАРЯДОВ
        for sprite in game.all_sprites:
            if isinstance(sprite, pygame.sprite.Sprite) and hasattr(sprite, 'owner_type'):
                screen_pos = sprite.rect.center - camera_offset
                self.draw_light(screen_pos, 60)

        # 3. Свет ЧЕКПОИНТОВ
        for cp in game.checkpoints:
            if cp.active:
                screen_pos = cp.rect.center - camera_offset
                self.draw_light(screen_pos, 200)

        # 4. Свет ВРАГОВ
        for enemy in game.enemies:
            if enemy.is_alive:
                screen_pos = enemy.rect.center - camera_offset
                self.draw_light(screen_pos, 80)

        # Наложение слоя освещения на экран
        # Используется BLEND_MULT: Белый (255) оставляет пиксели как есть, Черный (0) делает их черными.
        # Серый (180) делает их чуть темнее, но все видно.
        self.display_surface.blit(self.darkness, (0, 0), special_flags=pygame.BLEND_MULT)
        
        # Отрисовка черного перехода (если есть)
        self.draw_fade()