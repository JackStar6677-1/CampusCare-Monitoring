"""
Tests para serializers de CampusCare
"""
import pytest
from rest_framework.exceptions import ValidationError
from apps.accounts.serializers import UserSerializer, UserProfileSerializer
from apps.maintenance.serializers import (
    RoomSerializer, DeviceSerializer, ReportSerializer, 
    MetricSerializer, PhysicalMappingSerializer, DashboardSerializer
)
from apps.tours.serializers import TourSerializer, SlideSerializer, HotspotSerializer


class TestUserSerializers:
    """Tests para serializers de usuarios"""
    
    def test_user_serializer(self, admin_user):
        """Test UserSerializer"""
        serializer = UserSerializer(admin_user)
        data = serializer.data
        
        assert data['username'] == admin_user.username
        assert data['email'] == admin_user.email
        assert data['role'] == admin_user.role
        assert 'password' not in data  # Password no debe estar en la respuesta
    
    def test_user_profile_serializer(self, admin_user):
        """Test UserProfileSerializer"""
        serializer = UserProfileSerializer(admin_user)
        data = serializer.data
        
        assert data['username'] == admin_user.username
        assert data['email'] == admin_user.email
        assert data['full_name'] == admin_user.full_name
    
    def test_user_serializer_validation(self):
        """Test validación de UserSerializer"""
        data = {
            'username': 'testuser',
            'email': 'invalid-email',  # Email inválido
            'role': 'invalid_role'     # Rol inválido
        }
        serializer = UserSerializer(data=data)
        assert not serializer.is_valid()
        assert 'email' in serializer.errors


class TestMaintenanceSerializers:
    """Tests para serializers de mantenimiento"""
    
    def test_room_serializer(self, sample_room):
        """Test RoomSerializer"""
        serializer = RoomSerializer(sample_room)
        data = serializer.data
        
        assert data['name'] == sample_room.name
        assert data['description'] == sample_room.description
        assert data['capacity'] == sample_room.capacity
        assert 'devices_count' in data
        assert 'active_reports_count' in data
    
    def test_device_serializer(self, sample_device):
        """Test DeviceSerializer"""
        serializer = DeviceSerializer(sample_device)
        data = serializer.data
        
        assert data['name'] == sample_device.name
        assert data['device_type'] == sample_device.device_type
        assert data['mac_address'] == sample_device.mac_address
        assert data['ip_address'] == sample_device.ip_address
        assert 'room_name' in data
        assert 'reports_count' in data
        assert 'latest_metrics' in data
        assert 'status' in data
    
    def test_report_serializer(self, sample_device, admin_user):
        """Test ReportSerializer"""
        from apps.maintenance.models import Report
        report = Report.objects.create(
            device=sample_device,
            issue_type='hardware',
            description='Test report',
            reported_by=admin_user,
            priority='high'
        )
        
        serializer = ReportSerializer(report)
        data = serializer.data
        
        assert data['issue_type'] == 'hardware'
        assert data['description'] == 'Test report'
        assert data['priority'] == 'high'
        assert data['status'] == 'open'
        assert 'device_name' in data
        assert 'reported_by_name' in data
    
    def test_metric_serializer(self, sample_device):
        """Test MetricSerializer"""
        from apps.maintenance.models import Metric
        metric = Metric.objects.create(
            device=sample_device,
            cpu_usage=75.5,
            memory_usage=60.0,
            disk_usage=45.0,
            network_usage=10.0
        )
        
        serializer = MetricSerializer(metric)
        data = serializer.data
        
        assert data['cpu_usage'] == 75.5
        assert data['memory_usage'] == 60.0
        assert data['disk_usage'] == 45.0
        assert data['network_usage'] == 10.0
        assert 'device_name' in data
    
    def test_physical_mapping_serializer(self, sample_room):
        """Test PhysicalMappingSerializer"""
        from apps.maintenance.models import PhysicalMapping
        mapping = PhysicalMapping.objects.create(
            room=sample_room,
            mac_address='00:11:22:33:44:55',
            physical_position='PC-01',
            device_name='Test PC'
        )
        
        serializer = PhysicalMappingSerializer(mapping)
        data = serializer.data
        
        assert data['mac_address'] == '00:11:22:33:44:55'
        assert data['physical_position'] == 'PC-01'
        assert data['device_name'] == 'Test PC'
        assert 'room_name' in data
    
    def test_dashboard_serializer(self, sample_room, sample_device):
        """Test DashboardSerializer"""
        data = {
            'total_rooms': 1,
            'total_devices': 1,
            'active_reports': 0,
            'total_tours': 0,
            'rooms': [sample_room],
            'recent_reports': [],
            'device_status_summary': {'green': 1, 'yellow': 0, 'red': 0}
        }
        
        serializer = DashboardSerializer(data)
        serialized_data = serializer.data
        
        assert serialized_data['total_rooms'] == 1
        assert serialized_data['total_devices'] == 1
        assert serialized_data['active_reports'] == 0
        assert 'rooms' in serialized_data
        assert 'recent_reports' in serialized_data
        assert 'device_status_summary' in serialized_data


class TestToursSerializers:
    """Tests para serializers de tours"""
    
    def test_tour_serializer(self, admin_user):
        """Test TourSerializer"""
        from apps.tours.models import Tour
        tour = Tour.objects.create(
            title='Test Tour',
            description='Test Description',
            created_by=admin_user
        )
        
        serializer = TourSerializer(tour)
        data = serializer.data
        
        assert data['title'] == 'Test Tour'
        assert data['description'] == 'Test Description'
        assert data['is_active'] == True
        assert 'slides_count' in data
        assert 'created_by_name' in data
    
    def test_slide_serializer(self, admin_user):
        """Test SlideSerializer"""
        from apps.tours.models import Tour, Slide
        tour = Tour.objects.create(
            title='Test Tour',
            created_by=admin_user
        )
        slide = Slide.objects.create(
            tour=tour,
            title='Test Slide',
            image='test.jpg',
            order=1
        )
        
        serializer = SlideSerializer(slide)
        data = serializer.data
        
        assert data['title'] == 'Test Slide'
        assert data['image'] == 'test.jpg'
        assert data['order'] == 1
        assert 'tour_title' in data
        assert 'hotspots_count' in data
    
    def test_hotspot_serializer(self, admin_user):
        """Test HotspotSerializer"""
        from apps.tours.models import Tour, Slide, Hotspot
        tour = Tour.objects.create(
            title='Test Tour',
            created_by=admin_user
        )
        slide = Slide.objects.create(
            tour=tour,
            title='Test Slide',
            order=1
        )
        hotspot = Hotspot.objects.create(
            slide=slide,
            title='Test Hotspot',
            description='Test Description',
            x_position=100,
            y_position=200
        )
        
        serializer = HotspotSerializer(hotspot)
        data = serializer.data
        
        assert data['title'] == 'Test Hotspot'
        assert data['description'] == 'Test Description'
        assert data['x_position'] == 100
        assert data['y_position'] == 200
        assert 'slide_title' in data


class TestSerializerValidation:
    """Tests de validación de serializers"""
    
    def test_device_serializer_validation(self, sample_room):
        """Test validación de DeviceSerializer"""
        data = {
            'name': '',  # Nombre vacío
            'device_type': 'invalid_type',  # Tipo inválido
            'room': sample_room.id,
            'mac_address': 'invalid_mac',  # MAC inválida
            'ip_address': 'invalid_ip'  # IP inválida
        }
        serializer = DeviceSerializer(data=data)
        assert not serializer.is_valid()
        assert 'name' in serializer.errors
        assert 'device_type' in serializer.errors
        assert 'mac_address' in serializer.errors
        assert 'ip_address' in serializer.errors
    
    def test_report_serializer_validation(self, sample_device, admin_user):
        """Test validación de ReportSerializer"""
        data = {
            'device': sample_device.id,
            'issue_type': 'invalid_type',  # Tipo inválido
            'description': '',  # Descripción vacía
            'reported_by': admin_user.id,
            'priority': 'invalid_priority'  # Prioridad inválida
        }
        serializer = ReportSerializer(data=data)
        assert not serializer.is_valid()
        assert 'issue_type' in serializer.errors
        assert 'description' in serializer.errors
        assert 'priority' in serializer.errors
