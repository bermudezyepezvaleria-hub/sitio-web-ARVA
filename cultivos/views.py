
from django.shortcuts import render, redirect, get_object_or_404
from .models import Cultivo, Lote, Trabajador, InsumoUtilizado, Actividad
from .forms import (
    CultivoForm,
    LoteForm,
    TrabajadorForm,
    InsumoUtilizadoForm,
    ActividadForm
)
from todo.models import UsuarioARVA
from arva.access import rol_requerido

# Mostrar los lotes activos
@rol_requerido(UsuarioARVA.Rol.AGRICULTOR, UsuarioARVA.Rol.CONTADOR)
def listar_cultivos(request):
    lotes = Lote.objects.filter(activo=True).select_related('cultivo')

    return render(request, 'cultivos/listar.html', {
        'lotes': lotes
    })


# Registrar un cultivo
@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def agregar_cultivo(request):
    if request.method == 'POST':
        formulario = CultivoForm(request.POST)

        if formulario.is_valid():
            formulario.save()
            return redirect('listar_cultivos')
    else:
        formulario = CultivoForm()

    return render(request, 'cultivos/formulario.html', {
        'formulario': formulario,
        'titulo': 'Registrar cultivo'
    })

# Registrar un cultivo desde el formulario de lotes
@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def crear_cultivo_rapido(request):
    if request.method == 'POST':
        formulario = CultivoForm(request.POST)

        if formulario.is_valid():
            cultivo = formulario.save()
            return redirect('agregar_lote')
    else:
        formulario = CultivoForm()

    return render(request, 'cultivos/crear_cultivo_rapido.html', {
        'formulario': formulario
    })

# Registrar un lote
@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def agregar_lote(request):
    if request.method == 'POST':
        formulario = LoteForm(request.POST)

        if formulario.is_valid():
            formulario.save()
            return redirect('listar_cultivos')
    else:
        formulario = LoteForm()

    return render(request, 'cultivos/formulario.html', {
        'formulario': formulario,
        'titulo': 'Registrar nuevo lote'
    })


# Ver detalles de un lote
@rol_requerido(UsuarioARVA.Rol.AGRICULTOR, UsuarioARVA.Rol.CONTADOR)
def detalle_cultivo(request, id):
    lote = get_object_or_404(
        Lote.objects.select_related('cultivo'),
        id=id
    )

    trabajadores = lote.trabajadores.filter(activo=True)
    insumos = lote.insumos_utilizados.all()
    actividades = lote.actividades.all()

    return render(request, 'cultivos/detalle.html', {
        'lote': lote,
        'cultivo': lote.cultivo,
        'trabajadores': trabajadores,
        'insumos': insumos,
        'actividades': actividades
    })


# Editar un lote
@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def editar_cultivo(request, id):
    lote = get_object_or_404(Lote, id=id)

    if request.method == 'POST':
        formulario = LoteForm(request.POST, instance=lote)

        if formulario.is_valid():
            formulario.save()
            return redirect('listar_cultivos')
    else:
        formulario = LoteForm(instance=lote)

    return render(request, 'cultivos/formulario.html', {
        'formulario': formulario,
        'titulo': 'Editar lote'
    })


# Inactivar un lote
@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def eliminar_cultivo(request, id):
    lote = get_object_or_404(Lote, id=id)

    if request.method == 'POST':
        lote.activo = False
        lote.save()
        return redirect('listar_cultivos')

    return render(request, 'cultivos/eliminar.html', {
        'cultivo': lote
    })


# Reactivar un lote
@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def reactivar_lote(request, id):
    lote = get_object_or_404(Lote, id=id)

    if request.method == 'POST':
        lote.activo = True
        lote.save()

    return redirect('listar_cultivos')

# Registrar un trabajador
@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def agregar_trabajador(request):
    if request.method == 'POST':
        formulario = TrabajadorForm(request.POST)

        if formulario.is_valid():
            formulario.save()
            return redirect('listar_cultivos')
    else:
        formulario = TrabajadorForm()

    return render(request, 'cultivos/trabajador_formulario.html', {
    'formulario': formulario
})
# registrar insumo
@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def agregar_insumo(request):
    if request.method == 'POST':
        formulario = InsumoUtilizadoForm(request.POST)
        if formulario.is_valid():
            formulario.save()
            return redirect('listar_cultivos')
    else:
        formulario = InsumoUtilizadoForm()

    return render(request, 'cultivos/insumo_formulario.html', {
        'formulario': formulario
    })

@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def agregar_actividad(request):
    if request.method == 'POST':
        formulario = ActividadForm(request.POST)
        if formulario.is_valid():
            formulario.save()
            return redirect('listar_cultivos')
    else:
        formulario = ActividadForm()

    return render(request, 'cultivos/actividad_formulario.html', {
        'formulario': formulario
    })

@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def editar_trabajador(request, id):
    trabajador = get_object_or_404(Trabajador, id=id)

    if request.method == 'POST':
        formulario = TrabajadorForm(request.POST, instance=trabajador)
        if formulario.is_valid():
            formulario.save()
            return redirect('listar_cultivos')
    else:
        formulario = TrabajadorForm(instance=trabajador)

    return render(request, 'cultivos/trabajador_formulario.html', {
        'formulario': formulario,
        'titulo': 'Editar trabajador'
    })

@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def eliminar_trabajador(request, id):
    trabajador = get_object_or_404(Trabajador, id=id)

    if request.method == 'POST':
        trabajador.activo = False
        trabajador.save()
        return redirect('listar_cultivos')

    return render(request, 'cultivos/trabajador_eliminar.html', {
        'trabajador': trabajador
    })

@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def editar_insumo(request, id):
    insumo = get_object_or_404(InsumoUtilizado, id=id)

    if request.method == 'POST':
        formulario = InsumoUtilizadoForm(request.POST, instance=insumo)
        if formulario.is_valid():
            formulario.save()
            return redirect('listar_cultivos')
    else:
        formulario = InsumoUtilizadoForm(instance=insumo)

    return render(request, 'cultivos/insumo_formulario.html', {
        'formulario': formulario
    })

@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def eliminar_insumo(request, id):
    insumo = get_object_or_404(InsumoUtilizado, id=id)

    if request.method == 'POST':
        insumo.delete()
        return redirect('listar_cultivos')

    return render(request, 'cultivos/insumo_eliminar.html', {
        'insumo': insumo
    })

@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def editar_actividad(request, id):
    actividad = get_object_or_404(Actividad, id=id)

    if request.method == 'POST':
        formulario = ActividadForm(request.POST, instance=actividad)

        if formulario.is_valid():
            formulario.save()
            return redirect('listar_cultivos')
    else:
        formulario = ActividadForm(instance=actividad)

    return render(request, 'cultivos/actividad_formulario.html', {
        'formulario': formulario
    })

@rol_requerido(UsuarioARVA.Rol.AGRICULTOR)
def eliminar_actividad(request, id):
    actividad = get_object_or_404(Actividad, id=id)

    if request.method == 'POST':
        actividad.delete()
        return redirect('listar_cultivos')

    return render(request, 'cultivos/actividad_eliminar.html', {
        'actividad': actividad
    })