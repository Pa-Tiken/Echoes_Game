"""
Echoes of the Forgotten - Точка входа в игру
Главный файл для запуска приложения
"""

import sys
import os

# Добавляем папку src в путь импортов
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from game import Game

if __name__ == "__main__":
    # Создаем и запускаем игру
    game = Game()
    game.run()