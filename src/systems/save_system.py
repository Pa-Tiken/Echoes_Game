"""
Echoes of the Forgotten - Система сохранений
Сохранение и загрузка игры (один слот)
"""

import json
from pathlib import Path


class SaveSystem:
    """Система сохранений игры"""
    
    def __init__(self, save_dir: str = "saves"):
        """Инициализировать систему сохранений"""
        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(exist_ok=True)
        self.save_file = self.save_dir / "save_slot_1.json"
    
    def save_game(self, player, enemies):
        """Сохранить состояние игры"""
        save_data = {
            "player": {
                "x": player.x,
                "y": player.y,
                "level": player.progression.level,
                "experience": player.progression.experience,
                "current_candles": player.health_system.current_candles,
                "max_candles": player.health_system.max_candles,
                "current_will": player.health_system.current_will,
                "max_will": player.health_system.max_will,
                "souls": player.inventory.souls,
                "coins": player.inventory.coins,
            }
        }
        
        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)
            print(f"💾 Игра сохранена: {self.save_file}")
            return True
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
            return False
    
    def load_game(self):
        """Загрузить состояние игры"""
        if not self.save_file.exists():
            print("❌ Файл сохранения не найден")
            return None
        
        try:
            with open(self.save_file, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            print(f"📂 Игра загружена: {self.save_file}")
            return save_data
        except Exception as e:
            print(f"❌ Ошибка загрузки: {e}")
            return None
    
    def has_save(self):
        """Есть ли сохранённая игра"""
        return self.save_file.exists()