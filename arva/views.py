
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.db.models import Sum
from django.utils import timezone


from cultivos.models import (
    Cultivo,
    Lote,
    Trabajador,
    InsumoUtilizado,
    Actividad
)


# Página principal
def landing(request):
    return render(request, 'landing.html')


# Iniciar sesión
def iniciar_sesion(request):
    error = None

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        usuario = authenticate(
            request,
            username=username,
            password=password
        )

        if usuario is not None:
            login(request, usuario)
            return redirect('dashboard')

        error = 'Usuario o contraseña incorrectos.'

    return render(request, 'login.html', {'error': error})


# Panel principal del agricultor
def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')

    # Consultar lotes activos
    lotes = Lote.objects.filter(activo=True)

        # Cantidad de lotes
    total_lotes = lotes.count()

    # Cantidad de cultivos registrados
    total_cultivos = Cultivo.objects.count()

    # Sumar las hectáreas de los lotes activos
    total_hectareas = lotes.aggregate(
        total=Sum('area')
    )['total'] or 0

    # Cantidad de trabajadores activos
    total_trabajadores = Trabajador.objects.filter(
        activo=True
    ).count()

    # Cantidad de insumos registrados
    total_insumos = InsumoUtilizado.objects.count()

    # Actividades recientes
    actividades_recientes = Actividad.objects.select_related(
        'lote', 'responsable'
    ).order_by('-fecha')[:5]

    # Próximas actividades
    proximas_actividades = Actividad.objects.select_related(
        'lote', 'responsable'
    ).filter(
        fecha__gte=timezone.localdate()
    ).order_by('fecha')[:5]

    contexto = {
        'total_lotes': total_lotes,
        'total_cultivos': total_cultivos,
        'total_hectareas': total_hectareas,
        'total_trabajadores': total_trabajadores,
        'total_insumos': total_insumos,
        'actividades_recientes': actividades_recientes,
        'proximas_actividades': proximas_actividades,
    }

    return render(request, 'dashboard.html', contexto)


# Cerrar sesión
def cerrar_sesion(request):
    if request.method == 'POST':
        logout(request)
        return redirect('login')
