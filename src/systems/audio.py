# src/audio.py
import pygame
import os
from src.core.settings import *

class AudioManager:
    def __init__(self):
        # Инициализация микшера
        try:
            pygame.mixer.init()
            pygame.mixer.set_num_channels(16) # Увеличим каналы, чтобы звуки не глушили друг друга
        except:
            print("ОШИБКА: Не удалось инициализировать аудио систему.")
            self.enabled = False
            return

        self.enabled = True
        self.sounds = {}
        self.music_tracks = {}
        self.current_music = None
        
        # --- ЗАГРУЗКА ЗВУКОВ (SFX) ---
        # Формат: 'ключ': 'имя_файла.wav'
        # Файлы должны лежать в папке audio/sfx/
        self.sfx_files = {
            'jump': 'jump.wav',
            'dash': 'dash.wav',
            'attack': 'attack.wav',
            'hit': 'hit.wav',
            'enemy_hit': 'enemy_hit.wav',
            'collect': 'collect.wav',
            'step': 'step.wav'
        }
        
        # --- ЗАГРУЗКА МУЗЫКИ ---
        # Файлы должны лежать в папке audio/music/
        self.music_files = {
            'hall_hub': 'hub_theme.mp3',
            'level_1': 'level1_theme.mp3',
            'boss_arena_1': 'boss_theme.mp3',
            'level_2': 'level2_theme.mp3',
            'boss_arena_2': 'boss_theme.mp3'
        }
        
        self.load_assets()

    def load_assets(self):
        if not self.enabled: return
        
        # 1. Загрузка SFX
        print("--- ЗАГРУЗКА ЗВУКОВ ---")
        if not os.path.exists('audio/sfx'):
            print("ПАПКА audio/sfx НЕ НАЙДЕНА! Звуков не будет.")
        else:
            for name, filename in self.sfx_files.items():
                path = f'audio/sfx/{filename}'
                if os.path.exists(path):
                    try:
                        sound = pygame.mixer.Sound(path)
                        sound.set_volume(SFX_VOLUME)
                        self.sounds[name] = sound
                    except:
                        print(f"Ошибка файла: {filename}")
                else:
                    print(f"Файл не найден: {filename}")

        # 2. Проверка музыки (музыка стримится, не загружается в память целиком)
        if not os.path.exists('audio/music'):
             print("ПАПКА audio/music НЕ НАЙДЕНА! Музыки не будет.")

    def play_sfx(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()

    def play_music(self, level_name):
        if not self.enabled: return
        
        # Определяем трек по имени уровня
        track_filename = self.music_files.get(level_name)
        
        if track_filename:
            path = f'audio/music/{track_filename}'
            
            # Если играет тот же трек - не перезапускаем
            if self.current_music == track_filename:
                return
                
            if os.path.exists(path):
                try:
                    pygame.mixer.music.load(path)
                    pygame.mixer.music.set_volume(MUSIC_VOLUME)
                    pygame.mixer.music.play(-1, fade_ms=1000) # -1 = бесконечный повтор, fade = плавный вход
                    self.current_music = track_filename
                    print(f"Играет музыка: {track_filename}")
                except Exception as e:
                    print(f"Ошибка музыки: {e}")
            else:
                print(f"Музыка не найдена: {path}")
        else:
            # Если для уровня нет музыки, можно остановить старую или оставить играть
            pass

    def stop_music(self):
        if self.enabled:
            pygame.mixer.music.fadeout(1000)