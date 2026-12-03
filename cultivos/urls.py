
from django.urls import path
from . import views

urlpatterns = [
    path('', views.listar_cultivos, name='listar_cultivos'),
    path('agregar/', views.agregar_cultivo, name='agregar_cultivo'),
    path('detalle/<int:id>/', views.detalle_cultivo, name='detalle_cultivo'),
    path('editar/<int:id>/', views.editar_cultivo, name='editar_cultivo'),
    path('eliminar/<int:id>/', views.eliminar_cultivo, name='eliminar_cultivo'),
    path('agregar-lote/', views.agregar_lote, name='agregar_lote'),
]
