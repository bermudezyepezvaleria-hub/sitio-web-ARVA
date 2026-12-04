
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import get_user_model
from django.db.models import Sum
from django.utils import timezone
from django.views.decorators.http import require_POST

from todo.models import UsuarioARVA
from .access import perfil_arva_para, rol_requerido

from cultivos.models import (
    Cultivo,
    Lote,
    Trabajador,
    InsumoUtilizado,
    Actividad
)


# =====================================================
# PÁGINA PRINCIPAL
# =====================================================

def landing(request):
    return render(request, 'landing.html')


def _autenticar_identificador(request, identificador, password):
    User = get_user_model()
    cuentas_por_correo = list(
        User.objects.filter(email__iexact=identificador)[:2]
    )

    if len(cuentas_por_correo) > 1:
        return None

    username = (
        cuentas_por_correo[0].get_username()
        if cuentas_por_correo
        else identificador
    )
    return authenticate(request, username=username, password=password)


def _perfil_con_rol(usuario, roles):
    perfil = perfil_arva_para(usuario)
    if (
        perfil is None
        or perfil.estado != UsuarioARVA.Estado.ACTIVO
        or perfil.rol not in roles
    ):
        return None
    return perfil


# =====================================================
# INICIAR SESIÓN DE AGRICULTOR Y CONTADOR
# =====================================================

def iniciar_sesion(request):
    error = None

    if request.method == 'POST':
        identificador = request.POST.get('username', '').strip()
        password = request.POST.get('password')

        usuario = _autenticar_identificador(
            request,
            identificador,
            password,
        )
        perfil = _perfil_con_rol(
            usuario,
            (UsuarioARVA.Rol.AGRICULTOR, UsuarioARVA.Rol.CONTADOR),
        ) if usuario is not None else None

        if perfil is not None:
            login(request, usuario)
            perfil.ultimo_acceso = timezone.now()
            perfil.save(update_fields=['ultimo_acceso', 'fecha_actualizacion'])
            if perfil.rol == UsuarioARVA.Rol.CONTADOR:
                return redirect('contador_dashboard')
            return redirect('dashboard')

        error = 'Credenciales inválidas o cuenta sin acceso activo.'

    return render(request, 'login.html', {'error': error})


# =====================================================
# INICIAR SESIÓN DE ADMINISTRADORA
# =====================================================

def iniciar_sesion_admin(request):
    error = None

    if request.method == 'POST':
        identificador = request.POST.get('username', '').strip()
        password = request.POST.get('password')

        usuario = _autenticar_identificador(
            request,
            identificador,
            password,
        )
        perfil = _perfil_con_rol(
            usuario,
            (UsuarioARVA.Rol.ADMINISTRADOR,),
        ) if usuario is not None else None

        if usuario is not None and usuario.is_active and (
            (
                perfil is not None
                and perfil.rol == UsuarioARVA.Rol.ADMINISTRADOR
                and (usuario.is_staff or usuario.is_superuser)
            )
            or (perfil is None and usuario.is_superuser)
        ):
            login(request, usuario)
            if perfil is not None:
                perfil.ultimo_acceso = timezone.now()
                perfil.save(
                    update_fields=['ultimo_acceso', 'fecha_actualizacion']
                )
            return redirect('admin_dashboard')

        error = 'Acceso denegado. Verifica tus credenciales y permisos.'

    return render(
        request,
        'admin/login_admin.html',
        {'error': error}
    )


# =====================================================
# PANEL PRINCIPAL DE LA ADMINISTRADORA
# =====================================================

@rol_requerido(UsuarioARVA.Rol.ADMINISTRADOR, login_url='admin_login')
def dashboard_admin(request):

    total_usuarios = UsuarioARVA.objects.count()

    usuarios_activos = UsuarioARVA.objects.filter(
        estado='Activo'
    ).count()

    usuarios_inactivos = UsuarioARVA.objects.filter(
        estado='Inactivo'
    ).count()

    contexto = {
        'total_usuarios': total_usuarios,
        'usuarios_activos': usuarios_activos,
        'usuarios_inactivos': usuarios_inactivos,
    }

    return render(
        request,
        'admin/dashboard_admin.html',
        contexto
    )


# =====================================================
# PANEL PRINCIPAL DE AGRICULTOR Y CONTADOR
# =====================================================

def _mostrar_dashboard_agricola(request):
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
        'es_contador': request.usuario_arva.rol == UsuarioARVA.Rol.CONTADOR,
    }

    plantilla = (
        'dashboard.html'
        if contexto['es_contador']
        else 'dashboard_agricultor.html'
    )
    return render(request, plantilla, contexto)


@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def dashboard(request):
    return _mostrar_dashboard_agricola(request)


@rol_requerido(UsuarioARVA.Rol.CONTADOR)
def dashboard_contador(request):
    return _mostrar_dashboard_agricola(request)


# =====================================================
# CERRAR SESIÓN
# =====================================================

@require_POST
def cerrar_sesion(request):
    perfil = perfil_arva_para(request.user)
    destino = (
        'admin_login'
        if request.user.is_superuser
        or (perfil and perfil.rol == UsuarioARVA.Rol.ADMINISTRADOR)
        else 'login'
    )
    logout(request)
    return redirect(destino)
