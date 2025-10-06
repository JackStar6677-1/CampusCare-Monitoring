#!/usr/bin/env python3
"""
Script de configuración para producción
"""
import os
import sys
import django
import subprocess
import shutil
from pathlib import Path

# Configurar Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campuscare.settings')
django.setup()

from django.conf import settings


def check_requirements():
    """Verifica requisitos del sistema"""
    print("Verificando requisitos del sistema...")
    
    # Verificar Python
    if sys.version_info < (3, 11):
        print("ERROR: Se requiere Python 3.11 o superior")
        return False
    
    print(f"✓ Python {sys.version.split()[0]}")
    
    # Verificar dependencias
    try:
        import psutil
        import requests
        print("✓ Dependencias principales instaladas")
    except ImportError as e:
        print(f"ERROR: Dependencia faltante: {e}")
        return False
    
    return True


def setup_directories():
    """Crea directorios necesarios"""
    print("Creando directorios necesarios...")
    
    directories = [
        'staticfiles',
        'media',
        'logs',
        'backups',
        'static/icons',
        'static/screenshots'
    ]
    
    for directory in directories:
        dir_path = Path(settings.BASE_DIR) / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"✓ {directory}")


def setup_permissions():
    """Configura permisos de archivos"""
    print("Configurando permisos...")
    
    # Directorios que necesitan permisos de escritura
    writable_dirs = [
        'staticfiles',
        'media',
        'logs',
        'backups'
    ]
    
    for directory in writable_dirs:
        dir_path = Path(settings.BASE_DIR) / directory
        if dir_path.exists():
            try:
                os.chmod(dir_path, 0o755)
                print(f"✓ Permisos configurados para {directory}")
            except Exception as e:
                print(f"⚠ No se pudieron configurar permisos para {directory}: {e}")


def setup_database():
    """Configura la base de datos"""
    print("Configurando base de datos...")
    
    try:
        # Aplicar migraciones
        subprocess.run([sys.executable, 'manage.py', 'migrate'], check=True)
        print("✓ Migraciones aplicadas")
        
        # Crear superusuario si no existe
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        if not User.objects.filter(is_superuser=True).exists():
            print("Creando superusuario...")
            subprocess.run([
                sys.executable, 'manage.py', 'createsuperuser',
                '--username', 'admin',
                '--email', 'admin@campuscare.local',
                '--noinput'
            ], check=True)
            print("✓ Superusuario creado (usuario: admin, contraseña: admin123)")
        else:
            print("✓ Superusuario ya existe")
            
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Error configurando base de datos: {e}")
        return False
    
    return True


def collect_static():
    """Recopila archivos estáticos"""
    print("Recopilando archivos estáticos...")
    
    try:
        subprocess.run([
            sys.executable, 'manage.py', 'collectstatic', '--noinput'
        ], check=True)
        print("✓ Archivos estáticos recopilados")
        return True
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Error recopilando archivos estáticos: {e}")
        return False


def setup_logging():
    """Configura sistema de logging"""
    print("Configurando sistema de logging...")
    
    log_dir = Path(settings.BASE_DIR) / 'logs'
    log_dir.mkdir(exist_ok=True)
    
    # Crear archivo de log principal
    log_file = log_dir / 'django.log'
    if not log_file.exists():
        log_file.touch()
        print("✓ Archivo de log creado")
    else:
        print("✓ Archivo de log ya existe")


def create_systemd_service():
    """Crea servicio systemd para producción"""
    print("Creando servicio systemd...")
    
    service_content = f"""[Unit]
Description=CampusCare Web Application
After=network.target

[Service]
Type=exec
User=www-data
Group=www-data
WorkingDirectory={settings.BASE_DIR}
Environment=DJANGO_SETTINGS_MODULE=campuscare.settings
ExecStart={sys.executable} manage.py runserver 0.0.0.0:8000
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
"""
    
    service_file = Path('/etc/systemd/system/campuscare.service')
    
    try:
        with open(service_file, 'w') as f:
            f.write(service_content)
        print("✓ Servicio systemd creado")
        print("  Para activar: sudo systemctl enable campuscare")
        print("  Para iniciar: sudo systemctl start campuscare")
    except PermissionError:
        print("⚠ No se pudo crear servicio systemd (requiere permisos de administrador)")
        print("  Crear manualmente el archivo /etc/systemd/system/campuscare.service")


def setup_nginx_config():
    """Crea configuración de Nginx"""
    print("Creando configuración de Nginx...")
    
    nginx_config = f"""server {{
    listen 80;
    server_name _;
    
    location / {{
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}
    
    location /static/ {{
        alias {settings.BASE_DIR}/staticfiles/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }}
    
    location /media/ {{
        alias {settings.BASE_DIR}/media/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }}
    
    location /health/ {{
        proxy_pass http://127.0.0.1:8000/api/maintenance/health/;
        access_log off;
    }}
}}
"""
    
    config_file = Path('/etc/nginx/sites-available/campuscare')
    
    try:
        with open(config_file, 'w') as f:
            f.write(nginx_config)
        print("✓ Configuración de Nginx creada")
        print("  Para activar: sudo ln -s /etc/nginx/sites-available/campuscare /etc/nginx/sites-enabled/")
        print("  Para recargar: sudo nginx -t && sudo systemctl reload nginx")
    except PermissionError:
        print("⚠ No se pudo crear configuración de Nginx (requiere permisos de administrador)")
        print("  Crear manualmente el archivo /etc/nginx/sites-available/campuscare")


def setup_cron_jobs():
    """Configura trabajos cron para mantenimiento"""
    print("Configurando trabajos cron...")
    
    cron_jobs = [
        "# CampusCare - Backup diario a las 2:00 AM",
        "0 2 * * * cd {0} && {1} scripts/backup_database.py >> logs/backup.log 2>&1".format(
            settings.BASE_DIR, sys.executable
        ),
        "",
        "# CampusCare - Monitoreo cada 5 minutos",
        "*/5 * * * * cd {0} && {1} scripts/monitor_system.py >> logs/monitor.log 2>&1".format(
            settings.BASE_DIR, sys.executable
        ),
        "",
        "# CampusCare - Limpieza de logs semanal",
        "0 3 * * 0 find {0}/logs -name '*.log' -mtime +30 -delete".format(settings.BASE_DIR)
    ]
    
    cron_file = Path(settings.BASE_DIR) / 'crontab.txt'
    
    with open(cron_file, 'w') as f:
        f.write('\n'.join(cron_jobs))
    
    print("✓ Archivo crontab creado")
    print("  Para instalar: crontab crontab.txt")
    print("  Para verificar: crontab -l")


def main():
    """Función principal"""
    print("=" * 60)
    print("CAMPUSCARE - CONFIGURACIÓN DE PRODUCCIÓN")
    print("=" * 60)
    
    # Verificar requisitos
    if not check_requirements():
        print("ERROR: No se cumplen los requisitos del sistema")
        sys.exit(1)
    
    # Configurar directorios
    setup_directories()
    
    # Configurar permisos
    setup_permissions()
    
    # Configurar base de datos
    if not setup_database():
        print("ERROR: No se pudo configurar la base de datos")
        sys.exit(1)
    
    # Recopilar archivos estáticos
    if not collect_static():
        print("ERROR: No se pudieron recopilar archivos estáticos")
        sys.exit(1)
    
    # Configurar logging
    setup_logging()
    
    # Crear servicios del sistema
    create_systemd_service()
    setup_nginx_config()
    setup_cron_jobs()
    
    print("\n" + "=" * 60)
    print("CONFIGURACIÓN COMPLETADA")
    print("=" * 60)
    print("Próximos pasos:")
    print("1. Configurar variables de entorno en .env")
    print("2. Configurar Google OAuth")
    print("3. Configurar SSL/HTTPS")
    print("4. Iniciar servicios del sistema")
    print("5. Verificar funcionamiento")
    print("\nPara más información, consultar el README.md")


if __name__ == '__main__':
    main()
