#!/usr/bin/env python3
"""
Script de monitoreo del sistema CampusCare
"""
import os
import sys
import django
import psutil
import requests
import json
from datetime import datetime
from pathlib import Path

# Configurar Django
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campuscare.settings')
django.setup()

from django.conf import settings
from apps.maintenance.models import Device, Metric, Report


def check_system_resources():
    """Verifica recursos del sistema"""
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    return {
        'cpu_usage': cpu_percent,
        'memory_usage': memory.percent,
        'memory_available': memory.available,
        'disk_usage': disk.percent,
        'disk_free': disk.free,
        'timestamp': datetime.now()
    }


def check_database_connection():
    """Verifica conexión a la base de datos"""
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return True
    except Exception as e:
        print(f"Error de conexión a BD: {e}")
        return False


def check_application_health():
    """Verifica salud de la aplicación"""
    try:
        # Verificar endpoint de health check
        base_url = getattr(settings, 'BASE_URL', 'http://localhost:8000')
        response = requests.get(f"{base_url}/api/maintenance/health/", timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"Error verificando salud de la aplicación: {e}")
        return False


def check_device_connectivity():
    """Verifica conectividad de dispositivos"""
    devices = Device.objects.all()
    connected_count = 0
    total_count = devices.count()
    
    for device in devices:
        if device.ip_address:
            try:
                import socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5)
                result = sock.connect_ex((device.ip_address, 80))
                sock.close()
                
                if result == 0:
                    connected_count += 1
                    device.status = 'green'
                else:
                    device.status = 'red'
                device.save()
            except:
                device.status = 'red'
                device.save()
    
    return {
        'total_devices': total_count,
        'connected_devices': connected_count,
        'connection_rate': (connected_count / total_count * 100) if total_count > 0 else 0
    }


def check_active_reports():
    """Verifica reportes activos"""
    active_reports = Report.objects.filter(status='open').count()
    critical_reports = Report.objects.filter(
        status='open', 
        priority='high'
    ).count()
    
    return {
        'active_reports': active_reports,
        'critical_reports': critical_reports
    }


def generate_system_report():
    """Genera reporte del sistema"""
    print("Generando reporte del sistema...")
    
    # Recursos del sistema
    system_resources = check_system_resources()
    print(f"CPU: {system_resources['cpu_usage']:.1f}%")
    print(f"Memoria: {system_resources['memory_usage']:.1f}%")
    print(f"Disco: {system_resources['disk_usage']:.1f}%")
    
    # Conexión a base de datos
    db_connected = check_database_connection()
    print(f"Base de datos: {'Conectada' if db_connected else 'Desconectada'}")
    
    # Salud de la aplicación
    app_healthy = check_application_health()
    print(f"Aplicación: {'Saludable' if app_healthy else 'Con problemas'}")
    
    # Conectividad de dispositivos
    device_status = check_device_connectivity()
    print(f"Dispositivos: {device_status['connected_devices']}/{device_status['total_devices']} conectados")
    print(f"Tasa de conexión: {device_status['connection_rate']:.1f}%")
    
    # Reportes activos
    reports_status = check_active_reports()
    print(f"Reportes activos: {reports_status['active_reports']}")
    print(f"Reportes críticos: {reports_status['critical_reports']}")
    
    # Guardar métricas del servidor
    if db_connected:
        try:
            server_device, created = Device.objects.get_or_create(
                name='CampusCare-Server',
                defaults={
                    'device_type': 'server',
                    'ip_address': '127.0.0.1',
                    'status': 'green'
                }
            )
            
            Metric.objects.create(
                device=server_device,
                cpu_usage=system_resources['cpu_usage'],
                memory_usage=system_resources['memory_usage'],
                disk_usage=system_resources['disk_usage'],
                network_usage=0.0
            )
            
            # Actualizar estado del servidor
            if system_resources['cpu_usage'] > 90 or system_resources['memory_usage'] > 90:
                server_device.status = 'red'
            elif system_resources['cpu_usage'] > 70 or system_resources['memory_usage'] > 70:
                server_device.status = 'yellow'
            else:
                server_device.status = 'green'
            
            server_device.save()
            
        except Exception as e:
            print(f"Error guardando métricas del servidor: {e}")
    
    # Generar alertas si es necesario
    alerts = []
    
    if system_resources['cpu_usage'] > 90:
        alerts.append("CPU usage crítico (>90%)")
    
    if system_resources['memory_usage'] > 90:
        alerts.append("Memoria usage crítico (>90%)")
    
    if system_resources['disk_usage'] > 90:
        alerts.append("Disco usage crítico (>90%)")
    
    if not db_connected:
        alerts.append("Base de datos desconectada")
    
    if not app_healthy:
        alerts.append("Aplicación no responde")
    
    if device_status['connection_rate'] < 50:
        alerts.append("Baja conectividad de dispositivos")
    
    if reports_status['critical_reports'] > 0:
        alerts.append(f"{reports_status['critical_reports']} reportes críticos activos")
    
    if alerts:
        print("\nALERTAS:")
        for alert in alerts:
            print(f"  - {alert}")
    else:
        print("\nSistema funcionando correctamente")
    
    return {
        'system_resources': system_resources,
        'database_connected': db_connected,
        'application_healthy': app_healthy,
        'device_status': device_status,
        'reports_status': reports_status,
        'alerts': alerts,
        'timestamp': datetime.now()
    }


def main():
    """Función principal"""
    print("=" * 50)
    print("CAMPUSCARE - MONITOR DEL SISTEMA")
    print("=" * 50)
    
    try:
        report = generate_system_report()
        
        # Guardar reporte en archivo
        report_dir = Path(settings.BASE_DIR) / 'logs'
        report_dir.mkdir(exist_ok=True)
        
        report_file = report_dir / f"system_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"\nReporte guardado en: {report_file}")
        
    except Exception as e:
        print(f"Error en monitoreo: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
