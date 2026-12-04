
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST

from .models import Tarea, UsuarioARVA
from .forms import TareaForm, UsuarioARVAForm
from arva.access import rol_requerido


# =====================================================
# GESTIÓN DE TAREAS
# =====================================================

@rol_requerido(UsuarioARVA.Rol.AGRICULTOR, UsuarioARVA.Rol.CONTADOR)
def home(request):
    tareas = Tarea.objects.all()

    contexto = {
        'tareas': tareas
    }

    return render(request, 'todo/tareas.html', contexto)


@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def agregar(request):
    if request.method == 'POST':
        form = TareaForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = TareaForm()

    contexto = {
        'form': form
    }

    return render(request, 'todo/agregar_tarea.html', contexto)


@require_POST
@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def eliminar(request, tarea_id):
    tarea = get_object_or_404(Tarea, id=tarea_id)
    tarea.delete()

    return redirect('home')


@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def editar(request, tarea_id):
    tarea = get_object_or_404(Tarea, id=tarea_id)

    if request.method == 'POST':
        form = TareaForm(request.POST, instance=tarea)

        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = TareaForm(instance=tarea)

    contexto = {
        'form': form
    }

    return render(request, 'todo/editar_tarea.html', contexto)


# =====================================================
# GESTIÓN DE USUARIOS ARVA
# SOLO ADMINISTRADORES
# =====================================================

@rol_requerido(UsuarioARVA.Rol.ADMINISTRADOR, login_url='admin_login')
def gestion_usuarios(request):

    usuarios = UsuarioARVA.objects.all()

    # Buscador
    busqueda = request.GET.get('buscar', '').strip()

    if busqueda:
        usuarios = usuarios.filter(
            nombre__icontains=busqueda
        ) | usuarios.filter(
            correo__icontains=busqueda
        ) | usuarios.filter(
            finca__icontains=busqueda
        )

    # Filtro por rol
    rol = request.GET.get('rol', '')

    if rol:
        usuarios = usuarios.filter(rol=rol)

    # Filtro por estado
    estado = request.GET.get('estado', '')

    if estado:
        usuarios = usuarios.filter(estado=estado)

    contexto = {
        'usuarios': usuarios,
        'busqueda': busqueda,
        'rol_seleccionado': rol,
        'estado_seleccionado': estado,
        'total_usuarios': UsuarioARVA.objects.count(),
        'usuarios_activos': UsuarioARVA.objects.filter(
            estado='Activo'
        ).count(),
        'usuarios_inactivos': UsuarioARVA.objects.filter(
            estado='Inactivo'
        ).count(),
    }

    return render(request, 'todo/home.html', contexto)


# =====================================================
# AGREGAR USUARIO
# =====================================================

@rol_requerido(UsuarioARVA.Rol.ADMINISTRADOR, login_url='admin_login')
def agregar_usuario(request):

    if request.method == 'POST':
        form = UsuarioARVAForm(request.POST)

        if form.is_valid():

            usuario = form.save()

            messages.success(
                request,
                f'El usuario {usuario.nombre} fue registrado correctamente.'
            )

            return redirect('gestion_usuarios')

        else:
            messages.error(
                request,
                'Por favor, revisa los datos ingresados.'
            )

    else:
        form = UsuarioARVAForm()

    contexto = {
        'form': form,
        'titulo': 'Registrar nuevo usuario'
    }

    return render(request, 'todo/agregar.html', contexto)


# =====================================================
# EDITAR USUARIO
# =====================================================

@rol_requerido(UsuarioARVA.Rol.ADMINISTRADOR, login_url='admin_login')
def editar_usuario(request, id):

    usuario = get_object_or_404(UsuarioARVA, id=id)

    if request.method == 'POST':
        form = UsuarioARVAForm(
            request.POST,
            instance=usuario
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Usuario actualizado correctamente.'
            )

            return redirect('gestion_usuarios')

        else:
            messages.error(
                request,
                'No fue posible actualizar el usuario.'
            )

    else:
        form = UsuarioARVAForm(instance=usuario)

    contexto = {
        'form': form,
        'usuario': usuario,
        'titulo': 'Editar usuario'
    }

    return render(request, 'todo/editar.html', contexto)


# =====================================================
# VER INFORMACIÓN DEL USUARIO
# =====================================================

@rol_requerido(UsuarioARVA.Rol.ADMINISTRADOR, login_url='admin_login')
def ver_usuario(request, id):

    usuario = get_object_or_404(UsuarioARVA, id=id)

    contexto = {
        'usuario': usuario
    }

    return render(request, 'todo/ver_usuario.html', contexto)


# =====================================================
# ELIMINAR USUARIO
# =====================================================

@rol_requerido(UsuarioARVA.Rol.ADMINISTRADOR, login_url='admin_login')
@require_POST
def eliminar_usuario(request, id):

    usuario = get_object_or_404(UsuarioARVA, id=id)

    nombre = usuario.nombre

    usuario.delete()

    messages.success(
        request,
        f'El usuario {nombre} fue eliminado correctamente.'
    )

    return redirect('gestion_usuarios')


# =====================================================
# CAMBIAR ESTADO DEL USUARIO
# =====================================================

@rol_requerido(UsuarioARVA.Rol.ADMINISTRADOR, login_url='admin_login')
@require_POST
def cambiar_estado(request, id):

    usuario = get_object_or_404(UsuarioARVA, id=id)

    if usuario.estado == 'Activo':
        usuario.estado = 'Inactivo'
        mensaje = 'El usuario ahora está inactivo.'
    else:
        usuario.estado = 'Activo'
        mensaje = 'El usuario ahora está activo.'

    usuario.save(update_fields=[
        'estado',
        'fecha_actualizacion'
    ])

    messages.success(request, mensaje)

    return redirect('gestion_usuarios')
