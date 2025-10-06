"""
Tests para vistas de CampusCare
"""
import pytest
import json
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

User = get_user_model()


class TestAuthenticationViews:
    """Tests para vistas de autenticación"""
    
    def test_login_view_get(self, client):
        """Test GET a la vista de login"""
        response = client.get('/auth/login/')
        assert response.status_code == 200
        assert 'Sign in with Google' in response.content.decode()
    
    def test_dashboard_view_requires_login(self, client):
        """Test que dashboard requiere autenticación"""
        response = client.get('/auth/dashboard/')
        assert response.status_code == 302  # Redirect to login
    
    def test_dashboard_view_authenticated(self, client, admin_user):
        """Test dashboard con usuario autenticado"""
        client.force_login(admin_user)
        response = client.get('/auth/dashboard/')
        assert response.status_code == 200


class TestAPIViews:
    """Tests para vistas de API"""
    
    def test_user_profile_api_requires_auth(self, api_client):
        """Test que user profile requiere autenticación"""
        response = api_client.get('/api/auth/user_profile/')
        assert response.status_code == 401
    
    def test_user_profile_api_authenticated(self, api_client, admin_user):
        """Test user profile con usuario autenticado"""
        api_client.force_authenticate(user=admin_user)
        response = api_client.get('/api/auth/user_profile/')
        assert response.status_code == 200
        assert response.data['username'] == admin_user.username
    
    def test_user_list_api_admin_only(self, api_client, tecnico_user):
        """Test que user list es solo para admins"""
        api_client.force_authenticate(user=tecnico_user)
        response = api_client.get('/api/auth/user_list/')
        assert response.status_code == 403
    
    def test_user_list_api_admin_access(self, api_client, admin_user):
        """Test user list con admin"""
        api_client.force_authenticate(user=admin_user)
        response = api_client.get('/api/auth/user_list/')
        assert response.status_code == 200


class TestMaintenanceAPIViews:
    """Tests para vistas de mantenimiento"""
    
    def test_room_list_api(self, api_client, admin_user, sample_room):
        """Test lista de salas"""
        api_client.force_authenticate(user=admin_user)
        response = api_client.get('/api/maintenance/rooms/')
        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]['name'] == sample_room.name
    
    def test_device_list_api(self, api_client, admin_user, sample_device):
        """Test lista de dispositivos"""
        api_client.force_authenticate(user=admin_user)
        response = api_client.get('/api/maintenance/devices/')
        assert response.status_code == 200
        assert len(response.data) == 1
        assert response.data[0]['name'] == sample_device.name
    
    def test_dashboard_data_api(self, api_client, admin_user, sample_room, sample_device):
        """Test datos del dashboard"""
        api_client.force_authenticate(user=admin_user)
        response = api_client.get('/api/maintenance/dashboard_data/')
        assert response.status_code == 200
        assert 'total_rooms' in response.data
        assert 'total_devices' in response.data
        assert response.data['total_rooms'] == 1
        assert response.data['total_devices'] == 1
    
    def test_network_scan_api(self, api_client, admin_user):
        """Test API de escaneo de red"""
        api_client.force_authenticate(user=admin_user)
        data = {
            'devices': [
                {
                    'ip': '192.168.1.100',
                    'mac': '00:11:22:33:44:55',
                    'name': 'Test PC'
                }
            ]
        }
        response = api_client.post('/api/maintenance/network_scan/', data, format='json')
        assert response.status_code == 200
    
    def test_device_report_api(self, api_client, admin_user, sample_device):
        """Test API de reporte de dispositivo"""
        api_client.force_authenticate(user=admin_user)
        data = {
            'device_name': sample_device.name,
            'metrics': {
                'cpu_usage': 50.0,
                'memory_usage': 75.0,
                'disk_usage': 60.0
            },
            'veyon_status': True,
            'wol_capable': True
        }
        response = api_client.post('/api/maintenance/device_report/', data, format='json')
        assert response.status_code == 200


class TestToursAPIViews:
    """Tests para vistas de tours"""
    
    def test_tour_list_api(self, api_client, admin_user):
        """Test lista de tours"""
        api_client.force_authenticate(user=admin_user)
        response = api_client.get('/api/tours/tours/')
        assert response.status_code == 200
        assert len(response.data) == 0  # No hay tours creados
    
    def test_tour_create_api(self, api_client, admin_user):
        """Test crear tour"""
        api_client.force_authenticate(user=admin_user)
        data = {
            'title': 'Test Tour',
            'description': 'Tour de prueba'
        }
        response = api_client.post('/api/tours/tours/', data, format='json')
        assert response.status_code == 201
        assert response.data['title'] == 'Test Tour'
    
    def test_tour_detail_api(self, api_client, admin_user):
        """Test detalle de tour"""
        # Crear tour primero
        api_client.force_authenticate(user=admin_user)
        data = {'title': 'Test Tour', 'description': 'Test Description'}
        create_response = api_client.post('/api/tours/tours/', data, format='json')
        tour_id = create_response.data['id']
        
        # Obtener detalle
        response = api_client.get(f'/api/tours/tours/{tour_id}/')
        assert response.status_code == 200
        assert response.data['title'] == 'Test Tour'


class TestPhysicalMappingViews:
    """Tests para vistas de mapeo físico"""
    
    def test_physical_mapping_view_get(self, client, admin_user, sample_room):
        """Test GET a la vista de mapeo físico"""
        client.force_login(admin_user)
        response = client.get('/maintenance/physical_mapping/')
        assert response.status_code == 200
    
    def test_physical_mapping_list_api(self, api_client, admin_user, sample_room):
        """Test API de lista de mapeos físicos"""
        api_client.force_authenticate(user=admin_user)
        response = api_client.get('/api/maintenance/physical_mappings/')
        assert response.status_code == 200
    
    def test_physical_mapping_create_api(self, api_client, admin_user, sample_room):
        """Test API de crear mapeo físico"""
        api_client.force_authenticate(user=admin_user)
        data = {
            'room': sample_room.id,
            'mac_address': '00:11:22:33:44:55',
            'physical_position': 'PC-01',
            'device_name': 'Test PC'
        }
        response = api_client.post('/api/maintenance/physical_mappings/', data, format='json')
        assert response.status_code == 201
        assert response.data['physical_position'] == 'PC-01'
