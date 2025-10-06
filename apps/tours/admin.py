"""
Configuración del admin para la aplicación de tours
"""

from django.contrib import admin
from .models import Tour, Slide, Hotspot


class SlideInline(admin.TabularInline):
    model = Slide
    extra = 0
    fields = ['title', 'image', 'order', 'is_active']


class HotspotInline(admin.TabularInline):
    model = Hotspot
    extra = 0
    fields = ['title', 'hotspot_type', 'x_position', 'y_position', 'is_active']


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ['title', 'created_by', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'description']
    inlines = [SlideInline]


@admin.register(Slide)
class SlideAdmin(admin.ModelAdmin):
    list_display = ['title', 'tour', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'tour', 'created_at']
    search_fields = ['title', 'description']
    inlines = [HotspotInline]


@admin.register(Hotspot)
class HotspotAdmin(admin.ModelAdmin):
    list_display = ['title', 'slide', 'hotspot_type', 'x_position', 'y_position', 'is_active']
    list_filter = ['hotspot_type', 'is_active', 'created_at']
    search_fields = ['title', 'description']


