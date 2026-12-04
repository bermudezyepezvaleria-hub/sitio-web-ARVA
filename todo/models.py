from django.conf import settings
from django.db import models
class Tarea(models.Model):
    tarea=models.CharField(max_length=100)
    def __str__(self):
        return self.tarea

# Create your models here.
class UsuarioARVA(models.Model):

    # ==========================================
    # OPCIONES DE ROLES
    # ==========================================

    class Rol(models.TextChoices):
        ADMINISTRADOR = 'Administrador', 'Administrador'
        AGRICULTOR = 'Agricultor', 'Agricultor'
        CONTADOR = 'Contador', 'Contador'

    # ==========================================
    # OPCIONES DE PLANES
    # ==========================================

    class Plan(models.TextChoices):
        PREMIUM = 'Premium', 'Premium'
        MENSUAL = 'Mensual', 'Mensual'
        ANUAL = 'Anual', 'Anual'

    # ==========================================
    # ESTADOS DE ACCESO
    # ==========================================

    class Estado(models.TextChoices):
        ACTIVO = 'Activo', 'Activo'
        INACTIVO = 'Inactivo', 'Inactivo'

    # ==========================================
    # INFORMACIÓN PERSONAL
    # ==========================================

    nombre = models.CharField(
        max_length=150,
        verbose_name='Nombre completo'
    )

    correo = models.EmailField(
        max_length=254,
        unique=True,
        blank=True,
        null=True,
        verbose_name='Correo electrónico'
    )

    usuario_django = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='perfil_arva',
        verbose_name='Cuenta de Django',
    )

    # ==========================================
    # INFORMACIÓN DEL USUARIO
    # ==========================================

    rol = models.CharField(
        max_length=30,
        choices=Rol.choices,
        verbose_name='Rol'
    )

    finca = models.CharField(
        max_length=150,
        blank=True,
        default='-',
        verbose_name='Finca'
    )

    plan = models.CharField(
        max_length=30,
        choices=Plan.choices,
        verbose_name='Plan'
    )

    # ==========================================
    # CONTROL DE ACCESO
    # ==========================================

    estado = models.CharField(
        max_length=15,
        choices=Estado.choices,
        default=Estado.ACTIVO,
        verbose_name='Estado de acceso'
    )

    # ==========================================
    # FECHAS Y REGISTROS
    # ==========================================

    ultimo_acceso = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Último acceso'
    )

    fecha_registro = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Fecha de registro'
    )

    fecha_actualizacion = models.DateTimeField(
        auto_now=True,
        verbose_name='Última actualización'
    )

    # ==========================================
    # REPRESENTACIÓN DEL USUARIO
    # ==========================================

    def __str__(self):
        return f'{self.nombre} - {self.rol}'

    # ==========================================
    # PROPIEDADES DEL ESTADO
    # ==========================================

    @property
    def esta_activo(self):
        return self.estado == self.Estado.ACTIVO

    # ==========================================
    # CONFIGURACIÓN DEL MODELO
    # ==========================================

    class Meta:
        verbose_name = 'Usuario ARVA'
        verbose_name_plural = 'Usuarios ARVA'
        ordering = ['nombre']
        db_table = 'todo_usuarioarva'


 