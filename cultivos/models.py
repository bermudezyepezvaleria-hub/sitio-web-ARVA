
from django.db import models


class Cultivo(models.Model):
    nombre = models.CharField(max_length=100)
    tipo = models.CharField(max_length=100)
    variedad = models.CharField(max_length=100, blank=True)
    fecha_siembra = models.DateField(null=True, blank=True)
    estado = models.CharField(max_length=50)
    descripcion = models.TextField(blank=True)

    def __str__(self):
        return self.nombre


class Lote(models.Model):
    class UnidadArea(models.TextChoices):
        HECTAREAS = 'ha', 'Hectáreas (ha)'
        METROS_CUADRADOS = 'm2', 'Metros cuadrados (m²)'

    cultivo = models.ForeignKey(
        Cultivo,
        on_delete=models.CASCADE,
        related_name='lotes'
    )
    nombre = models.CharField(max_length=100)
    area = models.DecimalField(max_digits=10, decimal_places=2)
    unidad_area = models.CharField(
        max_length=2,
        choices=UnidadArea.choices,
        default=UnidadArea.HECTAREAS,
    )
    ubicacion = models.CharField(max_length=150)
    fecha_registro = models.DateField(auto_now_add=True)
    fecha_siembra = models.DateField(null=True, blank=True)
    fecha_cosecha_estimada = models.DateField(null=True, blank=True)
    progreso = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Trabajador(models.Model):
    nombre = models.CharField(max_length=100)
    identificacion = models.CharField(max_length=30, unique=True)
    telefono = models.CharField(max_length=20, blank=True)
    cargo = models.CharField(max_length=100)
    lotes = models.ManyToManyField(
        Lote,
        related_name='trabajadores',
        blank=True
    )
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class InsumoUtilizado(models.Model):

    UNIDADES = [
        ('Kilogramos', 'Kilogramos'),
        ('Gramos', 'Gramos'),
        ('Litros', 'Litros'),
        ('Mililitros', 'Mililitros'),
        ('Unidades', 'Unidades'),
        ('Bultos', 'Bultos'),
        ('Galones', 'Galones'),
    ]

    lote = models.ForeignKey(
        Lote,
        on_delete=models.CASCADE,
        related_name='insumos_utilizados'
    )
    nombre = models.CharField(max_length=100)
    cantidad = models.DecimalField(max_digits=10, decimal_places=2)
    unidad = models.CharField(max_length=30, choices=UNIDADES)
    fecha_aplicacion = models.DateField()
    observaciones = models.TextField(blank=True)

    def __str__(self):
        return self.nombre

class Actividad(models.Model):
    lote = models.ForeignKey(
        Lote,
        on_delete=models.CASCADE,
        related_name='actividades'
    )
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    fecha = models.DateField()
    responsable = models.ForeignKey(
        Trabajador,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='actividades'
    )
    observaciones = models.TextField(blank=True)

    def __str__(self):
        return self.nombre
