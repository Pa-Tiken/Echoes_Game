# src/systems/audio.py
import pygame
import os
from src.core.settings import *

class AudioManager:
    def __init__(self):
        try:
            pygame.mixer.init()
            pygame.mixer.set_num_channels(16) 
        except:
            print("ОШИБКА: Не удалось инициализировать аудио систему.")
            self.enabled = False
            return

        self.enabled = True
        self.sounds = {}
        self.music_tracks = {}
        self.current_music = None
        
        # Ссылка на менеджер дебаффов (будет установлена из Game)
        self.debuff_manager = None
        
        self.sfx_files = {
            'jump': 'jump.wav',
            'dash': 'dash.wav',
            'attack': 'attack.wav',
            'hit': 'hit.wav',
            'enemy_hit': 'enemy_hit.wav',
            'collect': 'collect.wav',
            'step': 'step.wav'
        }
        
        self.music_files = {
            'hall_hub': 'hub_theme.mp3',
            'level_1': 'level1_theme.mp3',
            'boss_arena_1': 'boss_theme.mp3',
            'level_2': 'level2_theme.mp3',
            'boss_arena_2': 'boss_theme.mp3'
        }
        
        self.load_assets()

    def set_debuff_manager(self, manager):
        self.debuff_manager = manager

    def get_volume_modifier(self):
        # [GDD] Дебаф "Немота мира" от Музыканта
        if self.debuff_manager:
            return self.debuff_manager.get_debuff_modifier('audio_volume')
        return 1.0

    def load_assets(self):
        if not self.enabled: return
        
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

    def play_sfx(self, name):
        if self.enabled and name in self.sounds:
            # Применяем модификатор громкости динамически
            vol = SFX_VOLUME * self.get_volume_modifier()
            self.sounds[name].set_volume(vol)
            self.sounds[name].play()

    def play_music(self, level_name):
        if not self.enabled: return
        
        track_filename = self.music_files.get(level_name)
        
        if track_filename:
            path = f'audio/music/{track_filename}'
            
            if self.current_music == track_filename:
                return
                
            if os.path.exists(path):
                try:
                    pygame.mixer.music.load(path)
                    # Применяем модификатор
                    vol = MUSIC_VOLUME * self.get_volume_modifier()
                    pygame.mixer.music.set_volume(vol)
                    pygame.mixer.music.play(-1, fade_ms=1000) 
                    self.current_music = track_filename
                    print(f"Играет музыка: {track_filename}")
                except Exception as e:
                    print(f"Ошибка музыки: {e}")
    
    def update(self):
        # Метод для обновления громкости музыки в реальном времени (если наложился дебаф)
        if self.enabled and pygame.mixer.music.get_busy():
            vol = MUSIC_VOLUME * self.get_volume_modifier()
            pygame.mixer.music.set_volume(vol)