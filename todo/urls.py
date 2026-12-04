from django.urls import path
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('tareas/agregar/', views.agregar, name='agregar_tarea'),
    path('tareas/editar/<int:tarea_id>/', views.editar, name='editar_tarea'),
    path('tareas/eliminar/<int:tarea_id>/', views.eliminar, name='eliminar_tarea'),
    path('usuarios/', views.gestion_usuarios, name='gestion_usuarios'),
    path('usuarios/agregar/', views.agregar_usuario, name='agregar_usuario'),
    path('usuarios/editar/<int:id>/', views.editar_usuario, name='editar_usuario'),
    path('usuarios/ver/<int:id>/', views.ver_usuario, name='ver_usuario'),
    path('usuarios/eliminar/<int:id>/', views.eliminar_usuario, name='eliminar_usuario'),
    path('usuarios/estado/<int:id>/', views.cambiar_estado, name='cambiar_estado'),
]


