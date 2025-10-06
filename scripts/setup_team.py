#!/usr/bin/env python3
"""
Script de configuración automática para el equipo de desarrollo
Configura las credenciales de Google OAuth automáticamente
"""

import os
import sys
import shutil
from pathlib import Path

def setup_team_environment():
    """Configura el entorno para el equipo de desarrollo"""
    
    print("🔧 Configurando CampusCare para el equipo de desarrollo...")
    
    # Credenciales de Google OAuth para el equipo
    google_credentials = {
        'GOOGLE_OAUTH2_CLIENT_ID': '307562557576-0fd8ta7i09i1e6it5hstla13jsomeq2s.apps.googleusercontent.com',
        'GOOGLE_OAUTH2_CLIENT_SECRET': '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'
    }
    
    # Configuración de desarrollo
    dev_config = {
        'DEBUG': 'True',
        'SECRET_KEY': 'django-insecure-dev-key-change-in-production',
        'ALLOWED_HOSTS': 'localhost,127.0.0.1',
        'DATABASE_URL': 'sqlite:///db.sqlite3',
        'CORS_ALLOW_ALL_ORIGINS': 'True',
        'LOG_LEVEL': 'DEBUG'
    }
    
    # Configuración de producción
    prod_config = {
        'DEBUG': 'False',
        'SECRET_KEY': 'your-production-secret-key-change-this',
        'ALLOWED_HOSTS': 'localhost,127.0.0.1,yourdomain.com',
        'DATABASE_URL': 'postgresql://campuscare:campuscare123@localhost:5432/campuscare',
        'CORS_ALLOW_ALL_ORIGINS': 'False',
        'LOG_LEVEL': 'INFO'
    }
    
    # Crear archivos de configuración
    create_env_file('env.local', {**dev_config, **google_credentials})
    create_env_file('env.prod', {**prod_config, **google_credentials})
    
    # Crear directorios necesarios
    create_directories()
    
    print("✅ Configuración completada!")
    print("\n📋 Archivos creados:")
    print("   - env.local (desarrollo)")
    print("   - env.prod (producción)")
    print("\n🚀 Para empezar:")
    print("   make install    # Instalar dependencias")
    print("   make setup      # Configuración inicial")
    print("   make dev        # Ejecutar en desarrollo")

def create_env_file(filename, config):
    """Crea un archivo de configuración de entorno"""
    env_content = f"""# CampusCare - {filename}
# Configuración automática para el equipo de desarrollo

"""
    
    for key, value in config.items():
        env_content += f"{key}={value}\n"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(env_content)
    
    print(f"   ✓ {filename} creado")

def create_directories():
    """Crea directorios necesarios"""
    directories = [
        'logs',
        'backups',
        'staticfiles',
        'media',
        'docs'
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   ✓ Directorio {directory}/ creado")

if __name__ == "__main__":
    setup_team_environment()
