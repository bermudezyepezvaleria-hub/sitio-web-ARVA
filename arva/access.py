from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.http import HttpResponseForbidden
from django.shortcuts import resolve_url

from todo.models import UsuarioARVA


def perfil_arva_para(user):
    if not user.is_authenticated or not user.is_active:
        return None

    perfil_vinculado = UsuarioARVA.objects.filter(usuario_django=user).first()
    perfiles_por_correo = (
        list(UsuarioARVA.objects.filter(correo__iexact=user.email)[:2])
        if user.email
        else []
    )

    if perfil_vinculado is not None:
        if any(
            perfil.pk != perfil_vinculado.pk
            for perfil in perfiles_por_correo
        ):
            return None
        return perfil_vinculado

    return perfiles_por_correo[0] if len(perfiles_por_correo) == 1 else None


def rol_requerido(*roles, login_url='login'):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(
                    request.get_full_path(),
                    resolve_url(login_url),
                )

            perfil = perfil_arva_para(request.user)
            if (
                perfil is None
                and request.user.is_superuser
                and UsuarioARVA.Rol.ADMINISTRADOR in roles
            ):
                request.usuario_arva = None
                return view_func(request, *args, **kwargs)

            if (
                perfil is None
                or perfil.estado != UsuarioARVA.Estado.ACTIVO
                or perfil.rol not in roles
                or (
                    perfil.rol == UsuarioARVA.Rol.ADMINISTRADOR
                    and not (request.user.is_staff or request.user.is_superuser)
                )
            ):
                return HttpResponseForbidden('No tienes permiso para acceder.')

            request.usuario_arva = perfil
            return view_func(request, *args, **kwargs)

        return _wrapped_view

    return decorator
