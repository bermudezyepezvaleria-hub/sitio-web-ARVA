from django.contrib.auth.views import redirect_to_login
from django.http import HttpResponseForbidden
from django.shortcuts import resolve_url

from todo.models import UsuarioARVA
from .access import perfil_arva_para


class AdministratorRoleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/admin/') and request.path != '/admin/login/':
            if not request.user.is_authenticated:
                return redirect_to_login(
                    request.get_full_path(),
                    resolve_url('admin_login'),
                )

            perfil = perfil_arva_para(request.user)
            admin_con_perfil_activo = (
                perfil is not None
                and perfil.estado == UsuarioARVA.Estado.ACTIVO
                and perfil.rol == UsuarioARVA.Rol.ADMINISTRADOR
                and (request.user.is_staff or request.user.is_superuser)
            )
            superusuario_inicial = (
                perfil is None and request.user.is_superuser
            )
            if not (admin_con_perfil_activo or superusuario_inicial):
                return HttpResponseForbidden(
                    'No tienes permiso para acceder a la administración.'
                )

        return self.get_response(request)
