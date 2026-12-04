from django.contrib import admin
from .models import Cultivo, Lote, Trabajador, InsumoUtilizado, Actividad

admin.site.register(Cultivo)
admin.site.register(Lote)
admin.site.register(Trabajador)
admin.site.register(InsumoUtilizado)
admin.site.register(Actividad)