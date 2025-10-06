#!/usr/bin/env python3
"""
Script para configurar automáticamente las credenciales de Google OAuth
Este script se ejecuta automáticamente cuando alguien clona el repositorio
"""

import os
import sys
from pathlib import Path

def configure_oauth():
    """Configura las credenciales de Google OAuth automáticamente"""
    
    print("🔑 Configurando credenciales de Google OAuth...")
    
    # Credenciales del equipo
    oauth_config = {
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
        'LOG_LEVEL': 'DEBUG',
        **oauth_config
    }
    
    # Configuración de producción
    prod_config = {
        'DEBUG': 'False',
        'SECRET_KEY': 'your-production-secret-key-change-this',
        'ALLOWED_HOSTS': 'localhost,127.0.0.1,yourdomain.com',
        'DATABASE_URL': 'postgresql://campuscare:campuscare123@localhost:5432/campuscare',
        'CORS_ALLOW_ALL_ORIGINS': 'False',
        'LOG_LEVEL': 'INFO',
        **oauth_config
    }
    
    # Crear archivos de configuración
    create_env_file('.env.local', dev_config)
    create_env_file('.env.prod', prod_config)
    
    print("✅ Credenciales configuradas automáticamente!")
    print("📁 Archivos creados:")
    print("   - .env.local (desarrollo)")
    print("   - .env.prod (producción)")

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

if __name__ == "__main__":
    configure_oauth()
