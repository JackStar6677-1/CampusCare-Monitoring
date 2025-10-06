"""
Serializers para la aplicación de mantenimiento
"""

from rest_framework import serializers
from .models import Room, Device, Report, Metric, PhysicalMapping


class MetricSerializer(serializers.ModelSerializer):
    """
    Serializer para métricas de dispositivos
    """
    class Meta:
        model = Metric
        fields = ['id', 'metric_name', 'metric_value', 'unit', 'metadata', 'recorded_at']


class DeviceSerializer(serializers.ModelSerializer):
    """
    Serializer para dispositivos
    """
    room_name = serializers.SerializerMethodField()
    reports_count = serializers.SerializerMethodField()
    latest_metrics = serializers.SerializerMethodField()
    
    class Meta:
        model = Device
        fields = [
            'id', 'name', 'device_type', 'room', 'room_name', 'ip_address',
            'mac_address', 'status', 'last_check', 'is_active', 'reports_count',
            'latest_metrics', 'created_at'
        ]
    
    def get_room_name(self, obj):
        return obj.room.name
    
    def get_reports_count(self, obj):
        return obj.reports.filter(status__in=['open', 'in_progress']).count()
    
    def get_latest_metrics(self, obj):
        latest_metrics = obj.metrics.all()[:5]  # Últimas 5 métricas
        return MetricSerializer(latest_metrics, many=True).data


class ReportSerializer(serializers.ModelSerializer):
    """
    Serializer para reportes de mantenimiento
    """
    device_name = serializers.SerializerMethodField()
    room_name = serializers.SerializerMethodField()
    reported_by_name = serializers.SerializerMethodField()
    assigned_to_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Report
        fields = [
            'id', 'title', 'description', 'report_type', 'priority', 'status',
            'device', 'device_name', 'room_name', 'reported_by', 'reported_by_name',
            'assigned_to', 'assigned_to_name', 'metadata', 'created_at', 'updated_at',
            'resolved_at'
        ]
        read_only_fields = ['reported_by', 'created_at', 'updated_at']
    
    def get_device_name(self, obj):
        return obj.device.name
    
    def get_room_name(self, obj):
        return obj.device.room.name
    
    def get_reported_by_name(self, obj):
        return obj.reported_by.full_name
    
    def get_assigned_to_name(self, obj):
        return obj.assigned_to.full_name if obj.assigned_to else None


class RoomSerializer(serializers.ModelSerializer):
    """
    Serializer para salas
    """
    status = serializers.ReadOnlyField()
    devices_count = serializers.SerializerMethodField()
    active_reports_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Room
        fields = [
            'id', 'name', 'description', 'floor', 'building', 'capacity',
            'is_active', 'status', 'devices_count', 'active_reports_count',
            'created_at', 'updated_at'
        ]
    
    def get_devices_count(self, obj):
        return obj.devices.filter(is_active=True).count()
    
    def get_active_reports_count(self, obj):
        return Report.objects.filter(
            device__room=obj,
            status__in=['open', 'in_progress']
        ).count()


class PhysicalMappingSerializer(serializers.ModelSerializer):
    """
    Serializer para mapeo físico de dispositivos
    """
    room_name = serializers.CharField(source='room.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.name', read_only=True)
    
    class Meta:
        model = PhysicalMapping
        fields = [
            'id', 'mac_address', 'physical_position', 'device_name', 
            'room', 'room_name', 'is_active', 'created_by', 'created_by_name', 'created_at'
        ]
        read_only_fields = ['created_by', 'created_at']


class DashboardSerializer(serializers.Serializer):
    """
    Serializer para datos del dashboard
    """
    total_rooms = serializers.IntegerField()
    total_devices = serializers.IntegerField()
    active_reports = serializers.IntegerField()
    devices_by_status = serializers.DictField()
    rooms_by_status = serializers.DictField()
    recent_reports = ReportSerializer(many=True)
    room_status_summary = serializers.ListField()
