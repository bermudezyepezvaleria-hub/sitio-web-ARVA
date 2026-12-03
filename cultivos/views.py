
from django.shortcuts import render, redirect, get_object_or_404
from .models import Cultivo, Lote
from .forms import CultivoForm, LoteForm


# Mostrar todos los cultivos
def listar_cultivos(request):
    cultivos = Cultivo.objects.all()
    return render(request, 'cultivos/listar.html', {
        'cultivos': cultivos
    })


# Registrar un cultivo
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


# Ver los detalles de un cultivo
def detalle_cultivo(request, id):
    cultivo = get_object_or_404(Cultivo, id=id)
    lotes = cultivo.lotes.all()

    return render(request, 'cultivos/detalle.html', {
        'cultivo': cultivo,
        'lotes': lotes
    })


# Editar un cultivo
def editar_cultivo(request, id):
    cultivo = get_object_or_404(Cultivo, id=id)

    if request.method == 'POST':
        formulario = CultivoForm(request.POST, instance=cultivo)

        if formulario.is_valid():
            formulario.save()
            return redirect('listar_cultivos')
    else:
        formulario = CultivoForm(instance=cultivo)

    return render(request, 'cultivos/formulario.html', {
        'formulario': formulario,
        'titulo': 'Editar cultivo'
    })


# Eliminar un cultivo
def eliminar_cultivo(request, id):
    cultivo = get_object_or_404(Cultivo, id=id)

    if request.method == 'POST':
        cultivo.delete()
        return redirect('listar_cultivos')

    return render(request, 'cultivos/eliminar.html', {
        'cultivo': cultivo
    })


# Registrar un lote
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
        'titulo': 'Registrar lote'
    })

