import os
import pygame

# Настройки
ROOT_DIR = "graphics/player"
ANIMATIONS = {
    'idle':   (3, 'green'),   # 3 кадра, зеленый
    'run':    (6, 'red'),     # 6 кадров, красный
    'jump':   (1, 'blue'),    # 1 кадр, синий
    'fall':   (1, 'white'),   # 1 кадр, белый
    'attack': (4, 'yellow'),  # 4 кадра, желтый
    'dash':   (1, 'cyan')     # 1 кадр, голубой
}
SIZE = (32, 64)

def create_assets():
    pygame.init()
    font = pygame.font.SysFont("Arial", 12)
    
    if not os.path.exists(ROOT_DIR):
        os.makedirs(ROOT_DIR)
        
    for anim_name, (frames, color) in ANIMATIONS.items():
        # Создаем папку для анимации
        folder_path = os.path.join(ROOT_DIR, anim_name)
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
            
        print(f"Создаем ассеты для: {anim_name}...")
        
        for i in range(frames):
            # Создаем поверхность
            surf = pygame.Surface(SIZE)
            surf.fill(color)
            
            # Рисуем рамку, чтобы видеть движение
            pygame.draw.rect(surf, 'black', (0,0,32,64), 2)
            
            # Пишем текст (название + номер кадра)
            text = font.render(f"{anim_name[:3]} {i}", True, (0,0,0))
            surf.blit(text, (2, 2))
            
            # Добавляем "движущийся" элемент (бегающий квадратик),
            # чтобы было видно, что анимация проигрывается
            offset = (i / frames) * 32
            pygame.draw.rect(surf, 'black', (offset, 30, 5, 5))

            # Сохраняем
            filename = f"{i}.png"
            pygame.image.save(surf, os.path.join(folder_path, filename))
            
    print(f"\nГотово! Папка '{ROOT_DIR}' создана.")
    pygame.quit()

if __name__ == "__main__":
    create_assets()