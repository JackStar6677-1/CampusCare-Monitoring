"""
Serializers para la aplicación de tours
"""

from rest_framework import serializers
from .models import Tour, Slide, Hotspot


class HotspotSerializer(serializers.ModelSerializer):
    """
    Serializer para puntos interactivos
    """
    class Meta:
        model = Hotspot
        fields = [
            'id', 'title', 'description', 'hotspot_type', 
            'x_position', 'y_position', 'metadata', 'is_active'
        ]


class SlideSerializer(serializers.ModelSerializer):
    """
    Serializer para diapositivas
    """
    hotspots = HotspotSerializer(many=True, read_only=True)
    
    class Meta:
        model = Slide
        fields = [
            'id', 'title', 'description', 'image', 'order', 
            'is_active', 'hotspots', 'created_at'
        ]


class TourSerializer(serializers.ModelSerializer):
    """
    Serializer para recorridos virtuales
    """
    slides_count = serializers.SerializerMethodField()
    created_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Tour
        fields = [
            'id', 'title', 'description', 'thumbnail', 'is_active',
            'created_by_name', 'slides_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_by', 'created_at', 'updated_at']
    
    def get_slides_count(self, obj):
        return obj.slides.filter(is_active=True).count()
    
    def get_created_by_name(self, obj):
        return obj.created_by.full_name


class TourDetailSerializer(serializers.ModelSerializer):
    """
    Serializer detallado para recorridos con sus diapositivas
    """
    slides = SlideSerializer(many=True, read_only=True)
    created_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Tour
        fields = [
            'id', 'title', 'description', 'thumbnail', 'is_active',
            'created_by_name', 'slides', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_by', 'created_at', 'updated_at']
    
    def get_created_by_name(self, obj):
        return obj.created_by.full_name


