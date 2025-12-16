# src/systems/vfx.py
import pygame
from src.core.settings import *

class VFXManager:
    """Менеджер освещения и полноэкранных эффектов."""
    def __init__(self):
        self.display_surface = pygame.display.get_surface()
        
        # Поверхность "тьмы" (заполняется полупрозрачным цветом)
        self.darkness = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.darkness.fill((50, 50, 60)) 
        
        # Переменные для Fade In/Out (переходы между уровнями)
        self.fade_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.fade_surf.fill('black')
        self.fade_alpha = 0
        self.fade_speed = 300  
        self.fade_state = None # 'in', 'out', 'complete_out'
        
        # Кэш изображений света разных размеров
        self.lights = {}
        self.generate_lights()
        
        # Переменные для пульсации света
        self.pulse_value = 0
        self.pulse_dir = 1

    def generate_lights(self):
        """Предварительная генерация текстур света (круги с градиентом альфа-канала)."""
        sizes = [100, 200, 300, 400, 600, 800]
        for size in sizes:
            surf = pygame.Surface((size, size), pygame.SRCALPHA)
            radius = size // 2
            center = (radius, radius)
            
            # Рисуем круги от центра к краю с уменьшающейся прозрачностью
            for i in range(radius, 0, -1):
                alpha = int(255 * (1 - i / radius)) # Чем ближе к центру, тем прозрачнее (чтобы "вырезать" тьму)
                # В режиме BLEND_RGBA_SUB мы будем вычитать цвет из тьмы
                # Но здесь мы используем более простой подход: рисуем "дырку"
                # Более продвинутый способ: использовать BLEND_RGBA_MIN или special_flags
                pass 
            
            # Упрощенная генерация: белый круг с градиентом
            # Для простоты прототипа используем готовую логику draw_light в update
            self.lights[size] = surf # Заглушка, реальное рисование в draw_light

    def start_fade(self, direction):
        """Запуск перехода (in - из черного, out - в черный)."""
        self.fade_state = direction
        if direction == 'in': self.fade_alpha = 255
        else: self.fade_alpha = 0

    def draw_light(self, pos, radius):
        """Рисует 'свет' на поверхности тьмы (вырезает круг)."""
        # Используем режим смешивания для "вычитания" тьмы или рисования света
        # Самый простой способ: нарисовать круг цветом (0,0,0,0) с режимом BLEND_RGBA_MIN или подобным
        # Но pygame.draw.circle не поддерживает градиенты альфы.
        
        # Мы просто рисуем круг цвета (0,0,0,0) - полностью прозрачный, чтобы сквозь тьму было видно игру.
        # Но чтобы было мягко, нужно использовать текстуру.
        
        # ХАК ДЛЯ ПРОТОТИПА: Рисуем круг с special_flags=pygame.BLEND_RGBA_SUB
        # Вычитаем из "тьмы" цвет (50,50,50), делая это место прозрачным
        pygame.draw.circle(self.darkness, (60, 60, 60), pos, radius)

    def update(self, dt):
        """Обновление пульсации и фейдов."""
        # Пульсация
        self.pulse_value += dt * 2 * self.pulse_dir
        if self.pulse_value > 1: self.pulse_dir = -1
        elif self.pulse_value < 0: self.pulse_dir = 1
        
        # Фейд
        if self.fade_state == 'out':
            self.fade_alpha += self.fade_speed * dt
            if self.fade_alpha >= 255:
                self.fade_alpha = 255
                self.fade_state = 'complete_out' # Сигнал для Game сменить уровень
        elif self.fade_state == 'in':
            self.fade_alpha -= self.fade_speed * dt
            if self.fade_alpha <= 0:
                self.fade_alpha = 0
                self.fade_state = None

    def draw(self, game):
        """Отрисовка тьмы и источников света."""
        # 1. Заливаем экран "тьмой" (Ambient Light)
        ambient = (50, 50, 60)
        if game.current_level_obj and 'boss' in game.current_level_obj.level_name:
            ambient = (50, 50, 70) # Чуть другое освещение на боссах
        self.darkness.fill(ambient)

        camera_offset = game.all_sprites.offset

        # 2. Рисуем источники света (вырезаем тьму)
        # Свет ИГРОКА
        if game.player:
            # Радиус зависит от HP
            base_radius = 250 + (game.player.current_hp / game.player.max_hp) * 100
            pulse_radius = base_radius + self.pulse_value * 20
            screen_pos = game.player.rect.center - camera_offset
            self.draw_light(screen_pos, int(pulse_radius))

        # Свет СНАРЯДОВ
        for sprite in game.all_sprites:
            if isinstance(sprite, pygame.sprite.Sprite) and hasattr(sprite, 'owner_type'):
                screen_pos = sprite.rect.center - camera_offset
                self.draw_light(screen_pos, 60)

        # Свет ЧЕКПОИНТОВ
        for cp in game.checkpoints:
            if cp.active:
                screen_pos = cp.rect.center - camera_offset
                self.draw_light(screen_pos, 200)

        # 3. Накладываем тьму на экран (с режимом умножения для атмосферы)
        self.display_surface.blit(self.darkness, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        
        # 4. Рисуем Fade эффект (если активен)
        if self.fade_state:
            self.fade_surf.set_alpha(int(self.fade_alpha))
            self.display_surface.blit(self.fade_surf, (0, 0))