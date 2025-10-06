"""
URLs para la aplicación de tours
"""

from django.urls import path
from . import views

app_name = 'tours'

urlpatterns = [
    # API endpoints para tours
    path('', views.TourListView.as_view(), name='tour_list'),
    path('<int:pk>/', views.TourDetailView.as_view(), name='tour_detail'),
    path('<int:tour_id>/slides/', views.tour_slides, name='tour_slides'),
    
    # API endpoints para diapositivas
    path('<int:tour_id>/slides/create/', views.SlideListView.as_view(), name='slide_list'),
    path('<int:tour_id>/slides/<int:pk>/', views.SlideDetailView.as_view(), name='slide_detail'),
    
    # API endpoints para hotspots
    path('slides/<int:slide_id>/hotspots/', views.HotspotListView.as_view(), name='hotspot_list'),
    path('slides/<int:slide_id>/hotspots/<int:pk>/', views.HotspotDetailView.as_view(), name='hotspot_detail'),
]


