"""
Vistas para el módulo de mantenimiento
"""
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db.models import Count, Q
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from .models import Room, Device, Report, Metric, PhysicalMapping
from .serializers import (
    RoomSerializer, DeviceSerializer, ReportSerializer, 
    MetricSerializer, PhysicalMappingSerializer, DashboardSerializer
)
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class IsMaintenanceStaff(BasePermission):
    """El inventario institucional solo es accesible para técnicos y administradores."""

    def has_permission(self, request, view):
        try:
            return bool(request.user.is_authenticated and (request.user.is_superuser or request.user.role in ("admin", "tecnico")))
        except (AttributeError, TypeError):
            return False


class RoomListView(generics.ListCreateAPIView):
    """Lista y crea salas"""
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    permission_classes = [IsMaintenanceStaff]


class RoomDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Detalle, actualiza y elimina una sala"""
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    permission_classes = [IsMaintenanceStaff]


class DeviceListView(generics.ListCreateAPIView):
    """Lista y crea dispositivos"""
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    permission_classes = [IsMaintenanceStaff]


class DeviceDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Detalle, actualiza y elimina un dispositivo"""
    queryset = Device.objects.all()
    serializer_class = DeviceSerializer
    permission_classes = [IsMaintenanceStaff]


class ReportListView(generics.ListCreateAPIView):
    """Lista y crea reportes"""
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [IsMaintenanceStaff]


class ReportDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Detalle, actualiza y elimina un reporte"""
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [IsMaintenanceStaff]


class MetricListView(generics.ListCreateAPIView):
    """Lista y crea métricas"""
    queryset = Metric.objects.all()
    serializer_class = MetricSerializer
    permission_classes = [IsMaintenanceStaff]


class PhysicalMappingListView(generics.ListCreateAPIView):
    """Lista y crea mapeos físicos"""
    queryset = PhysicalMapping.objects.all()
    serializer_class = PhysicalMappingSerializer
    permission_classes = [IsMaintenanceStaff]


class PhysicalMappingDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Detalle, actualiza y elimina un mapeo físico"""
    queryset = PhysicalMapping.objects.all()
    serializer_class = PhysicalMappingSerializer
    permission_classes = [IsMaintenanceStaff]


@api_view(['GET'])
@permission_classes([IsMaintenanceStaff])
def dashboard_data(request):
    """Obtiene datos para el dashboard"""
    try:
        # Estadísticas básicas
        total_rooms = Room.objects.count()
        total_devices = Device.objects.count()
        active_reports = Report.objects.filter(status='open').count()
        total_tours = 0  # Placeholder para tours
        
        # Salas con información adicional
        rooms = Room.objects.annotate(
            devices_count=Count('device'),
            active_reports_count=Count('device__report', filter=Q(device__report__status='open'))
        )
        
        # Reportes recientes
        recent_reports = Report.objects.select_related('device', 'reported_by').order_by('-created_at')[:10]
        
        # Resumen de estado de dispositivos
        device_status_summary = {
            'green': Device.objects.filter(status='green').count(),
            'yellow': Device.objects.filter(status='yellow').count(),
            'red': Device.objects.filter(status='red').count()
        }
        
        data = {
            'total_rooms': total_rooms,
            'total_devices': total_devices,
            'active_reports': active_reports,
            'total_tours': total_tours,
            'rooms': rooms,
            'recent_reports': recent_reports,
            'device_status_summary': device_status_summary
        }
        
        serializer = DashboardSerializer(data)
        return Response(serializer.data)
        
    except Exception as e:
        logger.error(f"Error en dashboard_data: {e}")
        return Response(
            {'error': 'Error interno del servidor'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsMaintenanceStaff])
def room_devices(request, room_id):
    """Obtiene dispositivos de una sala específica"""
    try:
        room = Room.objects.get(id=room_id)
        devices = Device.objects.filter(room=room)
        serializer = DeviceSerializer(devices, many=True)
        return Response(serializer.data)
    except Room.DoesNotExist:
        return Response(
            {'error': 'Sala no encontrada'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsMaintenanceStaff])
def device_status_update(request, device_id):
    """Actualiza el estado de un dispositivo"""
    try:
        device = Device.objects.get(id=device_id)
        new_status = request.data.get('status')
        
        if new_status not in ['green', 'yellow', 'red']:
            return Response(
                {'error': 'Estado inválido'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        device.status = new_status
        device.save()
        
        serializer = DeviceSerializer(device)
        return Response(serializer.data)
        
    except Device.DoesNotExist:
        return Response(
            {'error': 'Dispositivo no encontrado'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsMaintenanceStaff])
def network_scan(request):
    """Recibe resultados de escaneo de red"""
    try:
        devices_data = request.data.get('devices', [])
        created_count = 0
        
        for device_data in devices_data:
            ip = device_data.get('ip')
            mac = device_data.get('mac')
            name = device_data.get('name', f'PC-{ip.split(".")[-1]}')
            
            if ip and mac:
                device, created = Device.objects.get_or_create(
                    mac_address=mac,
                    defaults={
                        'name': name,
                        'ip_address': ip,
                        'device_type': 'computer',
                        'status': 'green'
                    }
                )
                if created:
                    created_count += 1
        
        return Response({
            'message': f'Procesados {len(devices_data)} dispositivos',
            'created': created_count
        })
        
    except Exception as e:
        logger.error(f"Error en network_scan: {e}")
        return Response(
            {'error': 'Error procesando escaneo'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsMaintenanceStaff])
def device_report(request):
    """Recibe reportes de monitoreo de dispositivos"""
    try:
        device_name = request.data.get('device_name')
        metrics_data = request.data.get('metrics', {})
        veyon_status = request.data.get('veyon_status', False)
        wol_capable = request.data.get('wol_capable', False)
        
        if not device_name:
            return Response(
                {'error': 'Nombre de dispositivo requerido'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Buscar o crear dispositivo
        device, created = Device.objects.get_or_create(
            name=device_name,
            defaults={
                'device_type': 'computer',
                'status': 'green'
            }
        )
        
        # Actualizar métricas si se proporcionan
        if metrics_data:
            Metric.objects.create(
                device=device,
                cpu_usage=metrics_data.get('cpu_usage', 0),
                memory_usage=metrics_data.get('memory_usage', 0),
                disk_usage=metrics_data.get('disk_usage', 0),
                network_usage=metrics_data.get('network_usage', 0),
                veyon_status=veyon_status,
                wol_capable=wol_capable
            )
            
            # Actualizar estado del dispositivo basado en métricas
            from .utils import calculate_device_status
            device.status = calculate_device_status(metrics_data)
            device.save()
        
        return Response({
            'message': 'Reporte procesado correctamente',
            'device_id': device.id,
            'created': created
        })
        
    except Exception as e:
        logger.error(f"Error en device_report: {e}")
        return Response(
            {'error': 'Error procesando reporte'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def physical_mapping_view(request):
    """Vista web para mapeo físico"""
    return render(request, 'physical_mapping.html')


@api_view(['GET'])
@permission_classes([IsMaintenanceStaff])
def physical_mappings_by_room(request, room_id):
    """Obtiene mapeos físicos por sala"""
    try:
        mappings = PhysicalMapping.objects.filter(room_id=room_id)
        serializer = PhysicalMappingSerializer(mappings, many=True)
        return Response(serializer.data)
    except Exception as e:
        logger.error(f"Error en physical_mappings_by_room: {e}")
        return Response(
            {'error': 'Error obteniendo mapeos'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsMaintenanceStaff])
def physical_mappings_by_mac(request, mac_address):
    """Obtiene mapeo físico por MAC address"""
    try:
        mapping = PhysicalMapping.objects.get(mac_address=mac_address)
        serializer = PhysicalMappingSerializer(mapping)
        return Response(serializer.data)
    except PhysicalMapping.DoesNotExist:
        return Response(
            {'error': 'Mapeo no encontrado'}, 
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsMaintenanceStaff])
def physical_mappings_bulk_create(request):
    """Crea múltiples mapeos físicos"""
    try:
        mappings_data = request.data.get('mappings', [])
        created_mappings = []
        
        for mapping_data in mappings_data:
            serializer = PhysicalMappingSerializer(data=mapping_data)
            if serializer.is_valid():
                mapping = serializer.save()
                created_mappings.append(mapping)
            else:
                return Response(
                    {'error': f'Datos inválidos: {serializer.errors}'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response({
            'message': f'Creados {len(created_mappings)} mapeos',
            'created': PhysicalMappingSerializer(created_mappings, many=True).data
        })
        
    except Exception as e:
        logger.error(f"Error en physical_mappings_bulk_create: {e}")
        return Response(
            {'error': 'Error creando mapeos'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def health_check(request):
    """Health check endpoint para monitoreo"""
    try:
        # Verificar conexión a base de datos
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        
        return JsonResponse({
            'status': 'healthy',
            'database': 'connected',
            'timestamp': str(datetime.now())
        })
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JsonResponse({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': str(datetime.now())
        }, status=500)
