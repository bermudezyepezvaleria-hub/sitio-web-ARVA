from django import forms
from .models import Cultivo, Lote


class CultivoForm(forms.ModelForm):
    class Meta:
        model = Cultivo
        fields = '__all__'


class LoteForm(forms.ModelForm):
    class Meta:
        model = Lote
        fields = '__all__'
