"""
Modelos para la aplicación de mantenimiento inteligente
"""

from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Room(models.Model):
    """
    Modelo para representar una sala o espacio del campus
    """
    name = models.CharField(max_length=100, verbose_name='Nombre de la sala')
    description = models.TextField(blank=True, null=True, verbose_name='Descripción')
    floor = models.CharField(max_length=50, blank=True, null=True, verbose_name='Piso')
    building = models.CharField(max_length=100, blank=True, null=True, verbose_name='Edificio')
    capacity = models.PositiveIntegerField(blank=True, null=True, verbose_name='Capacidad')
    is_active = models.BooleanField(default=True, verbose_name='Activa')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Sala'
        verbose_name_plural = 'Salas'
        ordering = ['building', 'floor', 'name']
    
    def __str__(self):
        return f"{self.building} - {self.name}" if self.building else self.name
    
    @property
    def status(self):
        """
        Calcula el estado general de la sala basado en sus dispositivos
        """
        devices = self.devices.filter(is_active=True)
        if not devices.exists():
            return 'unknown'
        
        statuses = [device.status for device in devices]
        
        if 'red' in statuses:
            return 'red'
        elif 'yellow' in statuses:
            return 'yellow'
        elif all(status == 'green' for status in statuses):
            return 'green'
        else:
            return 'yellow'


class PhysicalMapping(models.Model):
    """
    Modelo para mapear MAC addresses a posiciones físicas (configurado manualmente por admin)
    """
    mac_address = models.CharField(max_length=17, unique=True, verbose_name='Dirección MAC')
    physical_position = models.IntegerField(verbose_name='Posición física')
    device_name = models.CharField(max_length=100, verbose_name='Nombre del dispositivo')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, verbose_name='Sala')
    is_active = models.BooleanField(default=True, verbose_name='Activo')
    created_by = models.ForeignKey('accounts.User', on_delete=models.CASCADE, verbose_name='Creado por')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Mapeo Físico'
        verbose_name_plural = 'Mapeos Físicos'
        ordering = ['room', 'physical_position']
    
    def __str__(self):
        return f"{self.device_name} (MAC: {self.mac_address}) - Posición {self.physical_position}"


class Device(models.Model):
    """
    Modelo para representar dispositivos o equipos en las salas
    """
    DEVICE_TYPES = (
        ('pc', 'Computador'),
        ('projector', 'Proyector'),
        ('network', 'Red'),
        ('printer', 'Impresora'),
        ('router', 'Router'),
        ('switch', 'Switch'),
        ('laptop', 'Laptop'),
        ('other', 'Otro'),
    )
    
    STATUS_CHOICES = (
        ('green', 'Funcionando'),
        ('yellow', 'Advertencia'),
        ('red', 'Error'),
        ('offline', 'Desconectado'),
    )
    
    name = models.CharField(max_length=100, verbose_name='Nombre del dispositivo')
    device_type = models.CharField(max_length=20, choices=DEVICE_TYPES, verbose_name='Tipo')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='devices', verbose_name='Sala')
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name='Dirección IP')
    mac_address = models.CharField(max_length=17, blank=True, null=True, verbose_name='Dirección MAC')
    physical_position = models.IntegerField(blank=True, null=True, verbose_name='Posición física')
    computer_name = models.CharField(max_length=100, blank=True, null=True, verbose_name='Nombre del equipo')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='green', verbose_name='Estado')
    last_check = models.DateTimeField(blank=True, null=True, verbose_name='Última verificación')
    has_veyon = models.BooleanField(default=False, verbose_name='Tiene Veyon')
    has_wake_on_lan = models.BooleanField(default=False, verbose_name='Soporta Wake-on-LAN')
    is_active = models.BooleanField(default=True, verbose_name='Activo')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Dispositivo'
        verbose_name_plural = 'Dispositivos'
        ordering = ['room', 'device_type', 'name']
    
    def __str__(self):
        return f"{self.room.name} - {self.name}"


class Report(models.Model):
    """
    Modelo para reportes de mantenimiento
    """
    REPORT_TYPES = (
        ('fault', 'Falla'),
        ('maintenance', 'Mantenimiento'),
        ('metric', 'Métrica'),
        ('inspection', 'Inspección'),
    )
    
    PRIORITY_CHOICES = (
        ('low', 'Baja'),
        ('medium', 'Media'),
        ('high', 'Alta'),
        ('critical', 'Crítica'),
    )
    
    STATUS_CHOICES = (
        ('open', 'Abierto'),
        ('in_progress', 'En Progreso'),
        ('resolved', 'Resuelto'),
        ('closed', 'Cerrado'),
    )
    
    title = models.CharField(max_length=200, verbose_name='Título')
    description = models.TextField(verbose_name='Descripción')
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES, verbose_name='Tipo de reporte')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium', verbose_name='Prioridad')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open', verbose_name='Estado')
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='reports', verbose_name='Dispositivo')
    reported_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reported_reports', verbose_name='Reportado por')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_reports', verbose_name='Asignado a')
    metadata = models.JSONField(default=dict, blank=True, verbose_name='Metadatos adicionales')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(blank=True, null=True, verbose_name='Resuelto en')
    
    class Meta:
        verbose_name = 'Reporte'
        verbose_name_plural = 'Reportes'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.device.name} - {self.title}"
    
    def save(self, *args, **kwargs):
        if self.status in ['resolved', 'closed'] and not self.resolved_at:
            from django.utils import timezone
            self.resolved_at = timezone.now()
        super().save(*args, **kwargs)


class Metric(models.Model):
    """
    Modelo para métricas de dispositivos
    """
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='metrics', verbose_name='Dispositivo')
    metric_name = models.CharField(max_length=100, verbose_name='Nombre de la métrica')
    metric_value = models.FloatField(verbose_name='Valor')
    unit = models.CharField(max_length=20, blank=True, null=True, verbose_name='Unidad')
    metadata = models.JSONField(default=dict, blank=True, verbose_name='Metadatos')
    recorded_at = models.DateTimeField(auto_now_add=True, verbose_name='Registrado en')
    
    class Meta:
        verbose_name = 'Métrica'
        verbose_name_plural = 'Métricas'
        ordering = ['-recorded_at']
    
    def __str__(self):
        return f"{self.device.name} - {self.metric_name}: {self.metric_value}"
