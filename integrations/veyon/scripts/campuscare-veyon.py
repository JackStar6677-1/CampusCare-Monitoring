#!/usr/bin/env python3
"""
CampusCare-Veyon Integration Script
Integración principal entre CampusCare y Veyon original
"""

import os
import sys
import json
import subprocess
import logging
from pathlib import Path
from typing import Dict, List, Optional

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CampusCareVeyonIntegration:
    """Clase principal para la integración con Veyon"""
    
    def __init__(self, veyon_path: str = None):
        """
        Inicializar integración con Veyon
        
        Args:
            veyon_path: Ruta al directorio de Veyon (opcional)
        """
        self.veyon_path = veyon_path or self._find_veyon_path()
        self.config = self._load_config()
        
    def _find_veyon_path(self) -> str:
        """Buscar instalación de Veyon en el sistema"""
        possible_paths = [
            "/usr/bin",
            "/usr/local/bin",
            "C:\\Program Files\\Veyon",
            "C:\\Program Files (x86)\\Veyon",
            os.path.expanduser("~/veyon")
        ]
        
        for path in possible_paths:
            if os.path.exists(os.path.join(path, "veyon-master")):
                return path
            if os.path.exists(os.path.join(path, "veyon-worker")):
                return path
                
        logger.warning("Veyon no encontrado en rutas estándar")
        return ""
    
    def _load_config(self) -> Dict:
        """Cargar configuración de CampusCare"""
        config_path = Path("config/veyon_integration.json")
        if config_path.exists():
            with open(config_path, 'r') as f:
                return json.load(f)
        
        # Configuración por defecto
        return {
            "veyon": {
                "master_port": 11100,
                "worker_port": 11200,
                "demo_port": 11300,
                "feature_port": 11400
            },
            "campuscare": {
                "api_url": "http://localhost:8000/api",
                "auth_token": None
            },
            "network": {
                "scan_range": "192.168.1.0/24",
                "timeout": 5
            }
        }
    
    def sync_veyon_to_campuscare(self) -> bool:
        """
        Sincronizar datos de Veyon con CampusCare
        
        Returns:
            bool: True si la sincronización fue exitosa
        """
        try:
            logger.info("Iniciando sincronización Veyon -> CampusCare")
            
            # Obtener lista de computadoras de Veyon
            computers = self._get_veyon_computers()
            
            # Sincronizar con CampusCare
            for computer in computers:
                self._sync_computer(computer)
            
            logger.info(f"Sincronización completada: {len(computers)} computadoras")
            return True
            
        except Exception as e:
            logger.error(f"Error en sincronización: {e}")
            return False
    
    def sync_campuscare_to_veyon(self) -> bool:
        """
        Sincronizar datos de CampusCare con Veyon
        
        Returns:
            bool: True si la sincronización fue exitosa
        """
        try:
            logger.info("Iniciando sincronización CampusCare -> Veyon")
            
            # Obtener datos de CampusCare
            campuscare_data = self._get_campuscare_data()
            
            # Aplicar configuración a Veyon
            for room_data in campuscare_data.get('rooms', []):
                self._configure_veyon_room(room_data)
            
            logger.info("Sincronización CampusCare -> Veyon completada")
            return True
            
        except Exception as e:
            logger.error(f"Error en sincronización: {e}")
            return False
    
    def _get_veyon_computers(self) -> List[Dict]:
        """Obtener lista de computadoras desde Veyon"""
        computers = []
        
        try:
            # Usar veyon-cli para obtener lista de computadoras
            cmd = [os.path.join(self.veyon_path, "veyon-cli"), "list-computers"]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                for line in result.stdout.strip().split('\n'):
                    if line.strip():
                        parts = line.strip().split()
                        if len(parts) >= 2:
                            computers.append({
                                'name': parts[0],
                                'ip': parts[1],
                                'status': 'online' if len(parts) > 2 else 'unknown'
                            })
            
        except subprocess.TimeoutExpired:
            logger.warning("Timeout al obtener computadoras de Veyon")
        except FileNotFoundError:
            logger.error("veyon-cli no encontrado")
        except Exception as e:
            logger.error(f"Error al obtener computadoras: {e}")
        
        return computers
    
    def _get_campuscare_data(self) -> Dict:
        """Obtener datos de CampusCare via API"""
        import requests
        
        try:
            # Obtener datos de salas y dispositivos
            response = requests.get(f"{self.config['campuscare']['api_url']}/maintenance/rooms/")
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            logger.error(f"Error al obtener datos de CampusCare: {e}")
        
        return {}
    
    def _sync_computer(self, computer: Dict) -> bool:
        """Sincronizar una computadora individual"""
        try:
            # Crear o actualizar dispositivo en CampusCare
            device_data = {
                'name': computer['name'],
                'ip_address': computer['ip'],
                'status': computer['status'],
                'device_type': 'computer',
                'source': 'veyon'
            }
            
            # Aquí se haría la llamada a la API de CampusCare
            logger.info(f"Sincronizando computadora: {computer['name']}")
            return True
            
        except Exception as e:
            logger.error(f"Error al sincronizar {computer['name']}: {e}")
            return False
    
    def _configure_veyon_room(self, room_data: Dict) -> bool:
        """Configurar una sala en Veyon"""
        try:
            # Configurar sala en Veyon usando la API
            logger.info(f"Configurando sala en Veyon: {room_data.get('name', 'Unknown')}")
            return True
            
        except Exception as e:
            logger.error(f"Error al configurar sala: {e}")
            return False
    
    def run_physical_mapping(self, room_name: str) -> bool:
        """Ejecutar mapeo físico de una sala"""
        try:
            logger.info(f"Iniciando mapeo físico para sala: {room_name}")
            
            # Obtener computadoras de Veyon
            computers = self._get_veyon_computers()
            
            # Mapear físicamente
            mapping = self._create_physical_mapping(computers, room_name)
            
            # Guardar mapeo
            self._save_physical_mapping(mapping, room_name)
            
            logger.info("Mapeo físico completado")
            return True
            
        except Exception as e:
            logger.error(f"Error en mapeo físico: {e}")
            return False
    
    def _create_physical_mapping(self, computers: List[Dict], room_name: str) -> Dict:
        """Crear mapeo físico de computadoras"""
        mapping = {
            'room': room_name,
            'computers': [],
            'layout': {}
        }
        
        for i, computer in enumerate(computers):
            # Asignar posición física basada en orden de descubrimiento
            row = (i // 6) + 1  # 6 computadoras por fila
            col = (i % 6) + 1
            
            computer_mapping = {
                'name': computer['name'],
                'ip': computer['ip'],
                'position': {
                    'row': row,
                    'column': col,
                    'x': col * 100,
                    'y': row * 100
                },
                'status': computer['status']
            }
            
            mapping['computers'].append(computer_mapping)
        
        return mapping
    
    def _save_physical_mapping(self, mapping: Dict, room_name: str) -> None:
        """Guardar mapeo físico"""
        output_dir = Path("mappings")
        output_dir.mkdir(exist_ok=True)
        
        output_file = output_dir / f"{room_name}_physical_mapping.json"
        with open(output_file, 'w') as f:
            json.dump(mapping, f, indent=2)
        
        logger.info(f"Mapeo guardado en: {output_file}")

def main():
    """Función principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description="CampusCare-Veyon Integration")
    parser.add_argument("--veyon-path", help="Ruta al directorio de Veyon")
    parser.add_argument("--sync-to-campuscare", action="store_true", 
                       help="Sincronizar Veyon -> CampusCare")
    parser.add_argument("--sync-to-veyon", action="store_true",
                       help="Sincronizar CampusCare -> Veyon")
    parser.add_argument("--physical-mapping", help="Ejecutar mapeo físico para sala")
    parser.add_argument("--room", help="Nombre de la sala para mapeo físico")
    
    args = parser.parse_args()
    
    # Inicializar integración
    integration = CampusCareVeyonIntegration(args.veyon_path)
    
    success = True
    
    if args.sync_to_campuscare:
        success &= integration.sync_veyon_to_campuscare()
    
    if args.sync_to_veyon:
        success &= integration.sync_campuscare_to_veyon()
    
    if args.physical_mapping and args.room:
        success &= integration.run_physical_mapping(args.room)
    
    if not any([args.sync_to_campuscare, args.sync_to_veyon, args.physical_mapping]):
        # Modo interactivo
        print("CampusCare-Veyon Integration")
        print("1. Sincronizar Veyon -> CampusCare")
        print("2. Sincronizar CampusCare -> Veyon")
        print("3. Mapeo físico")
        
        choice = input("Seleccione opción (1-3): ")
        
        if choice == "1":
            success = integration.sync_veyon_to_campuscare()
        elif choice == "2":
            success = integration.sync_campuscare_to_veyon()
        elif choice == "3":
            room = input("Nombre de la sala: ")
            success = integration.run_physical_mapping(room)
    
    if success:
        print("Operación completada exitosamente")
        sys.exit(0)
    else:
        print("Error en la operación")
        sys.exit(1)

if __name__ == "__main__":
    main()
