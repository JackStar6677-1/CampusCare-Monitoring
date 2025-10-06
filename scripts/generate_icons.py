#!/usr/bin/env python3
"""
Script para generar iconos PWA básicos para CampusCare
"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_icon(size, output_path):
    """Crear un icono básico con el logo de CampusCare"""
    # Crear imagen con fondo azul
    img = Image.new('RGBA', (size, size), (13, 110, 253, 255))  # Color primario Bootstrap
    draw = ImageDraw.Draw(img)
    
    # Dibujar un edificio simple
    building_width = size // 3
    building_height = size // 2
    building_x = (size - building_width) // 2
    building_y = size // 3
    
    # Edificio principal
    draw.rectangle([building_x, building_y, building_x + building_width, building_y + building_height], 
                   fill=(255, 255, 255, 255))
    
    # Ventanas
    window_size = size // 12
    for i in range(2):
        for j in range(3):
            window_x = building_x + (j + 1) * (building_width // 4) - window_size // 2
            window_y = building_y + (i + 1) * (building_height // 3) - window_size // 2
            draw.rectangle([window_x, window_y, window_x + window_size, window_y + window_size], 
                           fill=(13, 110, 253, 255))
    
    # Guardar imagen
    img.save(output_path, 'PNG')
    print(f"Icon {size}x{size} creado: {output_path}")

def main():
    """Generar todos los iconos necesarios"""
    # Crear directorio de iconos si no existe
    icons_dir = 'static/icons'
    os.makedirs(icons_dir, exist_ok=True)
    
    # Tamaños de iconos requeridos
    sizes = [72, 96, 128, 144, 152, 192, 384, 512]
    
    for size in sizes:
        output_path = os.path.join(icons_dir, f'icon-{size}x{size}.png')
        create_icon(size, output_path)
    
    print("Todos los iconos PWA han sido generados exitosamente.")

if __name__ == '__main__':
    main()


