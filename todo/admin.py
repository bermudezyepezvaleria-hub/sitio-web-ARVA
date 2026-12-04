from django.contrib import admin
from .models import UsuarioARVA

@admin.register(UsuarioARVA)
class UsuarioARVAAdmin(admin.ModelAdmin):
    list_display = (
        'nombre',
        'correo',
        'rol',
        'finca',
        'plan',
        'estado',
        'fecha_registro',
    )

    search_fields = ('nombre', 'correo', 'finca')
    list_filter = ('rol', 'plan', 'estado')

# Register your models here.
