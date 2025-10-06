#!/usr/bin/env python3
"""
Escáner de red usando WakeMeOnLAN para descubrir dispositivos
y permitir mapeo manual por parte del administrador
"""

import subprocess
import json
import csv
import os
import sys
import argparse
from datetime import datetime
import requests
from typing import List, Dict, Optional


class NetworkScanner:
    def __init__(self, config_file: str = None):
        self.config = self.load_config(config_file)
        self.wakemeonlan_path = self.config.get('wakemeonlan_path')
        self.server_url = self.config.get('server_url')
        self.ip_range_from = self.config.get('ip_range_from', '192.168.1.1')
        self.ip_range_to = self.config.get('ip_range_to', '192.168.1.254')
        
    def load_config(self, config_file: str = None) -> Dict:
        """Cargar configuración desde archivo JSON"""
        if not config_file:
            config_file = os.path.join(os.path.dirname(__file__), 'scanner_config.json')
            
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Configuración por defecto
            return {
                'wakemeonlan_path': 'WakeMeOnLAN.exe',
                'server_url': 'http://127.0.0.1:8000/api/maintenance/',
                'ip_range_from': '192.168.1.1',
                'ip_range_to': '192.168.1.254'
            }
    
    def scan_network(self) -> List[Dict]:
        """
        Escanear red usando WakeMeOnLAN y devolver lista de dispositivos encontrados
        """
        print(f"🔍 Escaneando red desde {self.ip_range_from} hasta {self.ip_range_to}...")
        
        # Crear archivo temporal para output CSV
        csv_file = f"scan_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        try:
            # Ejecutar WakeMeOnLAN con escaneo y output CSV
            cmd = [
                self.wakemeonlan_path,
                '/scan',
                '/UseIPAddressesRange', '1',
                '/IPAddressFrom', self.ip_range_from,
                '/IPAddressTo', self.ip_range_to,
                '/scomma', csv_file
            ]
            
            print(f"Ejecutando: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode != 0:
                print(f"❌ Error en escaneo: {result.stderr}")
                return []
            
            # Leer resultados del CSV
            devices = self.parse_csv_results(csv_file)
            
            # Limpiar archivo temporal
            if os.path.exists(csv_file):
                os.remove(csv_file)
            
            print(f"✅ Escaneo completado. Encontrados {len(devices)} dispositivos")
            return devices
            
        except subprocess.TimeoutExpired:
            print("❌ Timeout en escaneo de red")
            return []
        except Exception as e:
            print(f"❌ Error durante escaneo: {e}")
            return []
    
    def parse_csv_results(self, csv_file: str) -> List[Dict]:
        """Parsear resultados del CSV de WakeMeOnLAN"""
        devices = []
        
        try:
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Filtrar entradas válidas (con MAC address)
                    mac = row.get('MAC Address', '').strip()
                    if mac and mac != '00-00-00-00-00-00':
                        device = {
                            'ip_address': row.get('IP Address', '').strip(),
                            'mac_address': mac,
                            'computer_name': row.get('Computer Name', '').strip(),
                            'workgroup': row.get('Workgroup', '').strip(),
                            'status': 'online' if row.get('Status', '').strip().lower() == 'on' else 'offline',
                            'detected_at': datetime.now().isoformat()
                        }
                        devices.append(device)
                        
        except Exception as e:
            print(f"❌ Error parseando CSV: {e}")
        
        return devices
    
    def detect_veyon_status(self, ip_address: str, port: int = 11100) -> bool:
        """Detectar si Veyon está ejecutándose en la IP"""
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex((ip_address, port))
            sock.close()
            return result == 0
        except:
            return False
    
    def detect_wake_on_lan(self, mac_address: str) -> bool:
        """Detectar si Wake-on-LAN está habilitado (simulado)"""
        # En un entorno real, esto requeriría verificar configuración de red
        # Por ahora, asumimos que todos los dispositivos lo soportan
        return bool(mac_address and len(mac_address) == 17)
    
    def send_devices_to_server(self, devices: List[Dict], room_name: str = "Sala Computación") -> bool:
        """Enviar lista de dispositivos al servidor para mapeo manual"""
        try:
            payload = {
                'room_name': room_name,
                'devices': devices,
                'scan_timestamp': datetime.now().isoformat()
            }
            
            response = requests.post(
                f"{self.server_url}network_scan/",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                print(f"✅ Dispositivos enviados al servidor para mapeo manual")
                return True
            else:
                print(f"❌ Error enviando al servidor: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Error conectando al servidor: {e}")
            return False
    
    def print_device_list(self, devices: List[Dict]):
        """Imprimir lista de dispositivos encontrados"""
        if not devices:
            print("❌ No se encontraron dispositivos")
            return
        
        print(f"\n📋 Dispositivos encontrados ({len(devices)}):")
        print("-" * 80)
        print(f"{'IP':<15} {'MAC':<17} {'Nombre':<20} {'Estado':<8} {'Veyon':<6}")
        print("-" * 80)
        
        for device in devices:
            veyon_status = "✅" if self.detect_veyon_status(device['ip_address']) else "❌"
            status_icon = "🟢" if device['status'] == 'online' else "🔴"
            
            print(f"{device['ip_address']:<15} {device['mac_address']:<17} "
                  f"{device['computer_name'][:20]:<20} {status_icon:<8} {veyon_status:<6}")
    
    def run_interactive_mapping(self, devices: List[Dict]):
        """Ejecutar mapeo interactivo de dispositivos"""
        print(f"\n🗺️  Mapeo Físico de Dispositivos")
        print("=" * 50)
        print("Ingrese la posición física para cada dispositivo (1-16)")
        print("Presione Enter para omitir un dispositivo")
        print("Presione 'q' para salir")
        print()
        
        mappings = []
        
        for device in devices:
            if device['status'] != 'online':
                continue
                
            print(f"Dispositivo: {device['computer_name']} ({device['ip_address']})")
            print(f"MAC: {device['mac_address']}")
            
            while True:
                position_input = input("Posición física (1-16): ").strip()
                
                if position_input.lower() == 'q':
                    return mappings
                elif position_input == '':
                    print("⚠️  Dispositivo omitido")
                    break
                else:
                    try:
                        position = int(position_input)
                        if 1 <= position <= 16:
                            mapping = {
                                'mac_address': device['mac_address'],
                                'physical_position': position,
                                'device_name': device['computer_name'],
                                'ip_address': device['ip_address'],
                                'has_veyon': self.detect_veyon_status(device['ip_address']),
                                'has_wake_on_lan': self.detect_wake_on_lan(device['mac_address'])
                            }
                            mappings.append(mapping)
                            print(f"✅ Mapeado: {device['computer_name']} -> Posición {position}")
                            break
                        else:
                            print("❌ Posición debe estar entre 1 y 16")
                    except ValueError:
                        print("❌ Ingrese un número válido")
        
        return mappings
    
    def save_mappings(self, mappings: List[Dict], filename: str = None):
        """Guardar mapeos en archivo JSON"""
        if not filename:
            filename = f"physical_mappings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(mappings, f, indent=2, ensure_ascii=False)
            print(f"💾 Mapeos guardados en: {filename}")
        except Exception as e:
            print(f"❌ Error guardando mapeos: {e}")


def main():
    parser = argparse.ArgumentParser(description='Escáner de red con WakeMeOnLAN')
    parser.add_argument('--config', help='Archivo de configuración JSON')
    parser.add_argument('--room', default='Sala Computación', help='Nombre de la sala')
    parser.add_argument('--range', help='Rango de IPs (ej: 192.168.1.1-192.168.1.254)')
    parser.add_argument('--interactive', action='store_true', help='Modo mapeo interactivo')
    parser.add_argument('--send-server', action='store_true', help='Enviar al servidor')
    
    args = parser.parse_args()
    
    # Crear escáner
    scanner = NetworkScanner(args.config)
    
    # Configurar rango de IPs si se especifica
    if args.range:
        if '-' in args.range:
            start_ip, end_ip = args.range.split('-')
            scanner.ip_range_from = start_ip.strip()
            scanner.ip_range_to = end_ip.strip()
    
    # Ejecutar escaneo
    devices = scanner.scan_network()
    
    if not devices:
        print("❌ No se encontraron dispositivos en el escaneo")
        return
    
    # Mostrar dispositivos encontrados
    scanner.print_device_list(devices)
    
    if args.interactive:
        # Modo mapeo interactivo
        mappings = scanner.run_interactive_mapping(devices)
        if mappings:
            scanner.save_mappings(mappings)
            print(f"\n✅ Mapeo completado. {len(mappings)} dispositivos mapeados.")
    
    if args.send_server:
        # Enviar al servidor
        scanner.send_devices_to_server(devices, args.room)


if __name__ == '__main__':
    main()


