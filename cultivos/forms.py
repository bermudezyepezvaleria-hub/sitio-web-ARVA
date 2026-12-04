from django import forms
from .models import (
    Cultivo,
    Lote,
    Trabajador,
    InsumoUtilizado,
    Actividad
)


class CultivoForm(forms.ModelForm):
    class Meta:
        model = Cultivo
        fields = '__all__'



class LoteForm(forms.ModelForm):
    class Meta:
        model = Lote
        fields = [
            'cultivo',
            'nombre',
            'area',
            'ubicacion',
            'fecha_siembra',
            'fecha_cosecha_estimada',
            'progreso'
        ]

        widgets = {
            'fecha_siembra': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'fecha_cosecha_estimada': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }



class TrabajadorForm(forms.ModelForm):
    class Meta:
        model = Trabajador
        fields = ['nombre', 'identificacion', 'telefono', 'cargo', 'lotes']
        widgets = {
            'lotes': forms.CheckboxSelectMultiple()
        }


class InsumoUtilizadoForm(forms.ModelForm):
    class Meta:
        model = InsumoUtilizado
        fields = '__all__'


class ActividadForm(forms.ModelForm):
    class Meta:
        model = Actividad
        fields = '__all__'