from django.test import TestCase
from django.urls import reverse

from .models import Tarea, UsuarioARVA


class TareaFlowTests(TestCase):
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
