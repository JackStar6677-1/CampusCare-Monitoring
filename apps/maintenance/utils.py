"""
Utilidades para el módulo de mantenimiento
"""
import socket
import subprocess
import os
import re
import csv
import io
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional


def calculate_device_status(metrics: Dict[str, float]) -> str:
    """
    Calcula el estado de un dispositivo basado en sus métricas
    
    Args:
        metrics: Diccionario con las métricas del dispositivo
        
    Returns:
        str: 'green', 'yellow', o 'red'
    """
    if not metrics:
        return 'yellow'
    
    # Valores por defecto si no están presentes
    cpu_usage = metrics.get('cpu_usage', 0)
    memory_usage = metrics.get('memory_usage', 0)
    disk_usage = metrics.get('disk_usage', 0)
    network_usage = metrics.get('network_usage', 0)
    
    # Verificar si hay datos suficientes
    if all(v == 0 for v in [cpu_usage, memory_usage, disk_usage, network_usage]):
        return 'yellow'
    
    # Límites para cada estado
    red_thresholds = {'cpu': 90, 'memory': 90, 'disk': 95, 'network': 90}
    yellow_thresholds = {'cpu': 70, 'memory': 70, 'disk': 80, 'network': 70}
    
    # Verificar estado rojo
    if (cpu_usage >= red_thresholds['cpu'] or 
        memory_usage >= red_thresholds['memory'] or 
        disk_usage >= red_thresholds['disk'] or 
        network_usage >= red_thresholds['network']):
        return 'red'
    
    # Verificar estado amarillo
    if (cpu_usage >= yellow_thresholds['cpu'] or 
        memory_usage >= yellow_thresholds['memory'] or 
        disk_usage >= yellow_thresholds['disk'] or 
        network_usage >= yellow_thresholds['network']):
        return 'yellow'
    
    return 'green'


def format_mac_address(mac: str) -> str:
    """
    Formatea una dirección MAC al formato estándar (XX:XX:XX:XX:XX:XX)
    
    Args:
        mac: Dirección MAC en cualquier formato
        
    Returns:
        str: MAC formateada
        
    Raises:
        ValueError: Si la MAC no es válida
    """
    if not mac:
        raise ValueError("MAC address cannot be empty")
    
    # Remover caracteres no alfanuméricos
    clean_mac = re.sub(r'[^0-9A-Fa-f]', '', mac.upper())
    
    # Verificar longitud
    if len(clean_mac) != 12:
        raise ValueError(f"Invalid MAC address length: {len(clean_mac)}")
    
    # Formatear con dos puntos
    formatted = ':'.join([clean_mac[i:i+2] for i in range(0, 12, 2)])
    
    return formatted


def validate_ip_address(ip: str) -> bool:
    """
    Valida una dirección IP
    
    Args:
        ip: Dirección IP a validar
        
    Returns:
        bool: True si es válida, False en caso contrario
    """
    try:
        socket.inet_aton(ip)
        return True
    except socket.error:
        return False


def scan_port(host: str, port: int, timeout: float = 3.0) -> bool:
    """
    Escanea un puerto en un host
    
    Args:
        host: IP o hostname del servidor
        port: Puerto a escanear
        timeout: Timeout en segundos
        
    Returns:
        bool: True si el puerto está abierto, False en caso contrario
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception:
        return False


def parse_wakemeonlan_output(csv_content: str) -> List[Dict[str, str]]:
    """
    Parsea la salida CSV de WakeMeOnLAN
    
    Args:
        csv_content: Contenido CSV como string
        
    Returns:
        List[Dict]: Lista de dispositivos encontrados
    """
    devices = []
    
    if not csv_content.strip():
        return devices
    
    try:
        reader = csv.DictReader(io.StringIO(csv_content))
        for row in reader:
            if row.get('IP Address') and row.get('MAC Address'):
                devices.append({
                    'ip': row['IP Address'].strip(),
                    'mac': row['MAC Address'].strip(),
                    'name': row.get('Computer Name', 'Unknown').strip(),
                    'original_name': row.get('Computer Name', 'Unknown').strip()
                })
    except Exception as e:
        print(f"Error parsing WakeMeOnLAN output: {e}")
    
    return devices


def run_veyon_command(command: List[str], timeout: int = 30) -> Dict[str, Any]:
    """
    Ejecuta un comando de veyon-cli
    
    Args:
        command: Lista con el comando y argumentos
        timeout: Timeout en segundos
        
    Returns:
        Dict: Resultado del comando
    """
    veyon_cli = r"C:\Program Files\Veyon\veyon-cli.exe"
    
    if not os.path.exists(veyon_cli):
        return {
            'success': False,
            'error': 'Veyon CLI not found',
            'output': '',
            'returncode': -1
        }
    
    try:
        full_command = [veyon_cli] + command
        result = subprocess.run(
            full_command,
            capture_output=True,
            text=True,
            timeout=timeout,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
        )
        
        return {
            'success': result.returncode == 0,
            'output': result.stdout,
            'error': result.stderr,
            'returncode': result.returncode
        }
    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'error': 'Command timeout',
            'output': '',
            'returncode': -1
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'output': '',
            'returncode': -1
        }


def validate_veyon_config(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Valida la configuración de Veyon
    
    Args:
        config: Diccionario con la configuración
        
    Returns:
        Dict: Resultado de la validación
    """
    errors = []
    
    # Validar método de autenticación
    auth_method = config.get('auth_method', '')
    if auth_method not in ['key', 'password', 'ldap']:
        errors.append(f"Invalid authentication method: {auth_method}")
    
    # Validar rutas de claves si es método key
    if auth_method == 'key':
        private_key = config.get('private_key_path', '')
        public_key = config.get('public_key_path', '')
        
        if not private_key:
            errors.append("Private key path is required for key authentication")
        elif not os.path.exists(private_key):
            errors.append(f"Private key file not found: {private_key}")
        
        if not public_key:
            errors.append("Public key path is required for key authentication")
        elif not os.path.exists(public_key):
            errors.append(f"Public key file not found: {public_key}")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors
    }


def get_device_metrics_summary(device) -> Dict[str, Any]:
    """
    Obtiene un resumen de las métricas de un dispositivo
    
    Args:
        device: Instancia del modelo Device
        
    Returns:
        Dict: Resumen de métricas
    """
    from django.db.models import Avg
    from .models import Metric
    
    # Obtener métricas de los últimos 7 días
    since = datetime.now() - timedelta(days=7)
    metrics = Metric.objects.filter(
        device=device,
        timestamp__gte=since
    ).order_by('-timestamp')
    
    if not metrics.exists():
        return {
            'latest': None,
            'average': None,
            'trend': 'no_data'
        }
    
    # Métricas más recientes
    latest_metric = metrics.first()
    latest = {
        'cpu_usage': latest_metric.cpu_usage,
        'memory_usage': latest_metric.memory_usage,
        'disk_usage': latest_metric.disk_usage,
        'network_usage': latest_metric.network_usage,
        'timestamp': latest_metric.timestamp
    }
    
    # Promedios
    avg_metrics = metrics.aggregate(
        avg_cpu=Avg('cpu_usage'),
        avg_memory=Avg('memory_usage'),
        avg_disk=Avg('disk_usage'),
        avg_network=Avg('network_usage')
    )
    
    average = {
        'cpu_usage': round(avg_metrics['avg_cpu'] or 0, 2),
        'memory_usage': round(avg_metrics['avg_memory'] or 0, 2),
        'disk_usage': round(avg_metrics['avg_disk'] or 0, 2),
        'network_usage': round(avg_metrics['avg_network'] or 0, 2)
    }
    
    # Calcular tendencia (comparar últimas 24h vs 24h anteriores)
    now = datetime.now()
    last_24h = now - timedelta(hours=24)
    last_48h = now - timedelta(hours=48)
    
    recent_avg = metrics.filter(timestamp__gte=last_24h).aggregate(
        avg_cpu=Avg('cpu_usage')
    )['avg_cpu'] or 0
    
    previous_avg = metrics.filter(
        timestamp__gte=last_48h,
        timestamp__lt=last_24h
    ).aggregate(
        avg_cpu=Avg('cpu_usage')
    )['avg_cpu'] or 0
    
    if recent_avg > previous_avg * 1.1:
        trend = 'increasing'
    elif recent_avg < previous_avg * 0.9:
        trend = 'decreasing'
    else:
        trend = 'stable'
    
    return {
        'latest': latest,
        'average': average,
        'trend': trend
    }


def safe_filename(filename: str) -> str:
    """
    Genera un nombre de archivo seguro
    
    Args:
        filename: Nombre original del archivo
        
    Returns:
        str: Nombre seguro
    """
    # Remover caracteres peligrosos
    safe = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Convertir a minúsculas y reemplazar espacios
    safe = safe.lower().replace(' ', '_')
    # Remover múltiples guiones bajos
    safe = re.sub(r'_+', '_', safe)
    # Remover guiones bajos al inicio y final
    safe = safe.strip('_')
    
    return safe


def get_file_size_human(size_bytes: int) -> str:
    """
    Convierte bytes a formato legible
    
    Args:
        size_bytes: Tamaño en bytes
        
    Returns:
        str: Tamaño formateado
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def cleanup_old_files(directory: str, days: int = 7) -> Dict[str, Any]:
    """
    Limpia archivos antiguos de un directorio
    
    Args:
        directory: Directorio a limpiar
        days: Días de antigüedad para eliminar
        
    Returns:
        Dict: Resultado de la limpieza
    """
    if not os.path.exists(directory):
        return {'deleted': 0, 'errors': ['Directory not found']}
    
    cutoff_time = datetime.now() - timedelta(days=days)
    deleted_count = 0
    errors = []
    
    try:
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            
            if os.path.isfile(file_path):
                file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                
                if file_time < cutoff_time:
                    try:
                        os.remove(file_path)
                        deleted_count += 1
                    except Exception as e:
                        errors.append(f"Error deleting {filename}: {e}")
    
    except Exception as e:
        errors.append(f"Error accessing directory: {e}")
    
    return {
        'deleted': deleted_count,
        'errors': errors
    }


def send_notification(title: str, message: str, user_id: Optional[int] = None) -> bool:
    """
    Envía una notificación (placeholder para implementación futura)
    
    Args:
        title: Título de la notificación
        message: Mensaje de la notificación
        user_id: ID del usuario (opcional)
        
    Returns:
        bool: True si se envió correctamente
    """
    # TODO: Implementar sistema de notificaciones
    print(f"Notification: {title} - {message}")
    return True


def log_system_event(event_type: str, message: str, level: str = 'INFO') -> None:
    """
    Registra un evento del sistema
    
    Args:
        event_type: Tipo de evento
        message: Mensaje del evento
        level: Nivel de log (DEBUG, INFO, WARNING, ERROR)
    """
    import logging
    
    logger = logging.getLogger('campuscare.maintenance')
    
    log_message = f"[{event_type}] {message}"
    
    if level == 'DEBUG':
        logger.debug(log_message)
    elif level == 'INFO':
        logger.info(log_message)
    elif level == 'WARNING':
        logger.warning(log_message)
    elif level == 'ERROR':
        logger.error(log_message)
    else:
        logger.info(log_message)
