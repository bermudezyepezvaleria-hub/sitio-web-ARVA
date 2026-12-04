from django import forms
from .models import Tarea, UsuarioARVA
class TareaForm(forms.ModelForm):
    class Meta:
        model=Tarea
        fields=["tarea"]


from .models import UsuarioARVA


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

  
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        rol_actual = self.instance.rol if self.instance.pk else None

        if rol_actual != UsuarioARVA.Rol.CONTADOR:
            self.fields['rol'].choices = [
                (valor, texto)
                for valor, texto in self.fields['rol'].choices
                if valor != UsuarioARVA.Rol.CONTADOR
            ]




    def clean_correo(self):
        correo = self.cleaned_data['correo'].strip().lower()

        return correo

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()

        if len(nombre) < 3:
            raise forms.ValidationError(
                'El nombre debe tener al menos 3 caracteres.'
            )

        return nombre