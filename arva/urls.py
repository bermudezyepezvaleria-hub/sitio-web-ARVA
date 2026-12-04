"""
URL configuration for arva project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""


from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    # Acceso y panel de administración
    path('admin/login/', views.iniciar_sesion_admin, name='admin_login'),
    path('admin/panel/', views.dashboard_admin, name='admin_dashboard'),

    # Administrador predeterminado de Django
    path('admin/', admin.site.urls),

    # Página principal
    path('', views.landing, name='landing'),

    # Módulo de cultivos
    path('cultivos/', include('cultivos.urls')),

    # Acceso y paneles de agricultor y contador
    path('login/', views.iniciar_sesion, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('contador/dashboard/', views.dashboard_contador, name='contador_dashboard'),
    path('logout/', views.cerrar_sesion, name='logout'),

    # Módulo de gestión de usuarios
    path('', include('todo.urls')),
]
