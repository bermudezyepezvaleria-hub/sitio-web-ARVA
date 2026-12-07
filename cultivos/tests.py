from decimal import Decimal

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from .forms import CultivoForm, LoteForm
from .models import Cultivo, Lote
from todo.models import UsuarioARVA


class CerrarSesionTests(TestCase):
    def test_cerrar_sesion_redirige_a_landing_para_cada_rol(self):
        User = get_user_model()

        for rol in UsuarioARVA.Rol.values:
            with self.subTest(rol=rol):
                usuario = User.objects.create_user(
                    username=rol.lower(),
                    password='clave-de-prueba',
                    is_staff=rol == UsuarioARVA.Rol.ADMINISTRADOR,
                )
                UsuarioARVA.objects.create(
                    nombre=rol,
                    correo=f'{rol.lower()}@example.com',
                    usuario_django=usuario,
                    rol=rol,
                    plan=UsuarioARVA.Plan.MENSUAL,
                )
                self.client.force_login(usuario)

                if rol == UsuarioARVA.Rol.ADMINISTRADOR:
                    respuesta_panel = self.client.get(
                        reverse('admin_dashboard')
                    )
                    self.assertContains(respuesta_panel, 'Cerrar sesión')

                respuesta = self.client.post(reverse('logout'))

                self.assertRedirects(
                    respuesta,
                    reverse('landing'),
                    fetch_redirect_response=False,
                )
                self.assertNotIn('_auth_user_id', self.client.session)


class FechaSiembraWidgetTests(TestCase):
    def test_fecha_siembra_del_lote_muestra_selector_de_fecha(self):
        campo = LoteForm().fields['fecha_siembra']
        self.assertEqual(campo.widget.input_type, 'date')


class CultivoFormTests(TestCase):
    def test_crea_cultivo_sin_fecha_de_siembra(self):
        formulario = CultivoForm(data={
            'nombre': 'Maíz',
            'tipo': 'Cereal',
            'variedad': 'Criollo',
            'estado': 'Activo',
            'descripcion': '',
        })

        self.assertNotIn('fecha_siembra', formulario.fields)
        self.assertTrue(formulario.is_valid(), formulario.errors)
        self.assertIsNone(formulario.save().fecha_siembra)


class LoteFechaTests(TestCase):
    def setUp(self):
        self.cultivo = Cultivo.objects.create(
            nombre='Maíz',
            tipo='Cereal',
            estado='Activo',
        )

    def form_con_fechas(self, fecha_siembra, fecha_cosecha):
        return LoteForm(data={
            'cultivo': self.cultivo.pk,
            'nombre': 'Lote norte',
            'area': '2.5',
            'unidad_area': Lote.UnidadArea.HECTAREAS,
            'ubicacion': 'Finca',
            'fecha_siembra': fecha_siembra,
            'fecha_cosecha_estimada': fecha_cosecha,
            'progreso': '0',
        })

    def test_rechaza_cosecha_estimada_anterior_a_siembra(self):
        formulario = self.form_con_fechas('2026-06-10', '2026-06-09')

        self.assertFalse(formulario.is_valid())
        self.assertIn('fecha_cosecha_estimada', formulario.errors)

    def test_acepta_cosecha_estimada_igual_a_siembra(self):
        formulario = self.form_con_fechas('2026-06-10', '2026-06-10')

        self.assertTrue(formulario.is_valid(), formulario.errors)


class LoteAreaTests(TestCase):
    def setUp(self):
        self.cultivo = Cultivo.objects.create(
            nombre='Café',
            tipo='Permanente',
            estado='Activo',
        )

    def test_formulario_ofrece_hectareas_y_metros_cuadrados(self):
        campo = LoteForm().fields['unidad_area']
        opciones = dict(campo.choices)

        self.assertIn(Lote.UnidadArea.HECTAREAS, opciones)
        self.assertIn(Lote.UnidadArea.METROS_CUADRADOS, opciones)
        self.assertEqual(campo.initial, Lote.UnidadArea.HECTAREAS)

    def test_dashboard_suma_areas_en_hectareas(self):
        Lote.objects.create(
            cultivo=self.cultivo,
            nombre='Lote hectáreas',
            area=Decimal('2'),
            ubicacion='Finca',
            unidad_area=Lote.UnidadArea.HECTAREAS,
        )
        Lote.objects.create(
            cultivo=self.cultivo,
            nombre='Lote metros',
            area=Decimal('5000'),
            ubicacion='Finca',
            unidad_area=Lote.UnidadArea.METROS_CUADRADOS,
        )

        usuario = get_user_model().objects.create_user(
            username='agricultor-area',
            password='clave-de-prueba',
        )
        UsuarioARVA.objects.create(
            nombre='Agricultor',
            usuario_django=usuario,
            rol=UsuarioARVA.Rol.AGRICULTOR,
            plan=UsuarioARVA.Plan.MENSUAL,
        )
        self.client.force_login(usuario)

        respuesta = self.client.get(reverse('dashboard'))

        self.assertEqual(
            respuesta.context['total_hectareas'],
            Decimal('2.5'),
        )


class GuardarRegistrosTests(TestCase):
    def setUp(self):
        usuario = get_user_model().objects.create_user(
            username='agricultor-guardar',
            password='clave-de-prueba',
        )
        UsuarioARVA.objects.create(
            nombre='Agricultor',
            usuario_django=usuario,
            rol=UsuarioARVA.Rol.AGRICULTOR,
            plan=UsuarioARVA.Plan.MENSUAL,
        )
        self.client.force_login(usuario)

    def test_guardar_cultivo_y_lote_persiste_los_datos(self):
        respuesta_formulario = self.client.get(reverse('agregar_lote'))
        self.assertContains(
            respuesta_formulario,
            'Volver a gestión de cultivos',
        )

        respuesta_cultivo = self.client.post(
            reverse('crear_cultivo_rapido'),
            {
                'nombre': 'Cacao',
                'tipo': 'Permanente',
                'variedad': 'Criollo',
                'estado': 'Activo',
                'descripcion': '',
            },
        )

        self.assertRedirects(
            respuesta_cultivo,
            reverse('agregar_lote'),
            fetch_redirect_response=False,
        )
        cultivo = Cultivo.objects.get(nombre='Cacao')
        self.assertIsNone(cultivo.fecha_siembra)

        respuesta_lote = self.client.post(
            reverse('agregar_lote'),
            {
                'cultivo': cultivo.pk,
                'nombre': 'Lote cacao',
                'area': '5000',
                'unidad_area': Lote.UnidadArea.METROS_CUADRADOS,
                'ubicacion': 'Finca',
                'fecha_siembra': '2026-06-10',
                'fecha_cosecha_estimada': '2026-12-10',
                'progreso': '0',
            },
        )

        self.assertRedirects(
            respuesta_lote,
            reverse('listar_cultivos'),
            fetch_redirect_response=False,
        )
        lote = Lote.objects.get(nombre='Lote cacao')
        self.assertEqual(lote.cultivo, cultivo)
        self.assertEqual(lote.area, Decimal('5000'))
        self.assertEqual(
            lote.unidad_area,
            Lote.UnidadArea.METROS_CUADRADOS,
        )
