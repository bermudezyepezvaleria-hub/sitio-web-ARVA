from django.db import models

class Cultivo(models.Model):
    nombre =models.CharField(max_length=100)
    tipo = models.CharField(max_length=100)
    variedad = models.CharField(max_length=100, blank=True)
    fecha_siembra = models.DateField()
    estado = models.CharField(max_length=50)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.nombre

class Lote(models.Model):
    cultivo = models.ForeignKey(
        Cultivo,
        on_delete=models.CASCADE,
        related_name='lotes'
    )
    nombre = models.CharField(max_length=100)
    area = models.DecimalField(max_digits=10, decimal_places=2)
    ubicacion = models.CharField(max_length=150)
    fecha_registro = models.DateField(auto_now_add=True) 
    
    def __str__(self):
        return self.nombre
# Create your models here.
