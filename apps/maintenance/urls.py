"""
URLs para la aplicación de mantenimiento
"""

from django.urls import path
from . import views

app_name = 'maintenance'

urlpatterns = [
    # API endpoints para salas
    path('rooms/', views.RoomListView.as_view(), name='room_list'),
    path('rooms/<int:pk>/', views.RoomDetailView.as_view(), name='room_detail'),
    path('rooms/<int:room_id>/devices/', views.room_devices, name='room_devices'),
    
    # API endpoints para dispositivos
    path('devices/', views.DeviceListView.as_view(), name='device_list'),
    path('devices/<int:pk>/', views.DeviceDetailView.as_view(), name='device_detail'),
    path('devices/<int:device_id>/status/', views.device_status_update, name='device_status_update'),
    path('devices/<int:device_id>/metrics/', views.MetricListView.as_view(), name='device_metrics'),
    
    # API endpoints para reportes
    path('reports/', views.ReportListView.as_view(), name='report_list'),
    path('reports/<int:pk>/', views.ReportDetailView.as_view(), name='report_detail'),
    path('report/', views.device_report, name='device_report'),
    path('network_scan/', views.network_scan, name='network_scan'),
    
    # Dashboard
    path('dashboard/', views.dashboard_data, name='dashboard_data'),
    
    # Mapeo físico
    path('physical-mapping/', views.physical_mapping_view, name='physical_mapping_view'),
    path('physical_mappings/', views.PhysicalMappingListView.as_view(), name='physical_mapping_list'),
    path('physical_mappings/<int:pk>/', views.PhysicalMappingDetailView.as_view(), name='physical_mapping_detail'),
    path('physical_mappings/room/<int:room_id>/', views.physical_mappings_by_room, name='physical_mappings_by_room'),
    path('physical_mappings/bulk/', views.physical_mappings_bulk_create, name='bulk_create_physical_mappings'),
    path('physical_mappings/mac/<str:mac_address>/', views.physical_mappings_by_mac, name='physical_mapping_by_mac'),
    
    # Health check
    path('health/', views.health_check, name='health_check'),
]
