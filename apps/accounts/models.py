"""
Modelos de usuarios para CampusCare
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Modelo de usuario extendido con campos adicionales para CampusCare
    """
    ROLES = (
        ('admin', 'Administrador'),
        ('tecnico', 'Técnico'),
        ('usuario', 'Usuario'),
    )
    
    role = models.CharField(max_length=20, choices=ROLES, default='usuario')
    photo = models.ImageField(upload_to='user_photos/', blank=True, null=True)
    google_id = models.CharField(max_length=100, blank=True, null=True, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
    
    def __str__(self):
        return f"{self.first_name} {self.last_name}" if self.first_name else self.username
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_tecnico(self):
        return self.role == 'tecnico'


