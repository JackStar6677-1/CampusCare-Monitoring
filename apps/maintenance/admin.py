"""
Configuración del admin para la aplicación de mantenimiento
"""

from django.contrib import admin
from .models import Room, Device, Report, Metric, PhysicalMapping


class DeviceInline(admin.TabularInline):
    model = Device
    extra = 0
    fields = ['name', 'device_type', 'ip_address', 'status', 'is_active']


class MetricInline(admin.TabularInline):
    model = Metric
    extra = 0
    fields = ['metric_name', 'metric_value', 'unit', 'recorded_at']
    readonly_fields = ['recorded_at']


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'building', 'floor', 'status', 'is_active']
    list_filter = ['is_active', 'building', 'created_at']
    search_fields = ['name', 'description', 'building']
    inlines = [DeviceInline]


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ['name', 'room', 'device_type', 'status', 'last_check', 'is_active']
    list_filter = ['device_type', 'status', 'is_active', 'room']
    search_fields = ['name', 'ip_address', 'mac_address']
    inlines = [MetricInline]


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['title', 'device', 'report_type', 'priority', 'status', 'reported_by', 'assigned_to', 'created_at']
    list_filter = ['report_type', 'priority', 'status', 'created_at']
    search_fields = ['title', 'description']
    readonly_fields = ['created_at', 'updated_at', 'resolved_at']


@admin.register(PhysicalMapping)
class PhysicalMappingAdmin(admin.ModelAdmin):
    list_display = ['device_name', 'mac_address', 'physical_position', 'room', 'is_active']
    list_filter = ['room', 'is_active', 'created_at']
    search_fields = ['device_name', 'mac_address']
    ordering = ['room', 'physical_position']


@admin.register(Metric)
class MetricAdmin(admin.ModelAdmin):
    list_display = ['device', 'metric_name', 'metric_value', 'unit', 'recorded_at']
    list_filter = ['metric_name', 'device', 'recorded_at']
    search_fields = ['metric_name', 'device__name']
    readonly_fields = ['recorded_at']
