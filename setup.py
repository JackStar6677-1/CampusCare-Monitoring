#!/usr/bin/env python3
"""
Script de configuración inicial para CampusCare
"""

import os
import sys
import subprocess
import shutil

def run_command(command, description):
    """Ejecutar comando y mostrar resultado"""
    print(f"Ejecutando: {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completado")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error en {description}: {e.stderr}")
        return False

def main():
    """Función principal de configuración"""
    print("=== Configuración inicial de CampusCare ===")
    
    # Verificar Python
    if sys.version_info < (3, 11):
        print("✗ Se requiere Python 3.11 o superior")
        sys.exit(1)
    
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detectado")
    
    # Crear directorios necesarios
    directories = [
        'staticfiles',
        'media',
        'logs',
        'static/icons',
        'static/screenshots'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Directorio {directory} creado")
    
    # Verificar si existe .env
    if not os.path.exists('.env'):
        if os.path.exists('env.local'):
            shutil.copy('env.local', '.env')
            print("✓ Archivo .env creado desde env.local")
        else:
            print("⚠ No se encontró env.local, crea manualmente el archivo .env")
    
    # Instalar dependencias
    if not run_command("pip install -r requirements.txt", "Instalación de dependencias"):
        print("✗ Error al instalar dependencias")
        sys.exit(1)
    
    # Ejecutar migraciones
    if not run_command("python manage.py migrate", "Ejecutar migraciones"):
        print("✗ Error al ejecutar migraciones")
        sys.exit(1)
    
    # Recopilar archivos estáticos
    if not run_command("python manage.py collectstatic --noinput", "Recopilar archivos estáticos"):
        print("✗ Error al recopilar archivos estáticos")
        sys.exit(1)
    
    # Generar iconos PWA
    if os.path.exists('scripts/generate_icons.py'):
        print("Generando iconos PWA...")
        try:
            import PIL
            run_command("python scripts/generate_icons.py", "Generación de iconos PWA")
        except ImportError:
            print("⚠ PIL no disponible, instala Pillow para generar iconos: pip install Pillow")
    
    print("\n=== Configuración completada ===")
    print("Para iniciar la aplicación:")
    print("1. python manage.py runserver")
    print("2. Accede a http://localhost:8000")
    print("3. Crea un superusuario: python manage.py createsuperuser")

if __name__ == '__main__':
    main()


