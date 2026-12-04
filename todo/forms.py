from django import forms
from .models import Tarea, UsuarioARVA
class TareaForm(forms.ModelForm):
    class Meta:
        model=Tarea
        fields=["tarea"]


class UsuarioARVAForm(forms.ModelForm):

    class Meta:
        model = UsuarioARVA


        fields = [
            'nombre',
            'correo',
            'rol',
            'finca',
            'plan',
            'estado',
        ]

        labels = {
            'nombre': 'Nombre completo',
            'correo': 'Correo electrónico',
            'rol': 'Rol del usuario',
            'finca': 'Nombre de la finca',
            'plan': 'Plan contratado',
            'estado': 'Estado de acceso',
        }

        widgets = {

            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre completo',
            }),

            'correo': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'ejemplo@arva.co',
            }),

            'rol': forms.Select(attrs={
                'class': 'form-control',

            }),

            'finca': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ingrese el nombre de la finca',
            }),

            'plan': forms.Select(attrs={
                'class': 'form-control',
            }),

            'estado': forms.Select(attrs={
                'class': 'form-control',
            }),
        }

  
    def clean_correo(self):
        correo = self.cleaned_data.get('correo')
        return correo.strip().lower() if correo else None

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()

        if len(nombre) < 3:
            raise forms.ValidationError(
                'El nombre debe tener al menos 3 caracteres.'
            )

        return nombre