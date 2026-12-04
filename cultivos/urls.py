

from django.urls import path
from . import views

urlpatterns = [
    path('', views.listar_cultivos, name='listar_cultivos'),

    path('agregar/', views.agregar_cultivo, name='agregar_cultivo'),
    path('agregar-lote/', views.agregar_lote, name='agregar_lote'),

    path('detalle/<int:id>/', views.detalle_cultivo, name='detalle_cultivo'),
    path('editar/<int:id>/', views.editar_cultivo, name='editar_cultivo'),

    path('eliminar/<int:id>/', views.eliminar_cultivo, name='eliminar_cultivo'),
    path('reactivar/<int:id>/', views.reactivar_lote, name='reactivar_lote'),

    path('agregar-trabajador/', views.agregar_trabajador, name='agregar_trabajador'),
    path('agregar-insumo/', views.agregar_insumo, name='agregar_insumo'),

    path('agregar-actividad/', views.agregar_actividad, name='agregar_actividad'),

    path('editar-trabajador/<int:id>/', views.editar_trabajador, name='editar_trabajador'),
    path('eliminar-trabajador/<int:id>/', views.eliminar_trabajador, name='eliminar_trabajador'),
    path('editar-insumo/<int:id>/', views.editar_insumo, name='editar_insumo'),
    path('eliminar-insumo/<int:id>/', views.eliminar_insumo, name='eliminar_insumo'),
    path('editar-actividad/<int:id>/', views.editar_actividad, name='editar_actividad'),
    path('eliminar-actividad/<int:id>/', views.eliminar_actividad, name='eliminar_actividad'),

    path('crear-cultivo-rapido/', views.crear_cultivo_rapido, name='crear_cultivo_rapido'),
]
