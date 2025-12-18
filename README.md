#КОМАНДА ДЛЯ КОМПИЛЯЦИИ
pyinstaller --noconfirm --onedir --windowed --add-data "assets;assets" --hidden-import "pygame" --name "EchoesOfForgotten" --icon "icon.ico" main.py
