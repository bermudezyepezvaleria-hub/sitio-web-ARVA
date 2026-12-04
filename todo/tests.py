from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .forms import UsuarioARVAForm
from .models import Tarea, UsuarioARVA


class TareaFlowTests(TestCase):
	def setUp(self):
		self.usuario = get_user_model().objects.create_user(
			username='agricultor',
			email='agricultor@arva.co',
			password='clave-segura-123',
		)
		UsuarioARVA.objects.create(
			nombre='Agricultor de prueba',
			correo='agricultor@arva.co',
			rol=UsuarioARVA.Rol.AGRICULTOR,
			plan=UsuarioARVA.Plan.MENSUAL,
		)
		self.client.force_login(self.usuario)

	def test_create_edit_and_delete_task(self):
		response = self.client.post(reverse('agregar_tarea'), {'tarea': 'Revisar riego'})
		self.assertRedirects(response, reverse('home'))

		tarea = Tarea.objects.get(tarea='Revisar riego')
		response = self.client.post(
			reverse('editar_tarea', args=[tarea.id]),
			{'tarea': 'Revisar cultivo'},
		)
		self.assertRedirects(response, reverse('home'))
		tarea.refresh_from_db()
		self.assertEqual(tarea.tarea, 'Revisar cultivo')

		response = self.client.post(reverse('eliminar_tarea', args=[tarea.id]))
		self.assertRedirects(response, reverse('home'))
		self.assertFalse(Tarea.objects.filter(id=tarea.id).exists())


class UsuarioFlowTests(TestCase):
	def setUp(self):
		self.admin = get_user_model().objects.create_user(
			username='admin',
			email='admin@arva.co',
			password='clave-segura-123',
			is_staff=True,
		)
		self.crear_usuario(
			correo='admin@arva.co',
			rol=UsuarioARVA.Rol.ADMINISTRADOR,
		)
		self.client.force_login(self.admin)

	def crear_usuario(self, correo='persona@arva.co', rol=UsuarioARVA.Rol.CONTADOR):
		return UsuarioARVA.objects.create(
			nombre='Persona de prueba',
			correo=correo,
			rol=rol,
			finca='Finca de prueba',
			plan=UsuarioARVA.Plan.MENSUAL,
		)

	def test_filter_by_accountant_role(self):
		usuario = self.crear_usuario()

		response = self.client.get(reverse('gestion_usuarios'), {'rol': 'Contador'})

		self.assertContains(response, usuario.correo)
		self.assertContains(response, 'value="Contador" selected')

	def test_delete_user_requires_post_and_deletes(self):
		usuario = self.crear_usuario()
		url = reverse('eliminar_usuario', args=[usuario.id])

		self.assertEqual(self.client.get(url).status_code, 405)
		response = self.client.post(url)

		self.assertRedirects(response, reverse('gestion_usuarios'))
		self.assertFalse(UsuarioARVA.objects.filter(id=usuario.id).exists())

	def test_new_users_can_be_assigned_accountant_role(self):
		form = UsuarioARVAForm()
		role_values = [value for value, _ in form.fields['rol'].choices]

		self.assertIn(UsuarioARVA.Rol.CONTADOR, role_values)


class RoleAuthenticationTests(TestCase):
	def crear_cuenta(self, username, email, role, is_staff=False, active=True):
		user = get_user_model().objects.create_user(
			username=username,
			email=email,
			password='clave-segura-123',
			is_staff=is_staff,
			is_active=active,
		)
		profile = UsuarioARVA.objects.create(
			nombre=username,
			correo=email,
			rol=role,
			plan=UsuarioARVA.Plan.MENSUAL,
		)
		return user, profile

	def test_landing_uses_regular_login_and_admin_has_separate_template(self):
		landing = self.client.get(reverse('landing'))
		self.assertContains(landing, 'href="/login/"')

		regular_login = self.client.get(reverse('login'))
		self.assertContains(regular_login, 'Iniciar sesión')
		self.assertNotContains(regular_login, 'Panel administrativo')

		admin_login = self.client.get(reverse('admin_login'))
		self.assertContains(admin_login, 'Panel administrativo')

	def test_farmer_and_accountant_login_by_email_to_their_own_panels(self):
		self.crear_cuenta(
			'agricultor',
			'agricultor@arva.co',
			UsuarioARVA.Rol.AGRICULTOR,
		)
		response = self.client.post(
			reverse('login'),
			{'username': 'agricultor@arva.co', 'password': 'clave-segura-123'},
		)
		self.assertRedirects(response, reverse('dashboard'))

		self.client.logout()
		self.crear_cuenta(
			'contador',
			'contador@arva.co',
			UsuarioARVA.Rol.CONTADOR,
		)
		response = self.client.post(
			reverse('login'),
			{'username': 'contador@arva.co', 'password': 'clave-segura-123'},
		)
		self.assertRedirects(response, reverse('contador_dashboard'))

	def test_farmer_without_email_can_be_linked_by_django_account(self):
		user = get_user_model().objects.create_user(
			username='Valeriana',
			password='clave-segura-123',
			is_superuser=True,
			is_staff=True,
		)
		UsuarioARVA.objects.create(
			nombre='Valeriana',
			correo=None,
			usuario_django=user,
			rol=UsuarioARVA.Rol.AGRICULTOR,
			plan=UsuarioARVA.Plan.PREMIUM,
		)

		response = self.client.post(
			reverse('login'),
			{'username': 'Valeriana', 'password': 'clave-segura-123'},
		)
		self.assertRedirects(response, reverse('dashboard'))
		self.assertEqual(self.client.get('/admin/').status_code, 403)

	def test_farmer_dashboard_reuses_cultivos_layout_and_menu(self):
		self.crear_cuenta(
			'agricultor',
			'agricultor@arva.co',
			UsuarioARVA.Rol.AGRICULTOR,
		)
		self.client.login(username='agricultor', password='clave-segura-123')

		dashboard = self.client.get(reverse('dashboard'))
		cultivos = self.client.get(reverse('listar_cultivos'))

		self.assertTemplateUsed(dashboard, 'dashboard_agricultor.html')
		self.assertContains(dashboard, 'css/dashboard.css')
		self.assertContains(dashboard, 'cultivos/css/estilos.css')
		self.assertContains(dashboard, 'class="active">🏠 Dashboard</a>')
		self.assertContains(cultivos, 'class="active">🌱 Cultivos</a>')
		self.assertContains(cultivos, 'class="filtros"')
		for estadistica in (
			'Lotes activos',
			'Cultivos registrados',
			'Hectáreas activas',
			'Trabajadores activos',
			'Insumos registrados',
		):
			self.assertContains(dashboard, estadistica)

	def test_accountant_keeps_existing_dashboard_template(self):
		self.crear_cuenta(
			'contador',
			'contador@arva.co',
			UsuarioARVA.Rol.CONTADOR,
		)
		self.client.login(username='contador', password='clave-segura-123')

		response = self.client.get(reverse('contador_dashboard'))

		self.assertTemplateUsed(response, 'dashboard.html')
		self.assertContains(response, 'Panel de consulta')

	def test_accountant_can_read_but_cannot_write_or_open_farmer_dashboard(self):
		self.crear_cuenta(
			'contador',
			'contador@arva.co',
			UsuarioARVA.Rol.CONTADOR,
		)
		self.client.login(username='contador', password='clave-segura-123')

		self.assertEqual(
			self.client.get(reverse('contador_dashboard')).status_code,
			200,
		)
		listing = self.client.get(reverse('listar_cultivos'))
		self.assertEqual(listing.status_code, 200)
		self.assertNotContains(listing, 'Nuevo lote')
		self.assertEqual(self.client.get(reverse('dashboard')).status_code, 403)
		self.assertEqual(
			self.client.post(reverse('agregar_cultivo'), {}).status_code,
			403,
		)
		self.assertEqual(self.client.get('/admin/').status_code, 403)

	def test_credentials_without_matching_active_role_cannot_sign_in(self):
		self.crear_cuenta(
			'agricultor',
			'agricultor@arva.co',
			UsuarioARVA.Rol.AGRICULTOR,
		)
		response = self.client.post(
			reverse('admin_login'),
			{'username': 'agricultor', 'password': 'clave-segura-123'},
		)
		self.assertEqual(response.status_code, 200)

		self.client.logout()
		self.crear_cuenta(
			'inactivo',
			'inactivo@arva.co',
			UsuarioARVA.Rol.AGRICULTOR,
		)
		UsuarioARVA.objects.filter(correo='inactivo@arva.co').update(
			estado=UsuarioARVA.Estado.INACTIVO
		)
		response = self.client.post(
			reverse('login'),
			{'username': 'inactivo', 'password': 'clave-segura-123'},
		)
		self.assertEqual(response.status_code, 200)

	def test_invalid_admin_credentials_show_login_error(self):
		response = self.client.post(
			reverse('admin_login'),
			{'username': 'no-existe', 'password': 'incorrecta'},
		)

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Acceso denegado')

	def test_unlinked_auth_account_cannot_use_admin_access(self):
		get_user_model().objects.create_user(
			username='sin-perfil',
			email='sin-perfil@arva.co',
			password='clave-segura-123',
			is_staff=True,
		)
		response = self.client.post(
			reverse('admin_login'),
			{'username': 'sin-perfil', 'password': 'clave-segura-123'},
		)
		self.assertEqual(response.status_code, 200)

	def test_arva_profile_without_auth_credentials_cannot_sign_in(self):
		UsuarioARVA.objects.create(
			nombre='Sin cuenta',
			correo='sin-cuenta@arva.co',
			rol=UsuarioARVA.Rol.AGRICULTOR,
			plan=UsuarioARVA.Plan.MENSUAL,
		)
		response = self.client.post(
			reverse('login'),
			{'username': 'sin-cuenta@arva.co', 'password': 'cualquier-clave'},
		)

		self.assertEqual(response.status_code, 200)
		self.assertFalse(response.wsgi_request.user.is_authenticated)

	def test_inactive_auth_account_cannot_sign_in(self):
		self.crear_cuenta(
			'inactivo',
			'inactivo@arva.co',
			UsuarioARVA.Rol.AGRICULTOR,
			active=False,
		)
		response = self.client.post(
			reverse('login'),
			{'username': 'inactivo', 'password': 'clave-segura-123'},
		)

		self.assertEqual(response.status_code, 200)
		self.assertFalse(response.wsgi_request.user.is_authenticated)

	def test_admin_role_requires_staff_auth_account(self):
		self.crear_cuenta(
			'administrador',
			'administrador@arva.co',
			UsuarioARVA.Rol.ADMINISTRADOR,
		)
		response = self.client.post(
			reverse('admin_login'),
			{'username': 'administrador', 'password': 'clave-segura-123'},
		)

		self.assertEqual(response.status_code, 200)

	def test_admin_role_and_staff_account_can_manage_users(self):
		self.crear_cuenta(
			'administrador',
			'administrador@arva.co',
			UsuarioARVA.Rol.ADMINISTRADOR,
			is_staff=True,
		)
		response = self.client.post(
			reverse('admin_login'),
			{
				'username': 'administrador@arva.co',
				'password': 'clave-segura-123',
			},
		)
		self.assertRedirects(response, reverse('admin_dashboard'))
		self.assertEqual(self.client.get(reverse('gestion_usuarios')).status_code, 200)

	def test_superuser_can_bootstrap_admin_access_without_profile(self):
		get_user_model().objects.create_superuser(
			username='superadmin',
			email='superadmin@arva.co',
			password='clave-segura-123',
		)
		response = self.client.post(
			reverse('admin_login'),
			{'username': 'superadmin', 'password': 'clave-segura-123'},
		)

		self.assertRedirects(response, reverse('admin_dashboard'))
		self.assertEqual(self.client.get(reverse('gestion_usuarios')).status_code, 200)
