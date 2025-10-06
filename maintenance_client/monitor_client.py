#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
========================================
CAMPUSCARE MONITOR CLIENT
========================================

Cliente de monitoreo para CampusCare que envía reportes automáticos
del estado del sistema a la API del servidor.

Basado en los scripts de Veyon y funcionalidades de WakeMeOnLan.
"""

import os
import sys
import json
import time
import socket
import subprocess
import platform
import psutil
import requests
from datetime import datetime
from typing import Dict, Optional

class CampusCareMonitor:
    def __init__(self, config_file: str = "config.json"):
        """Inicializar el monitor con configuración"""
        self.config = self.load_config(config_file)
        self.device_name = self.config.get('device_name', platform.node())
        self.server_url = self.config.get('server_url', 'http://localhost:8000/api/maintenance/report/')
        self.interval_minutes = self.config.get('interval_minutes', 15)
        self.room_name = self.config.get('room_name', 'Sala Computación')
        self.physical_position = self.config.get('physical_position', None)
        
    def load_config(self, config_file: str) -> Dict:
        """Cargar configuración desde archivo JSON"""
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                # Crear configuración por defecto
                default_config = {
                    "device_name": platform.node(),
                    "server_url": "http://localhost:8000/api/maintenance/report/",
                    "interval_minutes": 15,
                    "room_name": "Sala Computación",
                    "physical_position": None,
                    "enable_veyon_detection": True,
                    "enable_wake_on_lan": True
                }
                self.save_config(config_file, default_config)
                return default_config
        except Exception as e:
            print(f"Error cargando configuración: {e}")
            return {}
    
    def save_config(self, config_file: str, config: Dict):
        """Guardar configuración en archivo JSON"""
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error guardando configuración: {e}")
    
    def get_system_info(self) -> Dict:
        """Obtener información del sistema"""
        try:
            # Información básica del sistema
            system_info = {
                'device_name': self.device_name,
                'computer_name': platform.node(),
                'platform': platform.system(),
                'platform_version': platform.version(),
                'architecture': platform.architecture()[0],
                'processor': platform.processor(),
                'ip_address': self.get_local_ip(),
                'mac_address': self.get_mac_address(),
                'physical_position': self.physical_position,
                'room_name': self.room_name
            }
            
            # Información de rendimiento
            cpu_usage = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            performance_info = {
                'cpu_usage': round(cpu_usage, 2),
                'memory_usage': round(memory.percent, 2),
                'memory_total': memory.total,
                'memory_available': memory.available,
                'disk_usage': round(disk.percent, 2),
                'disk_total': disk.total,
                'disk_free': disk.free,
                'uptime': self.get_uptime()
            }
            
            # Información de red
            network_info = {
                'network_status': self.get_network_status(),
                'ping_latency': self.get_ping_latency(),
                'has_veyon': self.detect_veyon(),
                'has_wake_on_lan': self.detect_wake_on_lan()
            }
            
            return {**system_info, **performance_info, **network_info}
            
        except Exception as e:
            print(f"Error obteniendo información del sistema: {e}")
            return {'error': str(e)}
    
    def get_local_ip(self) -> str:
        """Obtener IP local"""
        try:
            # Conectar a una dirección externa para determinar IP local
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
        except:
            return "127.0.0.1"
    
    def get_mac_address(self) -> str:
        """Obtener dirección MAC"""
        try:
            import uuid
            mac = uuid.getnode()
            return ':'.join(('%012X' % mac)[i:i+2] for i in range(0, 12, 2))
        except:
            return "00:00:00:00:00:00"
    
    def get_uptime(self) -> int:
        """Obtener tiempo de actividad en segundos"""
        try:
            if platform.system() == "Windows":
                uptime = subprocess.check_output(['wmic', 'os', 'get', 'lastbootuptime', '/value'], 
                                               universal_newlines=True)
                # Procesar output de Windows
                for line in uptime.split('\n'):
                    if 'LastBootUpTime' in line:
                        # Simplificar para demo
                        return int(time.time()) - 3600  # 1 hora atrás
            else:
                with open('/proc/uptime', 'r') as f:
                    uptime_seconds = float(f.readline().split()[0])
                    return int(uptime_seconds)
        except:
            return 0
    
    def get_network_status(self) -> str:
        """Verificar estado de la red"""
        try:
            # Probar conectividad básica
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            return "Estable"
        except:
            return "Sin conexión"
    
    def get_ping_latency(self) -> float:
        """Obtener latencia de ping"""
        try:
            if platform.system() == "Windows":
                result = subprocess.run(['ping', '-n', '1', '8.8.8.8'], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    # Extraer tiempo de ping del output
                    output = result.stdout
                    if 'time=' in output:
                        time_str = output.split('time=')[1].split('ms')[0]
                        return float(time_str)
            else:
                result = subprocess.run(['ping', '-c', '1', '8.8.8.8'], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    output = result.stdout
                    if 'time=' in output:
                        time_str = output.split('time=')[1].split(' ')[0]
                        return float(time_str)
            return 0.0
        except:
            return 999.0  # Timeout o error
    
    def detect_veyon(self) -> bool:
        """Detectar si Veyon está instalado y ejecutándose"""
        try:
            # Verificar si el puerto de Veyon está abierto (11100)
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('127.0.0.1', 11100))
            sock.close()
            
            if result == 0:
                return True
            
            # Verificar servicios de Veyon en Windows
            if platform.system() == "Windows":
                try:
                    result = subprocess.run(['sc', 'query', 'VeyonService'], 
                                          capture_output=True, text=True, timeout=5)
                    if 'RUNNING' in result.stdout:
                        return True
                except:
                    pass
            
            return False
        except:
            return False
    
    def detect_wake_on_lan(self) -> bool:
        """Detectar si Wake-on-LAN está habilitado"""
        try:
            if platform.system() == "Windows":
                # Verificar configuración de red
                result = subprocess.run(['powershell', '-Command', 
                                       'Get-NetAdapter | Where-Object {$_.Status -eq "Up"} | Get-NetAdapterAdvancedProperty | Where-Object {$_.RegistryKeyword -like "*WakeOn*"}'], 
                                      capture_output=True, text=True, timeout=10)
                return "Wake on Magic Packet" in result.stdout or "Wake on LAN" in result.stdout
            else:
                # Linux: verificar ethtool
                try:
                    result = subprocess.run(['ethtool', 'eth0'], capture_output=True, text=True, timeout=5)
                    return 'Wake-on: g' in result.stdout
                except:
                    return False
        except:
            return False
    
    def determine_status(self, system_info: Dict) -> str:
        """Determinar estado del dispositivo basado en métricas"""
        try:
            # Verificar conectividad de red
            if system_info.get('network_status') != 'Estable':
                return 'red'
            
            # Verificar latencia alta
            ping = system_info.get('ping_latency', 0)
            if ping > 100:
                return 'red'
            elif ping > 50:
                return 'yellow'
            
            # Verificar uso de CPU
            cpu = system_info.get('cpu_usage', 0)
            if cpu > 90:
                return 'red'
            elif cpu > 70:
                return 'yellow'
            
            # Verificar uso de memoria
            memory = system_info.get('memory_usage', 0)
            if memory > 90:
                return 'red'
            elif memory > 80:
                return 'yellow'
            
            # Verificar espacio en disco
            disk = system_info.get('disk_usage', 0)
            if disk > 95:
                return 'red'
            elif disk > 85:
                return 'yellow'
            
            return 'green'
        except:
            return 'yellow'
    
    def send_report(self, system_info: Dict) -> bool:
        """Enviar reporte a la API del servidor"""
        try:
            # Determinar estado
            status = self.determine_status(system_info)
            system_info['status'] = status
            system_info['timestamp'] = datetime.now().isoformat()
            
            # Preparar datos para envío
            report_data = {
                'device_name': system_info.get('device_name'),
                'computer_name': system_info.get('computer_name'),
                'ip_address': system_info.get('ip_address'),
                'mac_address': system_info.get('mac_address'),
                'room_name': system_info.get('room_name'),
                'physical_position': system_info.get('physical_position'),
                'device_type': 'pc',
                'status': status,
                'ping': system_info.get('ping_latency', 0),
                'cpu_usage': system_info.get('cpu_usage', 0),
                'memory_usage': system_info.get('memory_usage', 0),
                'disk_status': 'OK' if system_info.get('disk_usage', 0) < 85 else 'WARNING',
                'network_status': system_info.get('network_status', 'Unknown'),
                'has_veyon': system_info.get('has_veyon', False),
                'has_wake_on_lan': system_info.get('has_wake_on_lan', False),
                'metadata': {
                    'platform': system_info.get('platform'),
                    'architecture': system_info.get('architecture'),
                    'uptime': system_info.get('uptime', 0),
                    'timestamp': system_info.get('timestamp')
                }
            }
            
            # Enviar a la API
            response = requests.post(
                self.server_url,
                json=report_data,
                timeout=30,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Reporte enviado exitosamente - Estado: {status}")
                return True
            else:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Error enviando reporte: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Error de conexión: {e}")
            return False
        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Error enviando reporte: {e}")
            return False
    
    def run_monitor(self):
        """Ejecutar el monitor en bucle continuo"""
        print("=" * 60)
        print("CAMPUSCARE MONITOR CLIENT")
        print("=" * 60)
        print(f"Dispositivo: {self.device_name}")
        print(f"Servidor: {self.server_url}")
        print(f"Intervalo: {self.interval_minutes} minutos")
        print(f"Sala: {self.room_name}")
        print("=" * 60)
        
        while True:
            try:
                # Obtener información del sistema
                system_info = self.get_system_info()
                
                # Mostrar información actual
                status = self.determine_status(system_info)
                print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Estado del sistema:")
                print(f"  Estado: {status}")
                print(f"  CPU: {system_info.get('cpu_usage', 0)}%")
                print(f"  Memoria: {system_info.get('memory_usage', 0)}%")
                print(f"  Disco: {system_info.get('disk_usage', 0)}%")
                print(f"  Ping: {system_info.get('ping_latency', 0)}ms")
                print(f"  Red: {system_info.get('network_status', 'Unknown')}")
                print(f"  Veyon: {'Sí' if system_info.get('has_veyon', False) else 'No'}")
                
                # Enviar reporte
                self.send_report(system_info)
                
                # Esperar hasta el siguiente reporte
                sleep_seconds = self.interval_minutes * 60
                print(f"Esperando {self.interval_minutes} minutos hasta el siguiente reporte...")
                time.sleep(sleep_seconds)
                
            except KeyboardInterrupt:
                print("\nMonitor detenido por el usuario")
                break
            except Exception as e:
                print(f"Error en el monitor: {e}")
                time.sleep(60)  # Esperar 1 minuto antes de reintentar

def main():
    """Función principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description='CampusCare Monitor Client')
    parser.add_argument('--config', default='config.json', help='Archivo de configuración')
    parser.add_argument('--test', action='store_true', help='Ejecutar una sola vez para pruebas')
    
    args = parser.parse_args()
    
    # Crear monitor
    monitor = CampusCareMonitor(args.config)
    
    if args.test:
        # Modo de prueba - ejecutar una sola vez
        print("Modo de prueba - ejecutando una sola vez...")
        system_info = monitor.get_system_info()
        monitor.send_report(system_info)
    else:
        # Modo continuo
        monitor.run_monitor()

if __name__ == "__main__":
    main()


