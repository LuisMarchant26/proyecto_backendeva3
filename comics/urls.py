from django.urls import path

from . import views

app_name = 'comics'

urlpatterns = [
    path('', views.catalogo, name='catalogo'),
    path('comic/<int:pk>/', views.detalle, name='detalle'),
    path('comic/<int:pk>/reservar/', views.reservar, name='reservar'),
    path('comprobante/<uuid:codigo>/', views.comprobante, name='comprobante'),
]
