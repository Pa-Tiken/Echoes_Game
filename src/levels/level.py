"""
Echoes of the Forgotten - Система уровней
Загрузка и управление уровнями
"""

import json
import os
from entities import Platform, Hazard


class Level:
    """Класс уровня"""
    
    def __init__(self, level_id):
        """Инициализация уровня
        
        Args:
            level_id: ID уровня (например, 'level_1')
        """
        self.level_id = level_id
        self.name = "Безымянный уровень"
        self.width = 1280
        self.height = 720
        
        # Содержимое
        self.platforms = []
        self.hazards = []
        self.enemies = []
        self.spawn_point = (100, 500)
        self.end_point = (1200, 500)
        
        # Загружаем уровень
        self.load_from_file()
    
    def load_from_file(self):
        """Загрузить уровень из JSON файла"""
        file_path = f"data/{self.level_id}.json"
        
        if not os.path.exists(file_path):
            print(f"⚠️ Файл уровня не найден: {file_path}")
            print("📝 Используются параметры по умолчанию")
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.name = data.get('name', 'Уровень')
            self.width = data.get('width', 1280)
            self.height = data.get('height', 720)
            
            # Загружаем платформы
            for platform_data in data.get('platforms', []):
                platform = Platform(
                    platform_data['x'],
                    platform_data['y'],
                    platform_data['width'],
                    platform_data['height'],
                    color=tuple(platform_data.get('color', [100, 100, 100]))
                )
                self.platforms.append(platform)
            
            # Загружаем опасности
            for hazard_data in data.get('hazards', []):
                hazard = Hazard(
                    hazard_data['x'],
                    hazard_data['y'],
                    hazard_data['width'],
                    hazard_data['height'],
                    hazard_type=hazard_data.get('type', 'spikes')
                )
                self.hazards.append(hazard)
            
            # Загружаем точки
            spawn = data.get('spawn_point', [100, 500])
            self.spawn_point = (spawn[0], spawn[1])
            
            end = data.get('end_point', [1200, 500])
            self.end_point = (end[0], end[1])
            
            print(f"✅ Уровень загружен: {self.name}")
            print(f"   Платформ: {len(self.platforms)}")
            print(f"   Опасностей: {len(self.hazards)}")
        
        except json.JSONDecodeError:
            print(f"❌ Ошибка при чтении JSON: {file_path}")
        except Exception as e:
            print(f"❌ Ошибка загрузки уровня: {e}")
    
    def get_platforms(self):
        """Получить список платформ"""
        return self.platforms
    
    def get_hazards(self):
        """Получить список опасностей"""
        return self.hazards
    
    def update(self, dt):
        """Обновить уровень"""
        # Опасности не обновляются, но можно добавить анимацию
        pass
    
    def draw(self, surface, camera_x=0):
        """Отрисовать уровень"""
        # Рисуем платформы
        for platform in self.platforms:
            platform.draw(surface)
        
        # Рисуем опасности
        for hazard in self.hazards:
            hazard.draw(surface)