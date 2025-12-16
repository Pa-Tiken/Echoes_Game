# main.py
import sys
# Добавляем корневую директорию в путь, чтобы Python видел пакет src
sys.path.append('.') 

from src.core.game import Game

if __name__ == '__main__':
    # Создаем и запускаем игру
    game = Game()
    game.run()