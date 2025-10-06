"""
Configuración de pytest para CampusCare
"""
import os
import sys
import pytest
import django
from django.conf import settings
from django.test.utils import get_runner

# Agregar el directorio raíz del proyecto al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campuscare.settings')
django.setup()

@pytest.fixture(scope='session')
def django_db_setup(django_db_setup, django_db_blocker):
    """Configuración de base de datos para tests"""
    pass

@pytest.fixture
def api_client():
    """Cliente API para tests"""
    from rest_framework.test import APIClient
    return APIClient()

@pytest.fixture
def admin_user():
    """Usuario administrador para tests"""
    from apps.accounts.models import User
    return User.objects.create_user(
        username='admin',
        email='admin@test.com',
        password='testpass123',
        role='admin'
    )

@pytest.fixture
def tecnico_user():
    """Usuario técnico para tests"""
    from apps.accounts.models import User
    return User.objects.create_user(
        username='tecnico',
        email='tecnico@test.com',
        password='testpass123',
        role='tecnico'
    )

@pytest.fixture
def sample_room():
    """Sala de ejemplo para tests"""
    from apps.maintenance.models import Room
    return Room.objects.create(
        name='Sala Test',
        description='Sala de prueba',
        capacity=20
    )

@pytest.fixture
def sample_device(sample_room):
    """Dispositivo de ejemplo para tests"""
    from apps.maintenance.models import Device
    return Device.objects.create(
        name='PC-Test-01',
        device_type='computer',
        room=sample_room,
        mac_address='00:11:22:33:44:55',
        ip_address='192.168.1.100'
    )
