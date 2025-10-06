"""
Tests para modelos de CampusCare
"""
import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from apps.accounts.models import User
from apps.maintenance.models import Room, Device, Report, Metric, PhysicalMapping
from apps.tours.models import Tour, Slide, Hotspot


class TestUserModel:
    """Tests para el modelo User"""
    
    def test_create_user(self):
        """Test crear usuario básico"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        assert user.username == 'testuser'
        assert user.email == 'test@example.com'
        assert user.check_password('testpass123')
        assert user.role == 'estudiante'  # Valor por defecto
    
    def test_create_superuser(self):
        """Test crear superusuario"""
        user = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        assert user.is_superuser
        assert user.is_staff
        assert user.role == 'admin'
    
    def test_full_name_property(self):
        """Test propiedad full_name"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            first_name='Juan',
            last_name='Pérez'
        )
        assert user.full_name == 'Juan Pérez'
    
    def test_role_checks(self):
        """Test métodos de verificación de roles"""
        admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            role='admin'
        )
        tecnico_user = User.objects.create_user(
            username='tecnico',
            email='tecnico@example.com',
            role='tecnico'
        )
        
        assert admin_user.is_admin()
        assert not admin_user.is_tecnico()
        assert tecnico_user.is_tecnico()
        assert not tecnico_user.is_admin()


class TestRoomModel:
    """Tests para el modelo Room"""
    
    def test_create_room(self):
        """Test crear sala"""
        room = Room.objects.create(
            name='Sala 101',
            description='Sala de computación',
            capacity=30
        )
        assert room.name == 'Sala 101'
        assert room.capacity == 30
        assert str(room) == 'Sala 101'
    
    def test_room_str_representation(self):
        """Test representación string de sala"""
        room = Room.objects.create(name='Sala Test')
        assert str(room) == 'Sala Test'


class TestDeviceModel:
    """Tests para el modelo Device"""
    
    def test_create_device(self, sample_room):
        """Test crear dispositivo"""
        device = Device.objects.create(
            name='PC-01',
            device_type='computer',
            room=sample_room,
            mac_address='00:11:22:33:44:55',
            ip_address='192.168.1.100'
        )
        assert device.name == 'PC-01'
        assert device.device_type == 'computer'
        assert device.room == sample_room
        assert device.mac_address == '00:11:22:33:44:55'
    
    def test_device_str_representation(self, sample_room):
        """Test representación string de dispositivo"""
        device = Device.objects.create(
            name='PC-Test',
            device_type='computer',
            room=sample_room
        )
        assert str(device) == 'PC-Test'


class TestReportModel:
    """Tests para el modelo Report"""
    
    def test_create_report(self, sample_device, admin_user):
        """Test crear reporte"""
        report = Report.objects.create(
            device=sample_device,
            issue_type='hardware',
            description='Problema con el teclado',
            reported_by=admin_user,
            priority='medium'
        )
        assert report.device == sample_device
        assert report.issue_type == 'hardware'
        assert report.priority == 'medium'
        assert report.status == 'open'
    
    def test_report_str_representation(self, sample_device, admin_user):
        """Test representación string de reporte"""
        report = Report.objects.create(
            device=sample_device,
            issue_type='hardware',
            description='Test report',
            reported_by=admin_user
        )
        assert 'Test report' in str(report)


class TestTourModel:
    """Tests para el modelo Tour"""
    
    def test_create_tour(self, admin_user):
        """Test crear tour virtual"""
        tour = Tour.objects.create(
            title='Tour Sala 101',
            description='Recorrido virtual de la sala',
            created_by=admin_user
        )
        assert tour.title == 'Tour Sala 101'
        assert tour.created_by == admin_user
        assert tour.is_active == True
    
    def test_tour_str_representation(self, admin_user):
        """Test representación string de tour"""
        tour = Tour.objects.create(
            title='Test Tour',
            created_by=admin_user
        )
        assert str(tour) == 'Test Tour'


class TestSlideModel:
    """Tests para el modelo Slide"""
    
    def test_create_slide(self, admin_user):
        """Test crear slide"""
        tour = Tour.objects.create(
            title='Test Tour',
            created_by=admin_user
        )
        slide = Slide.objects.create(
            tour=tour,
            title='Slide 1',
            image='test_image.jpg',
            order=1
        )
        assert slide.tour == tour
        assert slide.title == 'Slide 1'
        assert slide.order == 1
    
    def test_slide_str_representation(self, admin_user):
        """Test representación string de slide"""
        tour = Tour.objects.create(
            title='Test Tour',
            created_by=admin_user
        )
        slide = Slide.objects.create(
            tour=tour,
            title='Test Slide',
            order=1
        )
        assert 'Test Slide' in str(slide)


class TestPhysicalMappingModel:
    """Tests para el modelo PhysicalMapping"""
    
    def test_create_physical_mapping(self, sample_room):
        """Test crear mapeo físico"""
        mapping = PhysicalMapping.objects.create(
            room=sample_room,
            mac_address='00:11:22:33:44:55',
            physical_position='PC-01',
            device_name='Test PC'
        )
        assert mapping.room == sample_room
        assert mapping.mac_address == '00:11:22:33:44:55'
        assert mapping.physical_position == 'PC-01'
    
    def test_physical_mapping_str_representation(self, sample_room):
        """Test representación string de mapeo físico"""
        mapping = PhysicalMapping.objects.create(
            room=sample_room,
            mac_address='00:11:22:33:44:55',
            physical_position='PC-01'
        )
        assert 'PC-01' in str(mapping)
