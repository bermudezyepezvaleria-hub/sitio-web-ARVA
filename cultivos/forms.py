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
        fields = ['nombre', 'tipo', 'variedad', 'estado', 'descripcion']




class LoteForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['unidad_area'].initial = Lote.UnidadArea.HECTAREAS

    class Meta:
        model = Lote
        fields = [
            'cultivo',
            'nombre',
            'area',
            'unidad_area',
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

    def clean(self):
        cleaned_data = super().clean()
        fecha_siembra = cleaned_data.get('fecha_siembra')
        fecha_cosecha_estimada = cleaned_data.get(
            'fecha_cosecha_estimada'
        )

        if (
            fecha_siembra
            and fecha_cosecha_estimada
            and fecha_cosecha_estimada < fecha_siembra
        ):
            self.add_error(
                'fecha_cosecha_estimada',
                'La fecha de cosecha estimada no puede ser anterior a la fecha de siembra.',
            )

        return cleaned_data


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