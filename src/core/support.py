# src/support.py
import pygame
from os import walk

def import_folder(path):
    """
    Загружает все изображения из указанной папки.
    Возвращает список объектов Surface (фреймов).
    """
    surface_list = []

    # Обходим папку
    for _, __, img_files in walk(path): 
        # Сортируем файлы, чтобы анимация шла по порядку (0.png, 1.png, 2.png...)
        img_files.sort()
        
        for image_name in img_files:
            if image_name.endswith('.png'):
                full_path = path + '/' + image_name
                # Загружаем изображение
                try:
                    image_surface = pygame.image.load(full_path).convert_alpha() 
                    surface_list.append(image_surface)
                except pygame.error as e:
                    print(f"Ошибка загрузки ассета: {full_path}. Убедитесь, что файл существует. Ошибка: {e}")

    return surface_list