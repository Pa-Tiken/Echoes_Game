# main.py
import sys
# Добавляем корневую директорию в путь поиска модулей, 
# чтобы Python корректно видел пакет 'src' из любой папки запуска.
sys.path.append('.') 

from src.core.game import Game

if __name__ == '__main__':
    # Инициализация и запуск основного цикла игры
    game = Game()
    game.run()