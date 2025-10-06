"""
Vistas para la aplicación de tours
"""

from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Tour, Slide, Hotspot
from .serializers import TourSerializer, TourDetailSerializer, SlideSerializer, HotspotSerializer


class TourListView(generics.ListCreateAPIView):
    """
    Vista para listar y crear recorridos virtuales
    """
    serializer_class = TourSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_admin():
            return Tour.objects.all()
        return Tour.objects.filter(is_active=True)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class TourDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Vista para obtener, actualizar y eliminar un recorrido específico
    """
    serializer_class = TourDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_admin():
            return Tour.objects.all()
        return Tour.objects.filter(is_active=True)
    
    def perform_update(self, serializer):
        if not self.request.user.is_admin() and serializer.instance.created_by != self.request.user:
            return Response(
                {'error': 'No tienes permisos para editar este recorrido'},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer.save()
    
    def perform_destroy(self, instance):
        if not self.request.user.is_admin() and instance.created_by != self.request.user:
            return Response(
                {'error': 'No tienes permisos para eliminar este recorrido'},
                status=status.HTTP_403_FORBIDDEN
            )
        instance.delete()


class SlideListView(generics.ListCreateAPIView):
    """
    Vista para listar y crear diapositivas de un recorrido
    """
    serializer_class = SlideSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        tour_id = self.kwargs['tour_id']
        tour = get_object_or_404(Tour, id=tour_id)
        
        if not self.request.user.is_admin() and not tour.is_active:
            return Slide.objects.none()
        
        return Slide.objects.filter(tour=tour, is_active=True).order_by('order')
    
    def perform_create(self, serializer):
        tour_id = self.kwargs['tour_id']
        tour = get_object_or_404(Tour, id=tour_id)
        
        if not self.request.user.is_admin() and tour.created_by != self.request.user:
            raise permissions.PermissionDenied('No tienes permisos para agregar diapositivas a este recorrido')
        
        serializer.save(tour=tour)


class SlideDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Vista para obtener, actualizar y eliminar una diapositiva específica
    """
    serializer_class = SlideSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        tour_id = self.kwargs['tour_id']
        tour = get_object_or_404(Tour, id=tour_id)
        return Slide.objects.filter(tour=tour)
    
    def perform_update(self, serializer):
        tour = serializer.instance.tour
        if not self.request.user.is_admin() and tour.created_by != self.request.user:
            raise permissions.PermissionDenied('No tienes permisos para editar esta diapositiva')
        serializer.save()
    
    def perform_destroy(self, instance):
        tour = instance.tour
        if not self.request.user.is_admin() and tour.created_by != self.request.user:
            raise permissions.PermissionDenied('No tienes permisos para eliminar esta diapositiva')
        instance.delete()


class HotspotListView(generics.ListCreateAPIView):
    """
    Vista para listar y crear hotspots de una diapositiva
    """
    serializer_class = HotspotSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        slide_id = self.kwargs['slide_id']
        slide = get_object_or_404(Slide, id=slide_id)
        
        if not self.request.user.is_admin() and not slide.tour.is_active:
            return Hotspot.objects.none()
        
        return Hotspot.objects.filter(slide=slide, is_active=True)
    
    def perform_create(self, serializer):
        slide_id = self.kwargs['slide_id']
        slide = get_object_or_404(Slide, id=slide_id)
        
        if not self.request.user.is_admin() and slide.tour.created_by != self.request.user:
            raise permissions.PermissionDenied('No tienes permisos para agregar hotspots a esta diapositiva')
        
        serializer.save(slide=slide)


class HotspotDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Vista para obtener, actualizar y eliminar un hotspot específico
    """
    serializer_class = HotspotSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        slide_id = self.kwargs['slide_id']
        slide = get_object_or_404(Slide, id=slide_id)
        return Hotspot.objects.filter(slide=slide)
    
    def perform_update(self, serializer):
        slide = serializer.instance.slide
        if not self.request.user.is_admin() and slide.tour.created_by != self.request.user:
            raise permissions.PermissionDenied('No tienes permisos para editar este hotspot')
        serializer.save()
    
    def perform_destroy(self, instance):
        slide = instance.slide
        if not self.request.user.is_admin() and slide.tour.created_by != self.request.user:
            raise permissions.PermissionDenied('No tienes permisos para eliminar este hotspot')
        instance.delete()


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def tour_slides(request, tour_id):
    """
    Endpoint para obtener todas las diapositivas de un recorrido
    """
    try:
        tour = get_object_or_404(Tour, id=tour_id)
        
        if not tour.is_active and not request.user.is_admin():
            return Response(
                {'error': 'Recorrido no disponible'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        slides = tour.slides.filter(is_active=True).order_by('order')
        serializer = SlideSerializer(slides, many=True)
        
        return Response({
            'tour': TourSerializer(tour).data,
            'slides': serializer.data
        })
    
    except Exception as e:
        return Response(
            {'error': 'Error al obtener las diapositivas', 'detail': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


