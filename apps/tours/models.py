"""
Modelos para la aplicación de tours (recorridos virtuales)
"""

from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Tour(models.Model):
    """
    Modelo para representar un recorrido virtual
    """
    title = models.CharField(max_length=200, verbose_name='Título')
    description = models.TextField(verbose_name='Descripción')
    folder_name = models.SlugField(max_length=100, unique=True, verbose_name='Nombre de carpeta')
    thumbnail = models.ImageField(upload_to='tours/thumbnails/', blank=True, null=True)
    is_active = models.BooleanField(default=True, verbose_name='Activo')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Creado por')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Recorrido Virtual'
        verbose_name_plural = 'Recorridos Virtuales'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class Slide(models.Model):
    """
    Modelo para representar una diapositiva dentro de un recorrido
    """
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name='slides', verbose_name='Recorrido')
    title = models.CharField(max_length=200, verbose_name='Título')
    description = models.TextField(blank=True, null=True, verbose_name='Descripción')
    image_filename = models.CharField(max_length=255, verbose_name='Nombre del archivo de imagen')
    image_path = models.CharField(max_length=500, blank=True, null=True, verbose_name='Ruta de la imagen')
    order = models.PositiveIntegerField(default=0, verbose_name='Orden')
    is_active = models.BooleanField(default=True, verbose_name='Activo')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Diapositiva'
        verbose_name_plural = 'Diapositivas'
        ordering = ['order', 'created_at']
        unique_together = ['tour', 'order']
    
    def __str__(self):
        return f"{self.tour.title} - {self.title}"


class Hotspot(models.Model):
    """
    Modelo para representar puntos interactivos en las diapositivas
    """
    HOTSPOT_TYPES = (
        ('info', 'Información'),
        ('equipment', 'Equipamiento'),
        ('navigation', 'Navegación'),
        ('custom', 'Personalizado'),
    )
    
    slide = models.ForeignKey(Slide, on_delete=models.CASCADE, related_name='hotspots', verbose_name='Diapositiva')
    title = models.CharField(max_length=200, verbose_name='Título')
    description = models.TextField(verbose_name='Descripción')
    hotspot_type = models.CharField(max_length=20, choices=HOTSPOT_TYPES, default='info', verbose_name='Tipo')
    x_position = models.FloatField(verbose_name='Posición X (%)', help_text='Posición horizontal en porcentaje (0-100)')
    y_position = models.FloatField(verbose_name='Posición Y (%)', help_text='Posición vertical en porcentaje (0-100)')
    metadata = models.JSONField(default=dict, blank=True, verbose_name='Metadatos adicionales')
    is_active = models.BooleanField(default=True, verbose_name='Activo')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Punto Interactivo'
        verbose_name_plural = 'Puntos Interactivos'
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.slide.title} - {self.title}"
