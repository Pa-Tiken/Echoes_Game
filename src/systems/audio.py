# src/systems/audio.py
import pygame
import os
from src.core.settings import *

class AudioManager:
    """Менеджер звуков и музыки."""
    def __init__(self):
        try:
            pygame.mixer.init()
            pygame.mixer.set_num_channels(16) # Увеличиваем каналы, чтобы звуки не прерывались
        except:
            print("ОШИБКА: Не удалось инициализировать аудио систему.")
            self.enabled = False
            return

        self.enabled = True
        self.sounds = {}
        self.music_tracks = {}
        self.current_music = None
        
        # Ссылка на DebuffManager для динамического изменения громкости (дебаф "Немота мира")
        self.debuff_manager = None
        
        # Реестр звуковых файлов
        self.sfx_files = {
            'jump': 'jump.wav',
            'dash': 'dash.wav',
            'attack': 'attack.wav',
            'hit': 'hit.wav',
            'enemy_hit': 'enemy_hit.wav',
            'collect': 'collect.wav',
            'step': 'step.wav'
        }
        
        # Реестр музыки по уровням
        self.music_files = {
            'hall_hub': 'hub_theme.mp3',
            'level_1': 'level1_theme.mp3',
            'boss_arena_1': 'boss_theme.mp3',
            'level_2': 'level2_theme.mp3',
            'boss_arena_2': 'boss_theme.mp3',
            'level_3': 'level3_theme.mp3',
            'boss_arena_3': 'boss_theme.mp3',
            'final_arena': 'final_theme.mp3'
        }
        
        self.load_assets()

    def set_debuff_manager(self, dm):
        self.debuff_manager = dm

    def get_volume_modifier(self):
        """Проверяет наличие дебафа на звук."""
        if self.debuff_manager:
            return self.debuff_manager.get_debuff_modifier('audio_volume')
        return 1.0

    def load_assets(self):
        """Загрузка всех SFX в память."""
        if not self.enabled: return
        
        sfx_path = 'assets/audio/sfx/'
        music_path = 'assets/audio/music/'
        
        for name, filename in self.sfx_files.items():
            full_path = sfx_path + filename
            if os.path.exists(full_path):
                try:
                    self.sounds[name] = pygame.mixer.Sound(full_path)
                    self.sounds[name].set_volume(SFX_VOLUME)
                except: print(f"Ошибка файла: {filename}")

    def play_sfx(self, name):
        """Воспроизведение звука с учетом модификаторов громкости."""
        if self.enabled and name in self.sounds:
            vol = SFX_VOLUME * self.get_volume_modifier()
            self.sounds[name].set_volume(vol)
            self.sounds[name].play()

    def play_music(self, level_name):
        """Смена музыкального трека с плавным переходом."""
        if not self.enabled: return
        
        track_filename = self.music_files.get(level_name)
        
        if track_filename:
            path = f'assets/audio/music/{track_filename}'
            
            if self.current_music == track_filename:
                return # Эта музыка уже играет
                
            if os.path.exists(path):
                try:
                    pygame.mixer.music.load(path)
                    vol = MUSIC_VOLUME * self.get_volume_modifier()
                    pygame.mixer.music.set_volume(vol)
                    pygame.mixer.music.play(-1, fade_ms=1000) 
                    self.current_music = track_filename
                    print(f"Играет музыка: {track_filename}")
                except Exception as e:
                    print(f"Ошибка музыки: {e}")
    
    def update(self):
        """Обновление громкости музыки в реальном времени."""
        if self.enabled and pygame.mixer.music.get_busy():
            vol = MUSIC_VOLUME * self.get_volume_modifier()
            pygame.mixer.music.set_volume(vol)