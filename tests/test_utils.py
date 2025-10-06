"""
Tests para utilidades de CampusCare
"""
import pytest
from unittest.mock import patch, MagicMock
from apps.maintenance.utils import (
    calculate_device_status,
    format_mac_address,
    validate_ip_address,
    get_device_metrics_summary
)


class TestDeviceUtils:
    """Tests para utilidades de dispositivos"""
    
    def test_calculate_device_status_green(self):
        """Test cálculo de estado verde (saludable)"""
        metrics = {
            'cpu_usage': 30.0,
            'memory_usage': 40.0,
            'disk_usage': 50.0,
            'network_usage': 20.0
        }
        status = calculate_device_status(metrics)
        assert status == 'green'
    
    def test_calculate_device_status_yellow(self):
        """Test cálculo de estado amarillo (advertencia)"""
        metrics = {
            'cpu_usage': 70.0,
            'memory_usage': 80.0,
            'disk_usage': 85.0,
            'network_usage': 60.0
        }
        status = calculate_device_status(metrics)
        assert status == 'yellow'
    
    def test_calculate_device_status_red(self):
        """Test cálculo de estado rojo (crítico)"""
        metrics = {
            'cpu_usage': 95.0,
            'memory_usage': 95.0,
            'disk_usage': 98.0,
            'network_usage': 90.0
        }
        status = calculate_device_status(metrics)
        assert status == 'red'
    
    def test_calculate_device_status_missing_metrics(self):
        """Test cálculo con métricas faltantes"""
        metrics = {
            'cpu_usage': 50.0,
            # Faltan otras métricas
        }
        status = calculate_device_status(metrics)
        assert status == 'yellow'  # Debería ser amarillo por datos incompletos
    
    def test_format_mac_address(self):
        """Test formateo de dirección MAC"""
        # Test con diferentes formatos de entrada
        assert format_mac_address('00:11:22:33:44:55') == '00:11:22:33:44:55'
        assert format_mac_address('00-11-22-33-44-55') == '00:11:22:33:44:55'
        assert format_mac_address('001122334455') == '00:11:22:33:44:55'
        assert format_mac_address('00.11.22.33.44.55') == '00:11:22:33:44:55'
    
    def test_format_mac_address_invalid(self):
        """Test formateo con MAC inválida"""
        with pytest.raises(ValueError):
            format_mac_address('invalid_mac')
        
        with pytest.raises(ValueError):
            format_mac_address('00:11:22:33:44')  # Muy corta
    
    def test_validate_ip_address(self):
        """Test validación de dirección IP"""
        assert validate_ip_address('192.168.1.1') == True
        assert validate_ip_address('10.0.0.1') == True
        assert validate_ip_address('172.16.0.1') == True
        assert validate_ip_address('127.0.0.1') == True
        
        assert validate_ip_address('256.1.1.1') == False  # IP inválida
        assert validate_ip_address('192.168.1') == False  # Formato inválido
        assert validate_ip_address('not_an_ip') == False  # No es IP
    
    def test_get_device_metrics_summary(self, sample_device):
        """Test resumen de métricas de dispositivo"""
        from apps.maintenance.models import Metric
        
        # Crear métricas de prueba
        Metric.objects.create(
            device=sample_device,
            cpu_usage=50.0,
            memory_usage=60.0,
            disk_usage=70.0,
            network_usage=30.0
        )
        
        summary = get_device_metrics_summary(sample_device)
        
        assert 'latest' in summary
        assert 'average' in summary
        assert 'trend' in summary
        assert summary['latest']['cpu_usage'] == 50.0
        assert summary['latest']['memory_usage'] == 60.0


class TestNetworkUtils:
    """Tests para utilidades de red"""
    
    @patch('socket.socket')
    def test_scan_port_success(self, mock_socket):
        """Test escaneo de puerto exitoso"""
        from apps.maintenance.utils import scan_port
        
        # Mock de socket que simula conexión exitosa
        mock_sock = MagicMock()
        mock_sock.connect_ex.return_value = 0
        mock_socket.return_value = mock_sock
        
        result = scan_port('192.168.1.1', 80)
        assert result == True
        mock_sock.connect_ex.assert_called_once_with(('192.168.1.1', 80))
    
    @patch('socket.socket')
    def test_scan_port_failure(self, mock_socket):
        """Test escaneo de puerto fallido"""
        from apps.maintenance.utils import scan_port
        
        # Mock de socket que simula conexión fallida
        mock_sock = MagicMock()
        mock_sock.connect_ex.return_value = 1
        mock_socket.return_value = mock_sock
        
        result = scan_port('192.168.1.1', 80)
        assert result == False
    
    def test_parse_wakemeonlan_output(self):
        """Test parsing de salida de WakeMeOnLAN"""
        from apps.maintenance.utils import parse_wakemeonlan_output
        
        csv_content = """IP Address,MAC Address,Computer Name
192.168.1.1,00:11:22:33:44:55,PC-01
192.168.1.2,00:11:22:33:44:56,PC-02"""
        
        devices = parse_wakemeonlan_output(csv_content)
        
        assert len(devices) == 2
        assert devices[0]['ip'] == '192.168.1.1'
        assert devices[0]['mac'] == '00:11:22:33:44:55'
        assert devices[0]['name'] == 'PC-01'
    
    def test_parse_wakemeonlan_output_empty(self):
        """Test parsing con contenido vacío"""
        from apps.maintenance.utils import parse_wakemeonlan_output
        
        devices = parse_wakemeonlan_output('')
        assert devices == []


class TestVeyonUtils:
    """Tests para utilidades de Veyon"""
    
    @patch('subprocess.run')
    def test_veyon_cli_command_success(self, mock_run):
        """Test comando veyon-cli exitoso"""
        from apps.maintenance.utils import run_veyon_command
        
        # Mock de subprocess exitoso
        mock_run.return_value = MagicMock(returncode=0, stdout='Success')
        
        result = run_veyon_command(['networkobjects', 'list', 'computer'])
        assert result['success'] == True
        assert result['output'] == 'Success'
    
    @patch('subprocess.run')
    def test_veyon_cli_command_failure(self, mock_run):
        """Test comando veyon-cli fallido"""
        from apps.maintenance.utils import run_veyon_command
        
        # Mock de subprocess fallido
        mock_run.return_value = MagicMock(returncode=1, stderr='Error')
        
        result = run_veyon_command(['invalid', 'command'])
        assert result['success'] == False
        assert 'Error' in result['error']
    
    def test_validate_veyon_config(self):
        """Test validación de configuración de Veyon"""
        from apps.maintenance.utils import validate_veyon_config
        
        # Test con configuración válida
        valid_config = {
            'auth_method': 'key',
            'private_key_path': '/path/to/private.key',
            'public_key_path': '/path/to/public.key'
        }
        
        result = validate_veyon_config(valid_config)
        assert result['valid'] == True
    
    def test_validate_veyon_config_invalid(self):
        """Test validación con configuración inválida"""
        from apps.maintenance.utils import validate_veyon_config
        
        # Test con configuración inválida
        invalid_config = {
            'auth_method': 'invalid',
            'private_key_path': '',  # Path vacío
        }
        
        result = validate_veyon_config(invalid_config)
        assert result['valid'] == False
        assert 'errors' in result


class TestFileUtils:
    """Tests para utilidades de archivos"""
    
    def test_safe_filename(self):
        """Test generación de nombres de archivo seguros"""
        from apps.maintenance.utils import safe_filename
        
        assert safe_filename('test file.txt') == 'test_file.txt'
        assert safe_filename('file/with\\invalid:chars') == 'file_with_invalid_chars'
        assert safe_filename('UPPERCASE.TXT') == 'uppercase.txt'
    
    def test_get_file_size_human(self):
        """Test conversión de tamaño de archivo a formato legible"""
        from apps.maintenance.utils import get_file_size_human
        
        assert get_file_size_human(1024) == '1.0 KB'
        assert get_file_size_human(1048576) == '1.0 MB'
        assert get_file_size_human(1073741824) == '1.0 GB'
    
    def test_cleanup_old_files(self):
        """Test limpieza de archivos antiguos"""
        from apps.maintenance.utils import cleanup_old_files
        import tempfile
        import os
        from datetime import datetime, timedelta
        
        # Crear archivo temporal
        with tempfile.NamedTemporaryFile(delete=False) as f:
            temp_file = f.name
        
        try:
            # Modificar fecha de modificación para que sea antigua
            old_time = datetime.now() - timedelta(days=8)
            os.utime(temp_file, (old_time.timestamp(), old_time.timestamp()))
            
            # Test limpieza (archivo más antiguo que 7 días)
            result = cleanup_old_files(os.path.dirname(temp_file), days=7)
            assert result['deleted'] == 1
            assert not os.path.exists(temp_file)
            
        finally:
            # Limpiar
            if os.path.exists(temp_file):
                os.unlink(temp_file)
